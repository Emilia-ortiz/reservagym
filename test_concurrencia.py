# test_concurrencia.py
import requests
import threading
import time
import json

# --- CONFIGURACIÓN DE LA PRUEBA ---
API_BASE_URL = "http://127.0.0.1:5000"
NUM_USUARIOS = 10 
CLASE_ID_A_RESERVAR = 1 # ID de la clase de Spinning (asumido)
CUPOS_MAXIMOS = 5 

# Variables para llevar el conteo de resultados
reservas_exitosas = 0
reservas_fallidas = 0
lock_contador = threading.Lock() # Lock para sincronizar el contador global

# --- FUNCIÓN CENTRAL DE PRUEBA: TAREA POR HILO ---
def intentar_reservar(username, password, clase_id):
    global reservas_exitosas, reservas_fallidas
    
    # Usamos requests.Session() para manejar las cookies de sesión
    with requests.Session() as s:
        
        # 1. LOGIN: Obtener la Sesión (cookie)
        login_url = f"{API_BASE_URL}/login"
        try:
            login_response = s.post(login_url, json={"username": username, "password": password}, timeout=5)
            login_response.raise_for_status() # Lanza error para 4xx/5xx
        except requests.exceptions.RequestException as e:
            print(f"[{username}] ERROR CRÍTICO: Falló la conexión o el login: {e}")
            return
        
        if login_response.status_code != 200:
            print(f"[{username}] ERROR: Login inválido. Código: {login_response.status_code}")
            return

        # 2. INTENTAR RESERVAR (El punto de concurrencia)
        reserva_url = f"{API_BASE_URL}/reservar/{clase_id}"
        
        try:
            # NOTA: Pequeña pausa para asegurar que todos los hilos inicien casi al mismo tiempo
            time.sleep(0.05) 
            
            reserva_response = s.post(reserva_url, timeout=5)
            data = reserva_response.json() # Intentamos leer el JSON

            # 3. REGISTRAR RESULTADO
            with lock_contador:
                if reserva_response.status_code == 201:
                    reservas_exitosas += 1
                    print(f"[{username}] ✅ Éxito: Reserva realizada. Restantes: {data.get('cupo_restante', '?')}")
                elif reserva_response.status_code == 409: # Clase Llena
                    reservas_fallidas += 1
                    print(f"[{username}] ❌ Fallo (409): {data.get('message', 'Clase llena.')}")
                else: # Otros errores (ya reservó, no autorizado, etc.)
                    reservas_fallidas += 1
                    print(f"[{username}] ❌ Fallo ({reserva_response.status_code}): {data.get('message', 'Error desconocido')}")

        except json.JSONDecodeError:
            print(f"[{username}] ERROR: La respuesta del servidor no fue JSON. Código: {reserva_response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"[{username}] ERROR: Falló la petición de reserva: {e}")


# --- EJECUCIÓN DEL TEST ---
if __name__ == '__main__':
    
    # 1. INICIALIZAR Y REGISTRAR USUARIOS (Asegúrate de que existan 10 usuarios!)
    print("\n--- INICIANDO SETUP ---")
    
    # Puedes correr el script de registro aquí si es necesario, pero es mejor tenerlos ya creados.
    # Si te faltan usuarios, ejecuta tu script 'registro_setup.py' antes de esta prueba.
    
    threads = []
    print(f"\n--- EJECUTANDO PRUEBA CRÍTICA DE SINCRONIZACIÓN ---")
    
    for i in range(1, NUM_USUARIOS + 1):
        username = f"testuser{i}"
        
        # Crear un hilo para cada usuario
        t = threading.Thread(
            target=intentar_reservar, 
            args=(username, "password123", CLASE_ID_A_RESERVAR)
        )
        threads.append(t)
        t.start()
    
    # Esperar a que todos los hilos terminen
    for t in threads:
        t.join()
        
    print("\n--- RESULTADOS FINALES DE LA CONCURRENCIA ---")
    print(f"Intentos Totales: {NUM_USUARIOS}")
    print(f"Reservas Exitosas (Esperado: {CUPOS_MAXIMOS}): {reservas_exitosas}")
    print(f"Reservas Fallidas: {reservas_fallidas}")

    if reservas_exitosas == CUPOS_MAXIMOS:
        print("🎉 ¡PRUEBA SUPERADA! El Lock de Sincronización funcionó perfectamente.")
    else:
        print("⚠️ ALERTA: Hubo un fallo en la sincronización o la lógica de negocio.")