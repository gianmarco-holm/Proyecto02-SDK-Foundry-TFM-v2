# 🎓 TFM - Sistema de Aprendizaje Adaptativo Inclusivo

**Trabajo Final de Máster en Inteligencia Artificial**  
*Sistema de evaluación educativa con IA para Historia del Perú - Educación Primaria*

**Autor:** [Gianmarco Holgado](https://www.linkedin.com/in/gianmarco-holm/)

---

## 📋 Descripción del Proyecto

Sistema educativo que integra **Inteligencia Artificial** (Azure AI Foundry) para crear experiencias de aprendizaje **personalizadas** con andamiaje pedagógico.

### Modos de Evaluación

| Modo                 | Descripción                                                                      |
|----------------------|----------------------------------------------------------------------------------|
| 📘 **Tradicional**   | Examen de control con preguntas fijas, sin *feedback* durante el examen            |
| 🤖 **Adaptativo**    | Sistema inteligente que ajusta dificultad y proporciona *feedback* personalizado   |

### Selección de Época

Antes de iniciar el examen, el estudiante elige la época:
- Perú Antiguo
- Perú Virreinal
- Perú Republicano

Cada época tiene un banco de 20 preguntas y el examen selecciona 10 al azar.

### Características Principales

- 🎭 **Gamificación**: Avatares, niveles y perfiles de aprendizaje
- ♿ **Inclusión Educativa**: *Text-to-Speech*, fuente para dislexia, alto contraste
- 🤖 **IA Personalizada**: *Feedback* adaptado al estilo de cada estudiante

---

## 🏗️ Arquitectura del Sistema

```sh
┌─────────────────────────────────────────────────────────────┐
│                      NAVEGADOR WEB                          │
│           HTML5 + CSS3 + JavaScript (*Vanilla*)             │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP/REST (JSON)
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    SERVIDOR FLASK                           │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────┐   │
│  │    app.py      │  │  ai_tutor.py   │  │ database.py  │   │
│  │  API REST      │→ │ Lógica IA      │→ │   SQLite     │   │
│  │  *Endpoints*   │  │ Andamiaje      │  │   ORM        │   │
│  └────────────────┘  └───────┬────────┘  └──────────────┘   │
└──────────────────────────────┼──────────────────────────────┘
                               │ API Inference
                               ▼
                    ┌──────────────────────┐
                    │   AZURE AI FOUNDRY   │
                    │     gpt-4o-mini      │
                    └──────────────────────┘
```

### Estructura de Carpetas

```sh
tfm_adaptive_learning/
├── run.py                  # Script principal de inicio
├── requirements.txt        # Dependencias Python
├── backend/
│   ├── app.py              # API REST Flask (endpoints)
│   ├── ai_tutor.py         # Lógica adaptativa + IA
│   ├── database.py         # Gestión SQLite
│   └── prompts.py          # *Prompts* para Azure AI
├── frontend/
│   ├── index.html          # Interfaz de usuario
│   ├── styles.css          # Estilos + accesibilidad
│   └── app.js              # Lógica cliente
├── data/
│   ├── init_db.sql         # Script inicialización BD
│   └── tfm_learning.db     # Base de datos (auto-generada)
├── config/
│   └── .env                # Credenciales Azure (crear)
└── docs/
    └── METODOLOGIA_TFM.md  # Documentación académica
```

---

## 📊 Diagrama Entidad-Relación (DER)

```sh
┌─────────────────────┐       ┌─────────────────────────────────────┐
│      STUDENTS       │       │              EXAMS                  │
├─────────────────────┤       ├─────────────────────────────────────┤
│ PK id              │───┐   │ PK id                               │
│    name (UNIQUE)   │   │   │ FK student_id ─────────────────────┘
│    created_at      │   │   │    exam_mode (tradicional/adaptativo)
└─────────────────────┘   │   │    total_questions                  │
                          │   │    correct_answers                  │
                          │   │    score                            │
                          │   │    avatar                           │
                          │   │    learning_style                   │
                          │   │    exam_date                        │
                          └───│    responses (JSON)                 │
                              └──────────────┬──────────────────────┘
                                             │
                                             │ 1:N
                                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                            ANSWERS                                  │
├─────────────────────────────────────────────────────────────────────┤
│ PK id                                                               │
│ FK exam_id ─────────────────────────────────────────────────────────┘
│    question_number                                                  │
│    question_text                                                    │
│    student_answer                                                   │
│    correct_answer                                                   │
│    is_correct                                                       │
│    difficulty_level                                                 │
│    feedback                                                         │
│    attempt_number          ← Intentos por pregunta (andamiaje)      │
│    hint_shown              ← Pista mostrada                         │
│    ai_explanation_used     ← IA intervino                           │
│    timestamp                                                        │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 │ 1:N
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          AI_FEEDBACK                                │
├─────────────────────────────────────────────────────────────────────┤
│ PK id                                                               │
│ FK answer_id ───────────────────────────────────────────────────────┘
│    model_name              ← Modelo usado (gpt-4o-mini)             │
│    prompt_used             ← *Prompt* enviado a la IA               │
│    explanation_text        ← Respuesta de la IA                     │
│    tokens_used             ← *Tokens* consumidos                    │
│    timestamp                                                        │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Instalación y Ejecución

### Requisitos Previos

- Python 3.9 o superior
- Cuenta en Azure con acceso a Azure AI Foundry
- Git (opcional)

### Paso 1: Clonar o Descargar el Proyecto

```bash
git clone <url-del-repositorio>
cd tfm_adaptive_learning
```

### Paso 2: Crear Entorno Virtual

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux/Mac:**

```bash
python -m venv .venv
source .venv/bin/activate
```

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

### Paso 4: Configurar Azure AI

Crear el archivo `config/.env` con tus credenciales:

```env
AZURE_AI_ENDPOINT=https://tu-recurso.services.ai.azure.com/models
AZURE_AI_KEY=tu_clave_api_aqui
```

### Paso 5: Ejecutar el Sistema

```bash
python run.py
```

El sistema automáticamente:

- ✅ Verifica las dependencias
- ✅ Crea la base de datos SQLite
- ✅ Inicia el servidor Flask en <http://localhost:5000>

### Paso 6: Acceder a la Aplicación

Abrir en el navegador:

```sh
http://localhost:5000
```

---

## ☁️ Despliegue Gratis en Render (Recomendado)

### 1) Subir el repo a GitHub
- Render despliega desde GitHub. Asegúrate de subir los cambios (sin `config/.env`).

### 2) Crear el servicio en Render
- New + → Web Service → conecta tu repo
- Runtime: Python
- Build Command:
```bash
pip install -r requirements.txt
```
- Start Command:
```bash
gunicorn backend.app:app --bind 0.0.0.0:$PORT
```

### 3) Variables de entorno en Render
Configura en "Environment":
```
AZURE_AI_ENDPOINT
AZURE_AI_KEY
AZURE_AI_DEPLOYMENT
AZURE_AI_API_VERSION
```

### 4) Listo
- Render te dará una URL pública para acceder al sistema.

---

## 🎮 Uso del Sistema

### Flujo Principal

```sh
Tradicional: 1. Ingresar nombre + época → 2. Elegir modo → 3. Responder → 4. Ver resultados
Adaptativo:  1. Ingresar nombre + época → 2. Elegir modo → 3. Seleccionar perfil → 4. Responder → 5. Ver resultados
```

### Modelo Pedagógico (Andamiaje)

| Situación | Acción del Sistema |
|-----------|-------------------|
| ✅ Respuesta correcta | *Feedback* positivo → Siguiente pregunta |
| ❌ Primer error | "Intentémoslo otra vez" + opciones barajeadas |
| ❌ Segundo error | Explicación de IA personalizada → Siguiente pregunta |

### Sistema de Perfiles

**Avatares disponibles:**

| Avatar | Nombre | Estilo de *Feedback* |
|--------|--------|---------------------|
| 🦜 | Loro Sabio | Curiosidad y preguntas |
| 🐆 | Jaguar Veloz | Rapidez y agilidad |
| 🐢 | Tortuga Sabia | Paso a paso |
| 🐒 | Mono Aventurero | Tono juguetón |
| 🦙 | Llama Andina | Esfuerzo y constancia |
| 🦅 | Cóndor Majestuoso | Visión amplia |

**Estilos de aprendizaje:**

- 📖 Detallado (4-5 oraciones)
- 💡 Con Ejemplos (3-4 oraciones)
- ⚡ Breve (máximo 2 oraciones)

---

## 🔌 API REST

| Método | *Endpoint* | Descripción |
|--------|----------|-------------|
| POST | `/api/student/register` | Registrar estudiante |
| POST | `/api/exam/start` | Iniciar examen (modo, perfil) |
| POST | `/api/exam/answer` | Enviar respuesta |
| POST | `/api/exam/finish` | Finalizar y obtener resultados |
| GET | `/api/statistics` | Estadísticas del sistema |

---

## 🛠️ Tecnologías Utilizadas

| Componente | Tecnología | Versión |
|------------|------------|---------|
| *Backend* | Python + Flask | 3.9+ / 3.0 |
| *Frontend* | HTML5, CSS3, JavaScript | ES6+ |
| Base de Datos | SQLite | 3 |
| IA | Azure AI Foundry | gpt-4o-mini |
| Accesibilidad | *Web Speech API* | Nativa |

---

## ♿ Opciones de Accesibilidad

El sistema incluye un panel de accesibilidad con:

- 🔊 **Lectura de texto**: Síntesis de voz para pantallas y preguntas
- 🔠 **Fuente dislexia**: Tipografía amigable para dislexia
- 🌙 **Alto contraste**: Modo oscuro con alto contraste
- ⏸️ **Ritmo pausado**: Retrasa la interacción para dar más tiempo de lectura

---

## 📚 Guía rápida para juniors

### 1) ¿Qué hace este proyecto?
Es una app web que permite tomar exámenes de Historia del Perú. Tiene dos modos:
- Tradicional: preguntas fijas, sin ayuda durante el examen.
- Adaptativo: la IA ajusta la dificultad y da explicaciones cuando hay errores.

### 2) ¿Dónde está cada parte?
- `frontend/index.html`: estructura de pantallas y textos.
- `frontend/styles.css`: estilos y accesibilidad.
- `frontend/app.js`: flujo de pantallas, lógica de examen y llamadas a la API.
- `backend/app.py`: endpoints de la API.
- `backend/database.py`: base de datos SQLite.
- `backend/ai_tutor.py`: lógica adaptativa y llamadas a Azure AI.
- `data/init_db.sql`: preguntas iniciales de la base de datos.

### 3) ¿Cómo corre localmente?
```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

### 4) ¿Cómo funciona el flujo del examen?
1. El frontend envía el nombre a `POST /api/student/register`.
2. Inicia el examen con `POST /api/exam/start`.
3. Cada respuesta va a `POST /api/exam/answer`.
4. Al terminar, se envía todo a `POST /api/exam/finish` y se muestra la nota.

### 5) ¿Dónde cambiar preguntas?
Edita `data/init_db.sql`. Luego borra `data/tfm_learning.db` para recrearla.
Ahora las preguntas están separadas por época (antiguo, virreinal, republicano).

### 6) Variables de entorno (obligatorias)
- `AZURE_AI_ENDPOINT`
- `AZURE_AI_KEY`
- `AZURE_AI_DEPLOYMENT`
- `AZURE_AI_API_VERSION`

### 7) Problemas comunes
- **No carga el frontend:** asegúrate de abrir `http://localhost:5000`.
- **Error de Azure:** revisa `config/.env` y las variables.
- **No hay preguntas:** revisa `data/init_db.sql`.

---

## 📄 Licencia

Proyecto académico - Trabajo Final de Máster en Inteligencia Artificial.
