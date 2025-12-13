const API_BASE_URL = 'http://127.0.0.1:5000';

document.addEventListener('DOMContentLoaded', () => {
    // Verificar si hay un token de sesión al cargar la página
    if (localStorage.getItem('token')) {
        showClassesView();
        fetchClases();
    } else {
        showLoginView();
    }
});

// --- VISTAS Y ESTADO ---

function showLoginView() {
    document.getElementById('login-view').style.display = 'block';
    document.getElementById('clases-view').style.display = 'none';
    document.getElementById('logout-btn').style.display = 'none';
}

function showClassesView() {
    document.getElementById('login-view').style.display = 'none';
    document.getElementById('clases-view').style.display = 'block';
    document.getElementById('logout-btn').style.display = 'block';
    document.getElementById('user-display').textContent = `(Usuario: ${localStorage.getItem('username')})`;
}

// --- AUTENTICACIÓN ---

async function login() {
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const msgElement = document.getElementById('login-message');
    msgElement.textContent = '';

    try {
        const response = await fetch(`${API_BASE_URL}/login`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ username, password })
        });
        const data = await response.json();

        if (response.ok) {
            // Guardar el token (simulando una sesión)
            localStorage.setItem('token', data.token); 
            localStorage.setItem('username', username);
            showClassesView();
            fetchClases();
        } else {
            msgElement.textContent = data.message || 'Error de autenticación.';
        }
    } catch (error) {
        msgElement.textContent = 'Error de conexión con el servidor.';
    }
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    showLoginView();
    // Limpieza adicional si necesitas invalidar la sesión en el backend
    fetch(`${API_BASE_URL}/logout`, { method: 'POST' }); 
}


// --- LÓGICA DE CLASES ---

async function fetchClases() {
    const listElement = document.getElementById('clases-list');
    listElement.innerHTML = '<p>Cargando clases...</p>';
    const token = localStorage.getItem('token');

    try {
        const response = await fetch(`${API_BASE_URL}/clases`, {
            headers: {'Authorization': `Bearer ${token}`}
        });
        const clases = await response.json();
        
        if (response.ok) {
            renderClases(clases);
        } else {
            listElement.innerHTML = `<p class="error">Error al cargar clases: ${clases.message}. Intente iniciar sesión de nuevo.</p>`;
            if (response.status === 401) logout();
        }

    } catch (error) {
        listElement.innerHTML = `<p class="error">Error de conexión: El servidor no responde.</p>`;
    }
}

function renderClases(clases) {
    const listElement = document.getElementById('clases-list');
    listElement.innerHTML = ''; // Limpiar la lista

    clases.forEach(clase => {
        const disponible = clase.cupo_disponible > 0;
        const porcentaje = (clase.reservas_actuales / clase.cupo_maximo) * 100;

        const itemHTML = `
            <div class="clase-item">
                <div class="clase-info">
                    <h3>${clase.nombre} - ${clase.hora_inicio.substring(0, 5)}</h3>
                    <p>Cupos: ${clase.reservas_actuales}/${clase.cupo_maximo}</p>
                    <div class="cupo-bar ${disponible ? '' : 'cupo-full'}">
                        <div class="cupo-progress" style="width: ${porcentaje}%;"></div>
                    </div>
                </div>
                <button 
                    class="reserve-btn" 
                    data-clase-id="${clase.id}"
                    onclick="reservar(${clase.id}, this)"
                    ${disponible ? '' : 'disabled'}
                >
                    ${disponible ? 'Reservar' : 'Clase Llena'}
                </button>
            </div>
        `;
        listElement.innerHTML += itemHTML;
    });
}

// --- LÓGICA DE RESERVA (PRUEBA DE SINCRONIZACIÓN) ---

async function reservar(claseId, buttonElement) {
    const token = localStorage.getItem('token');
    
    // Deshabilitar el botón inmediatamente para evitar clics dobles rápidos
    buttonElement.disabled = true;
    buttonElement.textContent = 'Reservando...';
    
    try {
        const response = await fetch(`${API_BASE_URL}/reservar/${claseId}`, {
            method: 'POST',
            headers: {'Authorization': `Bearer ${token}`}
        });
        const data = await response.json();

        if (response.ok) {
            alert(`✅ Éxito: ${data.message}`);
        } else if (response.status === 409) {
            // Este es el resultado que ocurre por la sincronización (Lock)
            alert(`🛑 Fallo por Sincronización: ${data.message}`); 
        } else {
            alert(`❌ Error al reservar: ${data.message}`);
        }

        // Recargar el listado para ver el nuevo cupo
        fetchClases();

    } catch (error) {
        alert('Error de conexión al intentar reservar.');
    } finally {
        // El botón será habilitado/deshabilitado correctamente por fetchClases()
    }
}