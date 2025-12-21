# 🎓 TFM - Sistema de Aprendizaje Adaptativo Inclusivo para Historia del Perú

**Trabajo Final de Máster en Inteligencia Artificial**  
*Colegio Karol Wojtyla - Educación Primaria Inclusiva*

---

## 📋 Descripción del Proyecto

Sistema educativo innovador que integra **Inteligencia Artificial** (Azure AI Foundry) para crear experiencias de aprendizaje **personalizadas** y **pedagógicamente fundamentadas**.

### Modos de Evaluación
- **📘 Tradicional**: Examen de control con 5 preguntas fijas
- **🤖 Adaptativo**: Sistema inteligente con andamiaje pedagógico y feedback personalizado por IA

### Características Principales
- 🎭 **Sistema de Gamificación**: Avatares, niveles y perfiles de aprendizaje
- ♿ **Inclusión Educativa**: Accesibilidad completa (TTS, dislexia, alto contraste)
- 🤖 **IA Personalizada**: Feedback adaptado al perfil del estudiante

---

## 🎯 Modelo Pedagógico

### Andamiaje (Scaffolding)
```
Respuesta Correcta → Feedback positivo + Siguiente pregunta
Primer Error       → "Intentémoslo otra vez" + Opciones barajeadas
Segundo Error      → Explicación personalizada de IA + Siguiente pregunta
```

### Sistema de Perfiles

#### 🐾 Avatares (6 compañeros de aprendizaje)
| Avatar | Nombre | Estilo de Feedback |
|--------|--------|-------------------|
| 🦜 | Loro Sabio | Curiosidad y preguntas |
| 🐆 | Jaguar Veloz | Rapidez mental y agilidad |
| 🐢 | Tortuga Sabia | Aprendizaje paso a paso |
| 🐒 | Mono Aventurero | Tono juguetón |
| 🦙 | Llama Andina | Esfuerzo y constancia |
| 🦅 | Cóndor Majestuoso | Visión amplia |

#### 📚 Estilos de Aprendizaje
| Estilo | Longitud del Feedback |
|--------|----------------------|
| 📖 Detallado | 4-5 oraciones |
| 💡 Con Ejemplos | 3-4 oraciones |
| ⚡ Breve | Máximo 2 oraciones |

#### 🏆 Sistema de Niveles
| Nivel | Nombre | Requisito |
|-------|--------|-----------|
| 1 | 🐢 Explorador | Inicio |
| 2 | 🐒 Aventurero | ≥60% correcto |
| 3 | 🐆 Sabio Inca | 100% (≥3 preguntas) |

---

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────────────────────┐
│                    FRONTEND                              │
│  HTML5 + CSS3 + JavaScript (Vanilla)                    │
│  - Sistema de perfiles y gamificación                   │
│  - Accesibilidad completa                               │
└─────────────────────────────────────────────────────────┘
                         │ API REST
                         ▼
┌─────────────────────────────────────────────────────────┐
│                    BACKEND                               │
│  Python 3.12 + Flask                                    │
│  - ai_tutor.py: Lógica adaptativa + Perfiles           │
│  - database.py: SQLite                                  │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                AZURE AI FOUNDRY                          │
│  gpt-4o-mini con prompt personalizado                   │
└─────────────────────────────────────────────────────────┘
```

### Estructura de Archivos
```
tfm_adaptive_learning/
├── backend/
│   ├── app.py              # API REST Flask
│   ├── ai_tutor.py         # IA + Perfiles
│   ├── database.py         # SQLite
│   └── prompts.py          # Prompts IA
├── frontend/
│   ├── index.html          # Interfaz
│   ├── styles.css          # Estilos + gamificación
│   └── app.js              # Lógica + niveles
├── data/
│   └── tfm_learning.db     # Base de datos
├── config/
│   └── .env                # Credenciales Azure
├── docs/
│   └── METODOLOGIA_TFM.md  # Documentación metodológica
└── README.md
```

---

## 🚀 Instalación

### 1. Configurar Entorno
```powershell
cd c:\Proyectos\IA\Azure-AI-Foundry\TFM\tfm_adaptive_learning
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configurar Azure (`config/.env`)
```dotenv
AZURE_AI_ENDPOINT="https://tu-recurso.cognitiveservices.azure.com/"
AZURE_AI_KEY="tu_clave"
AZURE_AI_DEPLOYMENT="nombre-deployment"
```

### 3. Ejecutar
```powershell
python backend/app.py
```

Acceder: `http://localhost:5000`

---

## 🎮 Flujo de Usuario

```
Bienvenida → Selección Modo → Perfil (avatar+estilo) → Examen → Resultados
```

### Feedback de IA Personalizado

El sistema **obliga** a la IA a personalizar según:
- 🎭 Avatar elegido
- 📚 Estilo de aprendizaje
- 🏆 Nivel actual

**Ejemplo** (🐆 Jaguar + Ejemplos + Explorador):
```
🐆 🎓 La respuesta correcta es: B) Audiencia

💡 ¡Jaguar Veloz! Con tu mente ágil, vamos a entender esto 
rápido. La Audiencia era como un grupo de jueces, parecido 
a cuando un árbitro decide quién ganó en un partido.

🐢 ¡Vamos con la siguiente pregunta, Jaguar Veloz! 💪
```

---

## 📊 Base de Datos

### Tablas Principales
- `students`: Estudiantes registrados
- `exams`: Exámenes con perfil (avatar, estilo)
- `answers`: Respuestas con tracking de IA
- `final_ai_feedback`: Feedback final para investigación
- `ai_feedback`: Prompts y tokens utilizados

### Métricas para Investigación
| Métrica | Campo | Uso |
|---------|-------|-----|
| Uso de IA | `ai_explanation_used` | % intervención |
| Intentos | `attempt_number` | Efectividad andamiaje |
| Tokens | `tokens_used` | Costo/eficiencia |
| Perfil | `avatar`, `learning_style` | Segmentación |

---

## 🔌 API REST

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/student/register` | Registrar estudiante |
| POST | `/api/exam/start` | Iniciar examen |
| POST | `/api/exam/answer` | Enviar respuesta + perfil |
| POST | `/api/exam/finish` | Finalizar + feedback IA |
| GET | `/api/statistics` | Estadísticas globales |

---

## 🛠️ Tecnologías

| Componente | Tecnología |
|------------|------------|
| Backend | Python 3.12 + Flask |
| Frontend | HTML5 + CSS3 + JS ES6+ |
| BD | SQLite |
| IA | Azure OpenAI (gpt-4o-mini) |

---

## 📝 Changelog

### v2.0.0 (Diciembre 2024)
- ✨ Sistema de perfiles (6 avatares)
- ✨ 3 estilos de aprendizaje
- ✨ 3 niveles con progresión
- ✨ Feedback IA personalizado obligatorio
- 🗃️ Tablas para investigación

### v1.0.0 (Noviembre 2024)
- 🎓 Sistema base
- 📘 Modo Tradicional
- 🤖 Modo Adaptativo
- ♿ Accesibilidad

---

## 📄 Licencia

Proyecto académico - TFM en Inteligencia Artificial.
