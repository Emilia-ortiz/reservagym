¡Absolutamente! Entiendo que quieres la misma descripción completa y detallada, pero en un formato más fluido, utilizando negritas y estructura de listas en lugar de tablas.

Aquí tienes el texto del README.md sin cuadros, manteniendo el énfasis en la Concurrencia.

🥇 Sistema de Reserva de Gimnasio: Demostración de Concurrencia y Sincronización
Este proyecto fue desarrollado como parte de la evaluación final, con el objetivo primordial de demostrar la implementación y solución de problemas de Concurrencia y Sincronización de Procesos en una arquitectura Cliente-Servidor (API REST + Frontend Web).

El sistema simula un entorno real de gestión de recursos limitados (cupos de clases), donde múltiples usuarios intentan realizar reservas simultáneamente, garantizando la consistencia de datos.

🎯 Concepto Clave Demostrado: Exclusión Mutua (Locks)
El corazón de este proyecto es la solución robusta al fenómeno de la Condición de Carrera (Race Condition), demostrando que el sistema puede manejar múltiples peticiones sin comprometer la integridad de los datos.

El Problema
Cuando dos o más usuarios intentan reservar el último cupo disponible de una clase al mismo tiempo, los hilos del servidor pueden sobreponerse, registrando más reservas de las permitidas (ej., 6 reservas en una clase de 5 cupos).

La Solución: Sincronización con threading.Lock
Para resolver esto, se implementó la Exclusión Mutua en el Backend:

Locks Granulares: Se utiliza un Lock específico para cada Clase (por ID). Esto asegura que una reserva en la clase Spinning no bloquee las reservas en la clase Yoga, permitiendo alta concurrencia.

Zona Crítica: El código que verifica si hay cupo y registra la reserva se encapsula. Un hilo debe llamar a lock.acquire(), bloqueando el acceso a otros hilos.

Garantía: Solo después de que la transacción es completa (éxito o fallo), se llama a lock.release(), garantizando que el estado de los cupos sea leído y modificado por solo un usuario a la vez.

🏗️ Arquitectura y Componentes Principales
El sistema sigue una arquitectura de tres capas estricta para garantizar escalabilidad y demostración de conceptos.

1. Backend (Servidor)
El servidor maneja la lógica de negocio y el control de concurrencia:

Tecnología: Python 3 y Flask (API REST).

Lógica de Sincronización: Implementación del diccionario global CLASE_LOCKS para la gestión de Locks granulares.

Persistencia: Utiliza SQLite y SQLAlchemy para gestionar Usuarios, Clases (múltiples cupos) y Reservas.

Seguridad: Hashing de contraseñas (werkzeug.security) y gestión de sesiones.

2. Frontend (Cliente)
La interfaz permite la interacción visual y la prueba manual de concurrencia:

Tecnología: HTML, CSS y JavaScript puro.

Funcionalidad: Muestra una interfaz de Login y, posteriormente, el listado de múltiples clases (Spinning, Yoga, Functional) con sus cupos actuales y un botón para Reservar.

3. Prueba de Estrés
Herramienta: Script de Python multi-hilo (test_concurrencia.py).

Función: Simula 10 usuarios simultáneos que atacan el mismo recurso limitado (clase de 5 cupos) para validar que el sistema arroje el resultado determinístico: 5 Reservas Exitosas y 5 Fallos.

⚙️ Instalación y Uso
Requisitos: Python 3.x

Clonar el Repositorio:

Bash

git clone https://github.com/Emilia-ortiz/reservagym.git
cd reservagym
Instalar Dependencias:

Bash

pip install Flask Flask-SQLAlchemy werkzeug
Inicializar la Base de Datos y Clases:

Bash

flask init-db
Crear Usuarios de Prueba: Ejecuta el script registro_setup.py (debe estar incluido) para registrar 10 usuarios de prueba (testuser1, testuser2, etc., con password123).

Bash

python registro_setup.py
Iniciar el Servidor:

Bash

python app.py
Acceder y Probar: Abre http://127.0.0.1:5000 e inicia sesión para interactuar con la interfaz visual.

✅ Prueba de Sincronización en Vivo
Para la demostración final, se recomienda la Prueba Visual:

Abrir la aplicación en dos navegadores (con dos usuarios logueados).

Reservar cupos hasta dejar la clase con 1 cupo disponible.

Hacer clic en "Reservar" en ambos navegadores simultáneamente.

Resultado: El sistema garantiza que solo uno de los usuarios tendrá éxito (Status 201), y el otro recibirá el error 409 (Clase Llena), confirmando la eficacia de la Exclusión Mutua implementada.
