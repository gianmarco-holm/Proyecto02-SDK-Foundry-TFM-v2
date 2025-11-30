// TFM - Sistema de Aprendizaje Adaptativo - JavaScript

// Configuración
const API_URL = 'http://localhost:5001/api/chat';
const HEALTH_URL = 'http://localhost:5001/api/health';
const USER_ID = 'alumno_piloto_' + Date.now();

// Estado de la aplicación
let modoSeleccionado = null;
let isProcessing = false;
let stats = {
    preguntas: 0,
    aciertos: 0,
    dificultad: 5,
    errores: 0
};

// Elementos DOM
const themeToggle = document.getElementById('theme-toggle');
const btnModoAdaptativo = document.getElementById('btn-modo-adaptativo');
const btnModoEstatico = document.getElementById('btn-modo-estatico');
const chatMessages = document.getElementById('chat-messages');
const chatInput = document.getElementById('chat-input');
const sendButton = document.getElementById('send-button');
const typingIndicator = document.getElementById('typing-indicator');

// Theme Toggle
themeToggle.addEventListener('click', () => {
    document.body.classList.toggle('dark-mode');
    const icon = themeToggle.querySelector('i');
    const text = themeToggle.querySelector('span');
    
    if (document.body.classList.contains('dark-mode')) {
        icon.className = 'fas fa-sun';
        text.textContent = 'Modo Claro';
        localStorage.setItem('theme', 'dark');
    } else {
        icon.className = 'fas fa-moon';
        text.textContent = 'Modo Oscuro';
        localStorage.setItem('theme', 'light');
    }
});

// Cargar tema guardado
const savedTheme = localStorage.getItem('theme');
if (savedTheme === 'dark') {
    document.body.classList.add('dark-mode');
    themeToggle.querySelector('i').className = 'fas fa-sun';
    themeToggle.querySelector('span').textContent = 'Modo Claro';
}

// Botones de Modo
btnModoAdaptativo.addEventListener('click', () => iniciarSesion('adaptativo'));
btnModoEstatico.addEventListener('click', () => iniciarSesion('estatico'));

// Iniciar sesión
async function iniciarSesion(modo) {
    console.log(`🚀 Iniciando sesión en Modo ${modo}...`);
    
    modoSeleccionado = modo;
    
    // Actualizar UI
    btnModoAdaptativo.classList.remove('active');
    btnModoEstatico.classList.remove('active');
    
    if (modo === 'adaptativo') {
        btnModoAdaptativo.classList.add('active');
    } else {
        btnModoEstatico.classList.add('active');
    }
    
    // Habilitar input
    chatInput.disabled = false;
    sendButton.disabled = false;
    chatInput.focus();
    
    // Agregar mensaje de sistema
    agregarMensaje(`Iniciando sesión en Modo ${modo === 'adaptativo' ? 'Adaptativo' : 'Estático'}...`, 'bot');
    
    try {
        mostrarTyping(true);
        
        // Solicitar primera pregunta
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: USER_ID,
                respuesta_alumno: null,
                modo_inicio: modo
            })
        });
        
        mostrarTyping(false);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log('📦 Respuesta recibida:', data);
        
        procesarRespuesta(data);
        
    } catch (error) {
        console.error('❌ Error al iniciar sesión:', error);
        mostrarTyping(false);
        agregarMensaje('Error al iniciar la sesión. Revisa la consola.', 'bot');
        console.error('Detalles del error:', error.message);
    }
}

// Enviar mensaje
async function enviarMensaje() {
    const mensaje = chatInput.value.trim();
    if (!mensaje || isProcessing || !modoSeleccionado) return;
    
    // Mostrar mensaje del usuario
    agregarMensaje(mensaje, 'user');
    chatInput.value = '';
    
    // Deshabilitar input
    isProcessing = true;
    chatInput.disabled = true;
    sendButton.disabled = true;
    sendButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Enviando...';
    
    mostrarTyping(true);
    
    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: USER_ID,
                respuesta_alumno: mensaje,
                modo_inicio: modoSeleccionado
            })
        });
        
        mostrarTyping(false);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log('📦 Respuesta recibida:', data);
        
        procesarRespuesta(data);
        
        // Actualizar estadísticas
        stats.preguntas++;
        actualizarEstadisticas();
        
    } catch (error) {
        console.error('❌ Error enviando mensaje:', error);
        mostrarTyping(false);
        agregarMensaje('Error de conexión con la API: ' + error.message, 'bot');
    } finally {
        isProcessing = false;
        chatInput.disabled = false;
        sendButton.disabled = false;
        sendButton.innerHTML = '<i class="fas fa-paper-plane"></i> Enviar';
        chatInput.focus();
    }
}

// Procesar respuesta del servidor
function procesarRespuesta(data) {
    if (data.tipo === 'pregunta') {
        agregarMensaje(data.texto, 'bot');
    } else if (data.tipo === 'refuerzo') {
        agregarMensaje(data.texto, 'bot refuerzo');
        
        if (data.url_imagen) {
            const img = document.createElement('img');
            img.src = data.url_imagen;
            img.alt = 'Imagen de refuerzo';
            img.style.maxWidth = '100%';
            img.style.borderRadius = '10px';
            img.style.marginTop = '1rem';
            
            const lastMessage = chatMessages.lastElementChild;
            lastMessage.appendChild(img);
        }
        
        stats.errores = 0; // Reset errores después de refuerzo
    } else if (data.tipo === 'error') {
        agregarMensaje(`⚠️ Error: ${data.texto}`, 'bot');
    } else {
        agregarMensaje(JSON.stringify(data), 'bot');
    }
}

// Agregar mensaje al chat
function agregarMensaje(texto, tipo) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${tipo}`;
    messageDiv.innerHTML = texto.replace(/\n/g, '<br>');
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Mostrar/ocultar typing indicator
function mostrarTyping(mostrar) {
    typingIndicator.style.display = mostrar ? 'flex' : 'none';
    if (mostrar) {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
}

// Actualizar estadísticas en UI
function actualizarEstadisticas() {
    document.getElementById('stat-preguntas').textContent = stats.preguntas;
    document.getElementById('stat-aciertos').textContent = stats.aciertos;
    document.getElementById('stat-dificultad').textContent = stats.dificultad;
    document.getElementById('stat-errores').textContent = stats.errores;
}

// Event listeners
sendButton.addEventListener('click', enviarMensaje);

chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        enviarMensaje();
    }
});

// Verificar estado de la API al cargar
async function verificarAPI() {
    try {
        const response = await fetch(HEALTH_URL);
        const data = await response.json();
        console.log('🏥 Estado de la API:', data);
        
        if (data.status === 'healthy' && data.assistant_initialized) {
            console.log('✅ API funcionando correctamente');
            return true;
        } else {
            console.warn('⚠️ API disponible pero asistente no inicializado');
            return false;
        }
    } catch (error) {
        console.error('❌ API no disponible:', error);
        agregarMensaje('⚠️ No se puede conectar con el servidor. Asegúrate de que la API esté corriendo en http://localhost:5001', 'bot');
        return false;
    }
}

// Inicialización
window.addEventListener('load', async () => {
    console.log('🎓 Sistema TFM cargado');
    await verificarAPI();
});
