## app.py: Sistema de Reserva de Gimnasio con Concurrencia y Frontend

# 1. --- IMPORTACIONES ---
from flask import Flask, request, jsonify, session, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from threading import Lock # <<< HERRAMIENTA CLAVE DE SINCRONIZACIÓN
from datetime import datetime, time
from functools import wraps
import logging

# 2. --- CONFIGURACIÓN BÁSICA DE FLASK ---
app = Flask(__name__)
# Usamos SQLite (crea un archivo llamado 'gimnasio.db' automáticamente)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gimnasio.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'clave_muy_secreta_para_sesion' 

# 3. --- INICIALIZACIÓN DE LA BD ---
db = SQLAlchemy(app)

# 4. --- SINCRONIZACIÓN Y GLOBALES ---
# Un diccionario global para almacenar un Lock por cada clase (por ID)
CLASE_LOCKS = {} 
# Nota: CUPOS_MAXIMOS ya no se usa como global, el cupo viene del modelo Clase.

# 5. --- MODELOS DE DATOS (Persistencia de Datos) ---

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
    cupo_maximo = db.Column(db.Integer, default=5) # El cupo se lee de aquí

class Reserva(db.Model):
    __tablename__ = 'reservas'
    id = db.Column(db.Integer, primary_key=True)
    clase_id = db.Column(db.Integer, db.ForeignKey('clases.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    # Constraint para evitar que el mismo usuario reserve la misma clase dos veces
    __table_args__ = (db.UniqueConstraint('clase_id', 'usuario_id', name='_clase_usuario_uc'),)

# --- FUNCIÓN DE UTILIDAD: Decorador para exigir sesión ---

def login_required(f):
    """Decorador simple para exigir sesión"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            # Retornar JSON para las rutas de API, o redirigir para las vistas (index)
            if request.path.startswith('/api') or request.path.startswith('/login') or request.path.startswith('/clases') or request.path.startswith('/reservar'):
                 return jsonify({'message': 'Acceso no autorizado. Por favor inicie sesión.'}), 401
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# 6. --- RUTAS (API REST y VISTAS) ---

@app.route('/')
def index():
    """Sirve el Frontend (index.html) para el login o la vista de clases."""
    return render_template('index.html')


@app.route('/login', methods=['POST'])
def login():
    """Endpoint para autenticar un usuario."""
    data = request.get_json()
    user = Usuario.query.filter_by(username=data['username']).first()
    
    if user and check_password_hash(user.password_hash, data['password']):
        session['user_id'] = user.id 
        return jsonify({'message': 'Inicio de sesión exitoso', 'token': 'dummy_token'}), 200
    return jsonify({'message': 'Credenciales inválidas'}), 401

@app.route('/logout', methods=['POST'])
def logout():
    """Cierra la sesión del usuario."""
    session.pop('user_id', None)
    return jsonify({'message': 'Sesión cerrada exitosamente'}), 200

@app.route('/register', methods=['POST'])
def register():
    """Registra un nuevo usuario."""
    data = request.get_json()
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'message': 'Faltan datos de usuario y/o contraseña'}), 400
        
    try:
        hashed_password = generate_password_hash(data['password'], method='scrypt')
        new_user = Usuario(username=data['username'], password_hash=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'message': 'Usuario registrado exitosamente'}), 201
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'Error: El nombre de usuario ya existe o hubo un error en BD'}), 400


@app.route('/clases', methods=['GET'])
@login_required # Solo usuarios logueados pueden ver las clases
def listar_clases():
    """Devuelve la lista de clases con su ocupación actual."""
    clases = Clase.query.all()
    
    clases_listadas = []
    for clase in clases:
        # El Lock aquí asegura que la lectura del cupo_actual sea atómica
        lock = CLASE_LOCKS.get(clase.id)
        if lock:
            lock.acquire()
        
        try:
            cupo_actual = Reserva.query.filter_by(clase_id=clase.id).count() 
        finally:
            if lock:
                lock.release()

        clases_listadas.append({
            'id': clase.id,
            'nombre': clase.nombre,
            'hora_inicio': str(clase.hora_inicio),
            'cupo_maximo': clase.cupo_maximo,
            'reservas_actuales': cupo_actual,
            'cupo_disponible': clase.cupo_maximo - cupo_actual
        })
    return jsonify(clases_listadas), 200


@app.route('/reservar/<int:clase_id>', methods=['POST'])
@login_required 
def reservar_clase(clase_id):
    """Maneja la reserva de una clase, usando Locks para la sincronización."""
    clase = Clase.query.get(clase_id)
    if not clase:
        return jsonify({'message': 'Clase no encontrada'}), 404

    user_id = session['user_id']
    
    # 1. OBTENER O INICIALIZAR EL LOCK PARA ESTA CLASE
    # Esto asegura que el Lock sea específico para esta clase, no para todo el sistema
    lock_de_clase = CLASE_LOCKS.setdefault(clase_id, Lock()) 
    
    # 2. ADQUIRIR EL LOCK: Bloquea el acceso de otros hilos/usuarios 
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

@app.cli.command("init-db") 
def init_db_command(): 
    """Crea la BD y las clases iniciales y los Locks."""
    with app.app_context():
        db.drop_all() 
        db.create_all()
        
        # Insertar clases de ejemplo con cupo_maximo definido
        clases_ejemplo = [
            Clase(nombre='Spinning', hora_inicio=time(8, 0, 0), cupo_maximo=5),  
            Clase(nombre='Functional', hora_inicio=time(9, 0, 0), cupo_maximo=10), 
            Clase(nombre='Yoga', hora_inicio=time(10, 0, 0), cupo_maximo=8)      
        ]
        db.session.add_all(clases_ejemplo)
        db.session.commit()

        global CLASE_LOCKS 
        CLASE_LOCKS = {} 

        for clase in Clase.query.all():
            CLASE_LOCKS[clase.id] = Lock()

        print("Base de datos y clases iniciales configuradas. Puedes usar 'flask init-db' para resetear.")

if __name__ == '__main__':
    # El servidor arranca sin resetear la BD automáticamente.
    app.run(debug=True, port=5000)