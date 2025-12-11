# app.py: Sistema de Reserva de Gimnasio Simplificado
from flask import Flask, request, jsonify, session, render_template
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from threading import Lock # <<< HERRAMIENTA CLAVE DE SINCRONIZACIÓN
from datetime import datetime, time
import logging

# Configuración básica de Flask
app = Flask(__name__)
# Usamos SQLite (crea un archivo llamado 'gimnasio.db' automáticamente)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gimnasio.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'clave_muy_secreta_para_sesion' # Necesario para usar 'session'

# Inicializamos SQLAlchemy (la capa de la BD)
db = SQLAlchemy(app)

# --- SINCRONIZACIÓN: Locks para la Zona Crítica ---
# Un diccionario global para almacenar un Lock por cada clase (por ID)
CLASE_LOCKS = {} 
CUPOS_MAXIMOS = 5

# --- DEFINICIÓN DE MODELOS (Persistencia de Datos) ---

class Usuario(db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

class Clase(db.Model):
    __tablename__ = 'clases'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    hora_inicio = db.Column(db.Time, nullable=False)
    cupo_maximo = db.Column(db.Integer, default=CUPOS_MAXIMOS)

class Reserva(db.Model):
    __tablename__ = 'reservas'
    id = db.Column(db.Integer, primary_key=True)
    clase_id = db.Column(db.Integer, db.ForeignKey('clases.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    # Constraint para evitar que el mismo usuario reserve la misma clase dos veces
    __table_args__ = (db.UniqueConstraint('clase_id', 'usuario_id', name='_clase_usuario_uc'),)

# --- FUNCIÓN DE UTILIDAD: Login (Acceso al Aplicativo) ---

def login_required(f):
    """Decorador simple para exigir sesión"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'message': 'Acceso no autorizado. Por favor inicie sesión.'}), 401
        return f(*args, **kwargs)
    return decorated_function

# --- ENDPOINTS (API REST para la Arquitectura Cliente-Servidor) ---

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = Usuario.query.filter_by(username=data['username']).first()
    
    if user and check_password_hash(user.password_hash, data['password']):
        session['user_id'] = user.id 
        return jsonify({'message': 'Inicio de sesión exitoso', 'user_id': user.id}), 200
    return jsonify({'message': 'Credenciales inválidas'}), 401

@app.route('/register', methods=['POST'])
def register():
    # ... (código de registro similar al anterior) ...
    # Implementar este endpoint es tu tarea sencilla para el Login

    data = request.get_json()
    try:
        hashed_password = generate_password_hash(data['password'], method='scrypt')
        new_user = Usuario(username=data['username'], password_hash=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'message': 'Usuario registrado exitosamente'}), 201
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'Error: El nombre de usuario ya existe o hubo un error en BD'}), 400


@app.route('/reservar/<int:clase_id>', methods=['POST'])
@login_required 
def reservar_clase(clase_id):
    clase = Clase.query.get(clase_id)
    if not clase:
        return jsonify({'message': 'Clase no encontrada'}), 404

    user_id = session['user_id']
    
    # 1. OBTENER O INICIALIZAR EL LOCK PARA ESTA CLASE
    # Usamos .setdefault para crear el Lock si no existe
    lock_de_clase = CLASE_LOCKS.setdefault(clase_id, Lock()) 
    
    # 2. ADQUIRIR EL LOCK: Bloquea el acceso de otros hilos/usuarios
    # 
    lock_de_clase.acquire() 
    
    # ----------------------------------------------------------------------
    # ZONA CRÍTICA: Código que no puede ser interrumpido por otro usuario
    # ----------------------------------------------------------------------
    try:
        # A. Chequear si ya reservó
        if Reserva.query.filter_by(clase_id=clase_id, usuario_id=user_id).first():
            return jsonify({'message': 'Ya tienes una reserva activa para esta clase.'}), 400

        # B. Chequear Cupo Actual (Lectura)
        cupo_actual = Reserva.query.filter_by(clase_id=clase_id).count() 

        if cupo_actual < clase.cupo_maximo:
            # C. Crear la Reserva (Escritura)
            nueva_reserva = Reserva(clase_id=clase_id, usuario_id=user_id)
            db.session.add(nueva_reserva)
            db.session.commit()
            
            return jsonify({
                'message': 'Reserva exitosa.',
                'cupo_restante': clase.cupo_maximo - cupo_actual - 1
            }), 201
        else:
            # Clase llena
            return jsonify({'message': 'Clase llena. No hay cupos disponibles.'}), 409

    except Exception as e:
        db.session.rollback()
        logging.error(f"Error en transacción: {e}")
        return jsonify({'message': f'Error interno: {e}'}), 500

    finally:
        # 3. LIBERAR EL LOCK: Permite que el siguiente hilo en espera continúe
        lock_de_clase.release()
    # ----------------------------------------------------------------------

# --- INICIALIZACIÓN Y EJECUCIÓN ---

@app.cli.command("init-db") # Comando para inicializar desde la terminal
def init_db_command():
    """Crea la BD y las clases iniciales."""
    with app.app_context():
        db.drop_all() # Borra todo para empezar limpio
        db.create_all()
        
        # Insertar clases de ejemplo (semanales, una hora de diferencia)
        clases_ejemplo = [
            Clase(nombre='Spinning', hora_inicio=time(8, 0, 0)),
            Clase(nombre='Spinning', hora_inicio=time(9, 0, 0)),
            Clase(nombre='Yoga', hora_inicio=time(10, 0, 0))
        ]
        db.session.add_all(clases_ejemplo)
        db.session.commit()
        
        # Inicializar los Locks para las clases recién creadas
        for clase in Clase.query.all():
            CLASE_LOCKS[clase.id] = Lock()

        print("Base de datos y clases iniciales configuradas. Puedes usar 'flask init-db' para resetear.")

#if __name__ == '__main__':
    # Usamos el comando de inicialización para asegurar que la BD se cree
    with app.app_context():
        init_db_command() 

    app.run(debug=True, port=5000)