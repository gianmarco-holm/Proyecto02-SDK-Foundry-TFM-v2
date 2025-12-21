# ⚡ INICIO RÁPIDO - TFM Sistema de Aprendizaje Adaptativo

## 🎯 En 5 minutos

### 1. **Preparar entorno** (primera vez solamente)
```powershell
# Abrir PowerShell en la carpeta del proyecto
cd c:\Proyectos\IA\Azure-AI-Foundry\TFM\tfm_adaptive_learning

# Crear entorno virtual
python -m venv .venv

# Activar entorno
.\.venv\Scripts\Activate.ps1

# Instalar dependencias
pip install -r requirements.txt
pip install -r backend/requirements.txt
```

### 2. **Configurar Azure** (antes de ejecutar)
Edita `config/.env` con tus credenciales:
```
AZURE_AI_ENDPOINT="https://tu-recurso.services.ai.azure.com/models"
AZURE_AI_KEY="tu_clave_aqui"
```

### 3. **Ejecutar el sistema**
```powershell
# Con entorno activado (.venv)
python run.py
```

Esto hará automáticamente:
- ✓ Verifica requisitos
- ✓ Inicializa base de datos
- ✓ Inicia servidor en http://localhost:5000

### 4. **Abrir en navegador**
```
http://localhost:5000/frontend/index.html
```

## 📱 Uso Básico

1. **Ingresa tu nombre** → Continuar
2. **Elige modo**:
   - 📘 Tradicional (preguntas fijas)
   - 🤖 Adaptativo (IA ajusta dificultad)
3. **Responde preguntas** → Obtén resultados

## ♿ Accesibilidad

Botón en esquina superior derecha:
- 🔊 Lectura de texto
- 🔠 Fuente dislexia
- 🌙 Alto contraste
- ⏸️ Ritmo pausado

## 🐛 Solucionar Problemas

### "Error conectando con Azure"
```
→ Verifica config/.env
→ Asegúrate que AZURE_AI_ENDPOINT y AZURE_AI_KEY son correctos
```

### "Puerto 5000 ocupado"
```powershell
# Cambiar puerto en backend/app.py línea final:
app.run(host='0.0.0.0', port=5001)  # Cambiar 5000 por 5001
```

### "Base de datos no encontrada"
```powershell
# Reinicializar
python -c "from backend.database import Database; Database()"
```

## 📊 Ver Datos

### Acceder a la BD SQLite
```powershell
# Instalar sqlite CLI (opcional)
pip install sqlite-cli

# Consultar estudiantes
sqlite3 data/tfm_learning.db "SELECT * FROM students;"

# Consultar exámenes
sqlite3 data/tfm_learning.db "SELECT * FROM exams;"
```

## 🧪 Demostración Automática

Después de iniciar el servidor, en otra terminal:
```powershell
# Con entorno activado
python demo.py
```

Esto ejecutará:
- ✓ 2 exámenes de demo (tradicional + adaptativo)
- ✓ Mostrará estadísticas
- ✓ Listará resultados guardados

## 📂 Estructura Rápida

```
tfm_adaptive_learning/
├── backend/           ← Servidor Flask + IA + BD
├── frontend/          ← HTML + CSS + JS
├── data/              ← Base de datos SQLite
├── config/            ← Variables de entorno
├── run.py             ← Script de inicio
└── demo.py            ← Demostración automática
```

## 🚀 Puntos Clave

| Aspecto | Detalle |
|---------|---------|
| **API** | http://localhost:5000/api |
| **Frontend** | http://localhost:5000/frontend/index.html |
| **BD** | data/tfm_learning.db |
| **Logs** | Ver en consola del servidor |
| **Config** | config/.env |

## ✨ Características Principales

✓ Adaptatividad pedagógica real (IA Azure)  
✓ 5 opciones de accesibilidad  
✓ BD SQLite con historial completo  
✓ 10 preguntas sobre Historia del Perú  
✓ Retroalimentación inmediata  
✓ Comparación: Tradicional vs Adaptativo  

---

**¿Necesitas ayuda?** Consulta README.md para documentación completa.
