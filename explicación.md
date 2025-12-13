🥇 Sistema de Reserva de Gimnasio: Demostración de Concurrencia y Sincronización
Este proyecto fue desarrollado como parte de la evaluación final del curso, con el objetivo primordial de demostrar la implementación y solución de problemas de Concurrencia y Sincronización de Procesos en una arquitectura Cliente-Servidor.

El sistema simula un entorno real de reservas donde múltiples usuarios intentan acceder a recursos limitados al mismo tiempo.

🎯 Concepto Clave Demostrado: Exclusión Mutua (Locks)
El corazón de este proyecto no es solo el login o la base de datos, sino la solución robusta al fenómeno de la Condición de Carrera (Race Condition).

El Problema
Cuando dos usuarios intentan reservar el último cupo disponible de una clase simultáneamente, ambos hilos del servidor leen que el cupo está disponible y ambos proceden a registrar la reserva. Esto resulta en una sobre-reserva (ej., 6 reservas en una clase de 5 cupos), comprometiendo la integridad del negocio.

La Solución: Sincronización
Para resolver esto, se implementó la Exclusión Mutua utilizando el objeto threading.Lock de Python:

Zona Crítica: El código que verifica si hay cupo y registra la reserva se encapsula dentro de un bloque protegido.

lock.acquire(): Cuando un usuario (hilo) entra a la ruta /reservar/<id>, adquiere el Lock, bloqueando el acceso de cualquier otro hilo.

lock.release(): Una vez que la reserva (o el fallo por cupo lleno) se ha procesado, el Lock es liberado para que el siguiente usuario en espera pueda continuar.

Esto garantiza que el estado de los cupos (el recurso compartido) sea leído y modificado por solo un hilo a la vez, asegurando que el cupo nunca supere el máximo.

🏗️ Arquitectura del Proyecto
El sistema está construido siguiendo la arquitectura Cliente-Servidor.

1. Backend (Servidor)
Tecnología: Python 3 y Flask (API REST).

Base de Datos: SQLite (gestionada por SQLAlchemy) para persistir Usuarios, Clases y Reservas.

Concurrencia: Utiliza el sistema de Multithreading nativo de Flask, que gestiona cada petición de reserva con un hilo separado, forzando así la necesidad de sincronización.

Lógica Avanzada: Implementación del diccionario global CLASE_LOCKS para asegurar que el Lock sea granular (una reserva en Spinning no bloquea una reserva en Yoga).

2. Frontend (Cliente)
Tecnología: HTML, CSS y JavaScript puro.

Función: Proporciona una interfaz visual amigable para:

Iniciar Sesión.

Visualizar el listado de múltiples clases (Spinning, Yoga, Functional).

Interactuar con el botón Reservar, lo cual dispara la prueba de concurrencia al llamar al endpoint /reservar/<id>.

⚙️ Instalación y Uso
Requisitos
Python 3.x

PIP (Administrador de Paquetes de Python)

Pasos
Clonar el Repositorio:

Bash

git clone https://github.com/Emilia-ortiz/reservagym.git
cd reservagym
Crear Entorno Virtual (Recomendado):

Bash

python -m venv venv
source venv/bin/activate  # En Linux/macOS
.\venv\Scripts\activate   # En Windows PowerShell
Instalar Dependencias:

Bash

pip install Flask Flask-SQLAlchemy werkzeug
Inicializar la Base de Datos:

Bash

flask init-db
Crear Usuarios de Prueba (Opcional, pero recomendado): Ejecuta el script registro_setup.py (si lo tienes) o usa la ruta /register para crear usuarios.

Bash

python registro_setup.py
Iniciar el Servidor:

Bash

python app.py
Acceder al Aplicativo: Abre tu navegador en http://127.0.0.1:5000 e inicia sesión con un usuario de prueba (ej., testuser1/password123).

✅ Prueba de Sincronización
La prueba se puede ejecutar de dos maneras:

A. Prueba Automática (Terminal)
Ejecuta el script de prueba de concurrencia (test_concurrencia.py) para simular 10 peticiones simultáneas sobre una clase con 5 cupos.

Bash

python test_concurrencia.py
Resultado Esperado: Siempre debe terminar con 5 Reservas Exitosas y 5 Fallos (Clase Llena), demostrando que el Lock funcionó perfectamente.

B. Prueba Visual (Navegador)
Abrir el sistema en dos navegadores diferentes.

Iniciar sesión con dos usuarios distintos.

Dejar una clase con un solo cupo disponible.

Hacer clic en "Reservar" en ambos navegadores al mismo tiempo.

Resultado Esperado: Un usuario recibirá un mensaje de Éxito, y el otro recibirá Clase Llena (409 Conflict), confirmando la exclusión mutua en tiempo real.
