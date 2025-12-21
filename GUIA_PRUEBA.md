# 🧪 GUÍA RÁPIDA DE PRUEBA - SISTEMA RAG LIGHT

## ✅ El Sistema Está Operativo

El servidor Flask está corriendo en: **http://localhost:5000**

---

## 📋 Pasos para Probar

### 1️⃣ Iniciar el Servidor (si no está corriendo)

```powershell
cd c:\Proyectos\IA\Azure-AI-Foundry\TFM\tfm_adaptive_learning
.\.venv\Scripts\python.exe debug_server.py
```

Deberías ver:
```
✅ Flask importado exitosamente
✅ Base de datos inicializada
✅ Base de datos contiene 23 preguntas
✅ Aplicación Flask importada exitosamente

🌐 SERVIDOR INICIADO EN http://localhost:5000
   Abre el navegador y ve a http://localhost:5000
   Presiona CTRL+C para detener el servidor

 * Running on http://127.0.0.1:5000
```

### 2️⃣ Abrir el Navegador

Ve a: **http://localhost:5000**

### 3️⃣ Probar Examen Tradicional

1. Escribe tu nombre (ej: "Juan Pérez")
2. Haz clic en **Examen Tradicional**
3. Responde todas las 23 preguntas (sin reintentos)
4. Verifica que pasa automáticamente a la siguiente pregunta

**Características**:
- ✅ Orden fijo de 23 preguntas
- ✅ Sin opción de reintentar
- ✅ Muestra respuesta correcta inmediatamente

### 4️⃣ Probar Examen Adaptativo

1. Escribe otro nombre (ej: "María García")
2. Haz clic en **Examen Adaptativo**
3. Responde preguntas que se adaptan según respuestas
4. Verifica que la dificultad aumenta/disminuye

**Características**:
- ✅ Dificultad se ajusta (1-10)
- ✅ Preguntas del mismo nivel de dificultad
- ✅ Mensajes de estímulo/retroalimentación

---

## 🧐 Verificar el Funcionamiento

### Abrir la Consola del Navegador (F12)

En la pestaña **Console** deberías ver:
- ✅ API calls a `/api/exam/start`
- ✅ API calls a `/api/exam/answer`
- ✅ Respuestas exitosas (status 200)
- ❌ Errores de conexión (si los hay)

### Revisar Logs del Servidor

En la terminal donde corre el servidor, deberías ver:
```
GET / HTTP/1.1" 200
GET /styles.css HTTP/1.1" 200
GET /app.js HTTP/1.1" 200
POST /api/exam/start HTTP/1.1" 200
POST /api/exam/answer HTTP/1.1" 200
```

---

## 🚨 Si Algo No Funciona

### La página es blanca / no carga

**Solución**:
```powershell
# Verifica que el servidor está corriendo en http://127.0.0.1:5000
# Si no, reinicia con:
Get-Process python | Stop-Process -Force
cd c:\Proyectos\IA\Azure-AI-Foundry\TFM\tfm_adaptive_learning
.\.venv\Scripts\python.exe debug_server.py
```

### Los estilos (CSS) no se aplican

**Solución**: 
- El archivo `app.py` en línea 52 debe ser:
  ```python
  app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
  ```
- Si tiene `static_url_path="/static"`, cámbialo a `""`

### No puedo seleccionar el modo de examen

**Solución**:
- Abre F12 → Console → verifica errores de JavaScript
- Asegúrate que `app.js` está cargando (ves "Loaded successfully" en console)
- Verifica que el servidor tiene 23 preguntas en BD

---

## 📊 Verificación de BD (Opcional)

Para verificar que hay 23 preguntas en la BD:

```powershell
cd c:\Proyectos\IA\Azure-AI-Foundry\TFM\tfm_adaptive_learning

python -c "
from backend.database import Database
db = Database()
questions = db.get_all_questions()
print(f'Preguntas en BD: {len(questions)}')
for i, q in enumerate(questions[:3], 1):
    print(f'{i}. {q[\"question\"][:50]}...')
"
```

---

## 🎯 Casos de Uso para Probar

### Caso 1: Examen Perfecto (Tradicional)
- Responde todas correctamente
- Observa cómo avanza automáticamente
- Verifica resultado: 100%

### Caso 2: Examen Irregular (Adaptativo)  
- Responde correcta, correcta, incorrecta, correcta, etc.
- Observa cómo cambia la dificultad
- Verifica feedback personalizado

### Caso 3: Múltiples Estudiantes
- Registra varios estudiantes
- Verifica que cada uno tiene su progreso independiente
- Consulta resultados en `/api/students`

---

## 📱 URLs de Referencia

| URL | Descripción |
|-----|-----------|
| `http://localhost:5000` | Página principal del sistema |
| `http://localhost:5000/health` | Verificar que el servidor está activo |
| `http://localhost:5000/api/students` | Ver todos los estudiantes registrados |

---

## 💾 Datos Persistentes

Todos los datos se guardan en: `data/tfm_learning.db`

Contiene:
- 23 preguntas de Historia del Perú
- Estudiantes registrados
- Exámenes realizados
- Respuestas de estudiantes

---

**¡Sistema listo para pruebas completas! 🎉**

*Si tienes algún problema, revisa los logs del servidor o la consola del navegador (F12)*
