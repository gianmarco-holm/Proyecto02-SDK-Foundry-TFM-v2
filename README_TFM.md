# TFM - Sistema de Aprendizaje Adaptativo para Historia del Perú

## 🎓 Descripción

Prototipo de Agente Tutor Inteligente (ATI) que utiliza IA para enseñar Historia del Perú con adaptatividad y refuerzos personalizados.

## 🚀 Características

- **Modo Adaptativo**: Ajusta la dificultad según el desempeño del alumno
- **Modo Estático**: Cuestionario fijo sin personalización (grupo de control)
- **Sistema de Refuerzos**: Proporciona ayuda visual y texto simplificado tras errores consecutivos
- **Interfaz Moderna**: Modo claro/oscuro, diseño responsivo
- **Estadísticas en Tiempo Real**: Seguimiento de progreso del alumno

## 📁 Estructura del Proyecto

```
Proyecto02-SDK-Foundry-TFM/
├── index.html              # Interfaz principal
├── styles.css              # Estilos CSS separados
├── app.js                  # Lógica JavaScript del frontend
├── test_tfm.py            # Script de pruebas
├── src/
│   ├── api_complete.py    # Servidor Flask API
│   ├── assistant_rag.py   # Agente Tutor Inteligente
│   ├── rag_system.py      # Base de conocimiento
│   └── chat_client.py     # Cliente Azure AI Foundry
├── knowledge_base/
│   ├── preguntas_historia.json  # Preguntas de Historia del Perú
│   └── recursos_historia.json   # Recursos de refuerzo
└── config/
    └── .env               # Variables de entorno
```

## 🔧 Instalación

### 1. Clonar el repositorio
```bash
cd "c:\Users\gianmarco.holgado_bl\Documents\Azure IA Foundry\Proyecto02-SDK-Foundry-TFM"
```

### 2. Crear entorno virtual (si no existe)
```powershell
python -m venv .venv
```

### 3. Activar entorno virtual
```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Instalar dependencias
```powershell
pip install flask==3.0.0 flask-cors==4.0.0 python-dotenv==1.0.0 azure-ai-inference==1.0.0b4 azure-core==1.29.5
```

## 🎮 Uso

### Iniciar el Servidor API

```powershell
# Desde el directorio raíz del proyecto
.\.venv\Scripts\python.exe -m src.api_complete
```

El servidor estará disponible en: `http://localhost:5001`

### Abrir la Interfaz Web

1. Abre el archivo `index.html` en tu navegador
2. O haz doble clic en el archivo
3. O usa:
```powershell
Start-Process "index.html"
```

## 📖 Cómo Usar el Sistema

1. **Selecciona un Modo**:
   - **Modo Adaptativo**: El sistema ajusta la dificultad automáticamente
   - **Modo Estático**: Preguntas en orden fijo

2. **Responde las Preguntas**:
   - Escribe tu respuesta en el campo de texto
   - Presiona Enter o clic en "Enviar"

3. **Observa el Comportamiento**:
   - **Si aciertas**: La dificultad sube (+1)
   - **Si fallas**: La dificultad baja (-1)
   - **Si fallas 2 veces seguidas**: Recibirás un refuerzo con imagen y texto simplificado

4. **Modo Claro/Oscuro**:
   - Haz clic en el botón superior derecho para cambiar el tema

## 🧪 Ejecutar Pruebas

```powershell
.\.venv\Scripts\python.exe test_tfm.py
```

## 🔍 Endpoints de la API

### GET `/api/health`
Verifica el estado del servidor
```json
{
  "status": "healthy",
  "service": "Green Dream Chat API",
  "version": "1.0.0",
  "assistant_initialized": true
}
```

### POST `/api/chat`
Envía una respuesta del alumno
```json
{
  "user_id": "alumno_123",
  "respuesta_alumno": "Cusco",
  "modo_inicio": "adaptativo"
}
```

Respuesta:
```json
{
  "tipo": "pregunta",
  "texto": "¿Cuál era la capital del Imperio Inca?",
  "url_imagen": null
}
```

## 🎨 Características de la Interfaz

- ✅ Diseño responsivo (móvil y escritorio)
- ✅ Modo claro/oscuro con persistencia
- ✅ Animaciones suaves
- ✅ Estadísticas en tiempo real
- ✅ Indicador de estado de conexión
- ✅ Panel lateral informativo
- ✅ Chat integrado en la página principal

## 📊 Base de Conocimiento

### Preguntas de Historia del Perú
- 5 preguntas de ejemplo (Incas, Independencia)
- Niveles de dificultad del 1 al 10
- Temas: Incas, Independencia

### Recursos de Refuerzo
- Texto simplificado para niños de primaria
- URLs de imágenes educativas
- Organizados por tema

## 🔐 Configuración de Azure

Edita el archivo `config/.env` con tus credenciales:

```env
AZURE_AI_ENDPOINT="tu-endpoint"
AZURE_AI_KEY="tu-clave"
```

## 🐛 Solución de Problemas

### Error: "Failed to fetch"
- Asegúrate de que el servidor API esté corriendo
- Verifica que el puerto 5001 esté disponible
- Revisa la consola del navegador (F12)

### Error: "Module not found"
```powershell
pip install -r requirements.txt
```

### El servidor no inicia
- Verifica que el entorno virtual esté activado
- Comprueba que todas las dependencias estén instaladas
- Revisa el archivo `.env`

## 📝 Notas Técnicas

- **Backend**: Flask (Python 3.12)
- **Frontend**: HTML5, CSS3, JavaScript vanilla
- **IA**: Azure AI Foundry
- **Persistencia**: En memoria (desarrollo)

## 🔄 Próximas Mejoras

- [ ] Persistencia en base de datos
- [ ] Más preguntas y temas
- [ ] Gráficos de progreso
- [ ] Exportar resultados
- [ ] Modo multijugador
- [ ] Integración con Azure Blob Storage para imágenes

## 📧 Contacto

Para preguntas o sugerencias sobre este prototipo TFM, contacta al desarrollador.

---

**Versión**: 1.0.0  
**Última actualización**: Noviembre 2025
