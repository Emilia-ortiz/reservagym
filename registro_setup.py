# registro_setup.py
# Este script crea 10 usuarios de prueba en la base de datos (gimnasio.db)
import requests
import json

API_BASE_URL = "http://127.0.0.1:5000"
NUM_USUARIOS = 10 
PASSWORD_COMUN = "password123" # Contraseña usada en el test de concurrencia

print("\n--- INICIANDO REGISTRO DE USUARIOS DE PRUEBA ---")

for i in range(1, NUM_USUARIOS + 1):
    username = f"testuser{i}"
    url = f"{API_BASE_URL}/register"
    
    # Datos que enviamos al endpoint /register
    data = {"username": username, "password": PASSWORD_COMUN}
    
    try:
        # Enviamos la petición POST al servidor Flask
        response = requests.post(url, json=data)
        
        # Intentamos obtener la respuesta JSON del servidor
        try:
            response_data = response.json()
            message = response_data.get('message', 'Sin mensaje del servidor')
        except json.JSONDecodeError:
            message = f"Error al decodificar JSON: {response.text}"
            
        if response.status_code == 201:
            print(f"✅ Registrado exitosamente: {username}")
        elif response.status_code == 400 and "ya existe" in message:
            print(f"⚠️ {username} ya existe. Saltando.")
        else:
            print(f"❌ Error al registrar {username} (Status: {response.status_code}): {message}")

    except requests.exceptions.ConnectionError:
        print(f"❌ ERROR: Conexión fallida. ¿Está el servidor (app.py) encendido en {API_BASE_URL}?")
        break # Detenemos el loop si no hay conexión

print("\n--- Registro de usuarios de prueba finalizado. ---")