# 🥇 Sistema de Reserva de Gimnasio: Demostración de Concurrencia

Este proyecto fue desarrollado como parte de la evaluación final de la materia, con el objetivo primordial de demostrar la implementación y solución de problemas de **Concurrencia y Sincronización de Procesos** en una arquitectura Cliente-Servidor (API REST + Frontend Web).

El sistema simula un entorno real de gestión de recursos limitados (cupos de clases), donde múltiples usuarios intentan realizar reservas simultáneamente, garantizando la consistencia de los datos.

---

## 🎯 Concepto Clave: Exclusión Mutua (Locks)

El corazón de este proyecto es la solución robusta al fenómeno de la **Condición de Carrera (Race Condition)**.

### 🔴 El Problema
Cuando dos o más usuarios intentan reservar el último cupo disponible de una clase al mismo tiempo, los hilos del servidor pueden sobreponerse (race condition), registrando más reservas de las permitidas.
> **Ejemplo:** Se generan 6 reservas confirmadas en una clase que solo tenía 5 cupos disponibles.

### 🟢 La Solución: Sincronización con `threading.Lock`
Para resolver esto, se implementó **Exclusión Mutua** en el Backend:

1.  **Locks Granulares:** Se utiliza un Lock específico para cada Clase (por ID). Esto asegura que una reserva en la clase *Spinning* no bloquee las reservas en la clase *Yoga*, permitiendo alta concurrencia.
2.  **Zona Crítica:** El código que verifica si hay cupo y registra la reserva está encapsulado. Un hilo debe llamar a `lock.acquire()`, bloqueando el acceso a otros hilos.
3.  **Garantía de Integridad:** Solo después de que la transacción es completa (éxito o fallo), se llama a `lock.release()`.

---

## 🏗️ Arquitectura del Sistema

El sistema sigue una arquitectura de tres capas estricta.

### 1. Backend (Servidor)
Maneja la lógica de negocio y el control de concurrencia.
* **Tecnología:** Python 3 y Flask (API REST).
* **Sincronización:** Diccionario global `CLASE_LOCKS` para gestión de Locks.
* **Base de Datos:** SQLite y SQLAlchemy (Gestión de Usuarios, Clases y Reservas).
* **Seguridad:** Hashing de contraseñas con `werkzeug.security`.

### 2. Frontend (Cliente)
Interfaz para interacción visual.
* **Tecnología:** HTML, CSS y JavaScript puro.
* **Funcionalidad:** Login, visualización de cupos en tiempo real y botones de reserva.

### 3. Prueba de Estrés (Testing)
Script diseñado para validar la robustez del sistema.
* **Herramienta:** Script multi-hilo `test_concurrencia.py`.
* **Simulación:** 10 usuarios atacan simultáneamente un recurso con solo 5 cupos.
* **Resultado Esperado:** 5 Reservas Exitosas y 5 Fallos (sin números negativos ni sobreventa).

---

## ⚙️ Instalación y Configuración

### Requisitos previos
* Python 3.x instalado.

### Pasos de instalación

1.  **Clonar el repositorio:**

    ```bash
    git clone [https://github.com/Emilia-ortiz/reservagym.git](https://github.com/Emilia-ortiz/reservagym.git)
    cd reservagym
    ```

2.  **Instalar dependencias:**

    ```bash
    pip install Flask Flask-SQLAlchemy werkzeug
    ```

3.  **Inicializar la Base de Datos:**
    Este comando crea las tablas necesarias y las clases por defecto.

    ```bash
    flask init-db
    ```

4.  **Crear Usuarios de Prueba:**
    Ejecuta el script de setup para registrar 10 usuarios automáticos (`testuser1` a `testuser10`).

    ```bash
    python registro_setup.py
    ```

---

## 🚀 Uso y Ejecución

### 1. Iniciar el Servidor
Ejecuta la aplicación principal:

```bash
python app.py
```
El servidor iniciará en http://127.0.0.1:5000.
### 2. Prueba Manual (Frontend)
Abre tu navegador, ve a la dirección local e inicia sesión con uno de los usuarios creados (ej. testuser1 / password123) para probar la interfaz visual.

### 3. Prueba de Sincronización en vivo
Para demostrar que la concurrencia funciona, mantén el servidor (app.py) corriendo y, en una nueva terminal, ejecuta el test de estrés:

```bash
python test_concurrencia.py
```
Resultado en consola: Deberías ver logs indicando que exactamente 5 hilos lograron reservar y 5 hilos recibieron un mensaje de "Clase llena", validando el uso correcto de los Locks.
