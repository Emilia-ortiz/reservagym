# 🥇 Sistema de Reserva de Gimnasio: Concurrencia y Sincronización

Este proyecto fue desarrollado como parte de la evaluación final del curso, demostrando la implementación de técnicas avanzadas de **Concurrencia** y **Sincronización de Procesos** en una arquitectura Cliente-Servidor (API REST con Flask y Frontend Web).

El sistema simula la gestión de cupos limitados en clases de gimnasio, donde múltiples usuarios intentan realizar reservas simultáneamente, garantizando la **consistencia de datos**.

---

## 🎯 Concepto Clave: Exclusión Mutua (Locks)

El corazón de este proyecto es la solución robusta al fenómeno de la **Condición de Carrera** (*Race Condition*), demostrando que el sistema puede manejar peticiones simultáneas sin comprometer el límite de cupos.

### El Problema (Condición de Carrera)

Si dos usuarios intentan reservar el último cupo de una clase al mismo tiempo, la falta de control podría llevar a que el sistema registre **sobre-reservas** (ej., 6 reservas en una clase de 5 cupos).

### La Solución: Sincronización con `threading.Lock`

Para resolver esto, se implementó la **Exclusión Mutua** en el Backend:

1.  **Locks Granulares:** Se utiliza un **Lock específico para cada Clase** (por ID), almacenado en el diccionario `CLASE_LOCKS`. Esto permite que las reservas en una clase no bloqueen las reservas en otra.
2.  **Zona Crítica:** La sección del código en el endpoint `/reservar/<id>` donde se verifica el cupo y se registra la reserva está protegida por el Lock.
3.  **Garantía:** Un hilo debe llamar a `lock.acquire()` antes de entrar, y `lock.release()` al finalizar. Esto asegura que la lectura y escritura del cupo sea realizada por **solo un hilo a la vez**. 

---

## 🏗️ Arquitectura y Stack Tecnológico

El proyecto está diseñado con una arquitectura de tres capas:

### 1. Backend (Servidor)

* **Tecnología:** Python 3 y **Flask** (API REST).
* **Concurrencia:** Utiliza **`threading.Lock`** para la gestión de Locks granulares por ID de Clase.
* **Persistencia:** SQLite y **SQLAlchemy** para gestionar Múltiples Clases (Spinning, Yoga, Functional), Usuarios y Reservas.

### 2. Frontend (Cliente)

* **Tecnología:** HTML, CSS y JavaScript puro.
* **Funcionalidad:** Proporciona una interfaz visual para **Login** y la **Visualización de Cupos** en tiempo real, lo que permite la prueba visual del fenómeno de concurrencia.

---

## ⚙️ Instalación y Uso

### Requisitos

* Python 3.x
* PIP (Administrador de Paquetes de Python)

### Pasos

1.  **Clonar el Repositorio:**
    ```bash
    git clone [https://github.com/Emilia-ortiz/reservagym.git](https://github.com/Emilia-ortiz/reservagym.git)
    cd reservagym
    ```
2.  **Instalar Dependencias:**
    ```bash
    pip install Flask Flask-SQLAlchemy werkzeug
    ```
3.  **Inicializar la Base de Datos (Crear Tablas y Clases):**
    ```bash
    flask init-db
    ```
4.  **Crear Usuarios de Prueba:**
    Ejecuta el script `registro_setup.py` para registrar 10 usuarios de prueba (ej., `testuser1`/`password123`):
    ```bash
    python registro_setup.py
    ```
5.  **Iniciar el Servidor:**
    ```bash
    python app.py
    ```
6.  **Acceder y Probar:**
    Abre tu navegador en la dirección `http://127.0.0.1:5000` e inicia sesión.

---

## ✅ Prueba de Sincronización en Vivo

Para la presentación, se recomienda demostrar el funcionamiento del Lock:

1.  Abre el sistema en dos ventanas de navegador (o modo incógnito) e inicia sesión con dos usuarios distintos.
2.  Reserva cupos en una clase (ej. Spinning) hasta que queden **1 o 2 cupos disponibles**.
3.  Haz clic en "Reservar" en ambos navegadores **simultáneamente**.

**Resultado Esperado:**

* Solo un usuario obtendrá **Éxito (201 Created)**.
* El otro usuario recibirá el error **409 (Clase Llena)**.

Esta prueba confirma que el **Lock** evitó la sobre-reserva, validando el concepto de Exclusión Mutua implementado.

