# 🏗️ ARQUITECTURA - Sistema de Aprendizaje Adaptativo TFM

## Visión General

Sistema educativo basado en IA que compara evaluación tradicional vs. adaptativa, con énfasis en inclusión y pedagog ía fundamentada.

```sh
┌─────────────────────────────────────────────────────────┐
│                   NAVEGADOR WEB                         │
│  (HTML5 + CSS3 + Vanilla JS - Sin dependencias)         │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/REST
                     ↓
┌─────────────────────────────────────────────────────────┐
│           SERVIDOR FLASK (Python 3.9+)                  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │         app.py - Controlador REST                │   │
│  │  • Endpoints: /api/student/*, /api/exam/*        │   │
│  │  • Gestión de sesiones de estudiantes            │   │
│  │  • Orquestación de flujos                        │   │
│  └──────────────────────────────────────────────────┘   │
│                     ↓                                   │
│  ┌──────────────────────────────────────────────────┐   │
│  │    ai_tutor.py - Lógica Adaptativa               │   │
│  │  • AdaptiveAITutor (inteligente)                 │   │
│  │  • TraditionalExamGenerator (fijo)               │   │
│  │  • Ajuste dinámico de dificultad                 │   │
│  └──────────────────────────────────────────────────┘   │
│         ↓                          ↓                    │
│  ┌──────────────────┐      ┌──────────────────┐         │
│  │  prompts.py      │      │  database.py     │         │
│  │                  │      │                  │         │
│  │ • SYSTEM_PROMPT  │      │ • SQLite 3       │         │
│  │ • Questions      │      │ • ORM Lite       │         │
│  │ • Feedback tpl   │      │ • Query builder  │         │
│  │ • Encouragement  │      │ • Transacciones  │         │
│  └──────────────────┘      └──────────────────┘         │
│                                    ↓                    │
│                            ┌──────────────────┐         │
│                            │  tfm_learning.db │         │
│                            │                  │         │
│                            │ • students       │         │
│                            │ • exams          │         │
│                            │ • answers        │         │
│                            └──────────────────┘         │
│                                                         │
└─────────────────────────────────────────────────────────┘
                        ↓
              ┌──────────────────────┐
              │ AZURE AI FOUNDRY     │
              │                      │
              │ • Inference API      │
              │ • Model Selection    │
              │ • Token Management   │
              └──────────────────────┘
```

## Componentes Principales

### 1. Frontend (frontend/)

**Tecnología**: HTML5 + CSS3 + Vanilla JavaScript (ES6+)

**Características**:

- ✓ Sin dependencias externas (excepto navegador)
- ✓ CSS Grid + Flexbox responsive
- ✓ LocalStorage para persistencia de accesibilidad
- ✓ Web Speech API para text-to-speech
- ✓ Fetch API para comunicación con servidor

**Archivos**:

- `index.html`: Estructura con 6 pantallas (welcome, mode, exam, results, details, error)
- `styles.css`: 800+ líneas con:
  - Variables CSS para temas
  - Dark mode
  - High contrast mode
  - Animaciones suaves
  - Mobile responsive
- `app.js`: 500+ líneas con:
  - State management local
  - Event handlers
  - API communication
  - Accessibility features

**Pantallas**:

1. **Welcome**: Ingreso del nombre del estudiante
2. **Mode Selection**: Elegir tradicional vs adaptativo
3. **Exam**: Preguntas con retroalimentación inmediata
4. **Results**: Puntuación y evaluación cualitativa
5. **Details**: Desglose pregunta por pregunta
6. **Error**: Gestión de errores

### 2. Backend (backend/)

**Tecnología**: Flask 3.0.0 + Python 3.9+

**Módulos**:

#### app.py (500+ líneas)

```sh
Endpoints:
  POST   /api/student/register        → Crear estudiante
  POST   /api/exam/start              → Iniciar examen
  POST   /api/exam/answer             → Procesar respuesta
  POST   /api/exam/finish             → Finalizar examen
  GET    /api/student/<name>/results  → Obtener resultados
  GET    /api/statistics              → Estadísticas sistema
  GET    /api/students                → Listar estudiantes
```

**Características**:

- CORS habilitado para frontend
- Error handling robusto
- Validación de entrada
- Sesiones de tutor activas en memoria

#### ai_tutor.py (400+ líneas)

```python
class AdaptiveAITutor:
  __init__()              # Inicializar cliente Azure
  generate_question()     # Generar con IA
  evaluate_answer()       # Evaluar respuesta
  get_difficulty_for_next_question()  # Ajuste adaptativo
  reset_student_session()

class TraditionalExamGenerator:
  FIXED_QUESTIONS         # 10 preguntas predefinidas
  get_all_questions()
  get_question(n)
```

**Lógica Adaptativa**:

```sh
┌─────────────────────────────┐
│   Respuesta del Estudiante  │
└──────────────┬──────────────┘
               ↓
         ┌──────────┐
         │ Correcta │ → Difficulty += 1 (más difícil)
         └──────────┘

         ┌──────────────┐
         │ Primer Error │ → Difficulty -= 1 (más fácil)
         │              │ → Ofrecer reintentar
         └──────────────┘

         ┌──────────────┐
         │Segundo Error │ → Difficulty = 0 (muy fácil)
         │              │ → Explicación IA
         │              │ → Pregunta simple
         └──────────────┘
```

#### prompts.py (200+ líneas)

```python
SYSTEM_PROMPT           # Rol del tutor (profesor primaria)
QUESTION_GENERATION_PROMPT  # Template para generar preguntas
FEEDBACK_TEMPLATES      # Respuestas predefinidas
DIFFICULTY_LEVELS       # 5 niveles (0-4)
ENCOURAGEMENT_PHRASES   # 8 frases motivacionales
```

**Sistema de Prompts**:

- Modelo actúa como "profesor de primaria, experto en Historia del Perú"
- Lenguaje simple y motivador
- Explicaciones contextualizadas
- Adaptación de contenido por edad

#### database.py (350+ líneas)

```python
class Database:
  __init__(db_path)           # Conexión SQLite
  init_database()             # Crear tablas
  create_student(name)        # Registrar alumno
  create_exam(...)            # Registrar examen
  add_answer(...)             # Guardar respuesta
  get_student_results()       # Obtener historial
  get_statistics()            # Estadísticas globales
```

**Tablas**:

```sql
students (id, name, created_at)
exams (id, student_id, exam_mode, total_questions, correct_answers, score, exam_date, responses)
answers (id, exam_id, question_number, question_text, student_answer, correct_answer, is_correct, difficulty_level, feedback)
```

### 3. Data (data/)

**SQLite3 Database**: `tfm_learning.db`

**Características**:

- ✓ Archivo único, portable
- ✓ Índices para performance
- ✓ Integridad referencial con FK
- ✓ JSON en campo `responses` para flexibilidad
- ✓ Timestamps para auditoría

**Scripts**:

- `init_db.sql`: Creación de tablas e índices

### 4. Config (config/)

**Archivos**:

- `.env`: Variables de Azure AI Foundry

  ```sh
  AZURE_AI_ENDPOINT=https://...
  AZURE_AI_KEY=...
  ```

## Flujos de Negocio

### Flujo Tradicional

```sh
1. Registrar Estudiante
   │
2. Seleccionar Modo Tradicional
   │
3. GET Pregunta 1 (fija)
   ├─ Pregunta 1, 2, 3... 10
   │
4. Procesar Respuestas
   ├─ Almacenar en BD
   ├─ Contar correctas
   │
5. Mostrar Resultados
   ├─ Puntuación
   ├─ Evaluación cualitativa
   └─ Historial
```

### Flujo Adaptativo

```sh
1. Registrar Estudiante
   │
2. Seleccionar Modo Adaptativo
   │
3. Generar Pregunta (IA Azure)
   ├─ Nivel inicial: 2
   ├─ Contexto: temas anteriores
   │
4. Procesar Respuesta
   ├─ ¿Correcta?
   │  ├─ Sí → Dificultad ↑ (2→3)
   │  └─ No (1er error) → Dificultad ↓ (2→1)
   │
5. Si 2 errores consecutivos
   ├─ Explicación de IA
   ├─ Pregunta mucho más fácil
   ├─ Mostrar concepto clave
   │
6. Repetir de 3-5
   │
7. Mostrar Resultados
   ├─ Puntuación adaptativa
   ├─ Número de preguntas variables
   └─ Temas cubiertos
```

## Integración Azure AI Foundry

**Punto de Integración**: `ai_tutor.py` línea 35

```python
client = ChatCompletionsClient(
    endpoint=AZURE_AI_ENDPOINT,
    credential=AzureKeyCredential(AZURE_AI_KEY)
)

# Generación de preguntas
response = client.complete(
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]
)
```

**Características**:

- ✓ Modelo especializado en educación
- ✓ Context window suficiente para prompts largos
- ✓ Soporte para múltiples idiomas (español)
- ✓ Escalable a cientos de estudiantes
- ✓ Compatible con free tier Azure

## Accesibilidad (♿)

**Implementación Multi-capa**:

1. **Frontend**:
   - Web Speech API (text-to-speech)
   - CSS variables para temas
   - Contraste configurable
   - Font OpenDyslexic support

2. **Backend**:
   - Lenguaje simple en prompts
   - Sin imágenes (solo texto)
   - Explicaciones breves
   - Validación de entrada flexible

3. **UX**:
   - Botones grandes (44px mínimo)
   - Sin límites de tiempo
   - Colores WCAG AA compliant
   - Menu flotante (no necesita scroll)

**Opciones Disponibles**:

- 🔊 Text-to-Speech (Web Speech API)
- 🔠 Fuente Dislexia (OpenDyslexic)
- 🌙 Alto Contraste (WCAG AAA)
- ⏸️ Ritmo Pausado (sin temporizadores)
- 📝 Texto Ampliado (18px base)

## Patrones Implementados

### 1. MVC Ligero

```sh
Model:    database.py → SQLite
View:     frontend (HTML/CSS)
Control:  app.py → Endpoints
Logic:    ai_tutor.py → Algoritmos
```

### 2. Inyección de Dependencias

```python
# En app.py
db = Database()
tutor = AdaptiveAITutor()
```

### 3. State Management

```javascript
// En app.js
const appState = {
    studentName: '',
    examMode: '',
    currentQuestion: 1,
    responses: [],
    accessibility: {}
}
```

### 4. Error Handling

```python
try:
    # Lógica
except ValueError:
    # Error esperado
except Exception as e:
    # Error inesperado
finally:
    # Cleanup
```

## Performance

### Optimizaciones

1. **Frontend**:
   - Vanilla JS (sin bundles)
   - CSS crítico inline
   - LocalStorage para settings

2. **Backend**:
   - Índices SQLite en FK
   - Queries optimizadas
   - Connection pooling automático

3. **Azure AI**:
   - Prompts breves (<500 tokens)
   - Caché local de fallbacks
   - Timeout 30s por defecto

### Benchmarks Esperados

| Métrica | Target |
|---------|--------|
| Time to First Question | <2s |
| Response Processing | <500ms |
| AI Generation | <5s |
| Page Load | <1s |
| DB Query | <100ms |

## Seguridad

### Medidas Implementadas

1. **Input Validation**:
   - Nombre: 3+ caracteres
   - Answer: A/B/C/D solamente
   - Exam mode: 'tradicional' o 'adaptativo'

2. **Secrets Management**:
   - .env no versionado (en .gitignore)
   - Azure credentials nunca en frontend
   - API key en header solamente

3. **CORS**:
   - localhost:5000 permitido (desarrollo)
   - Producción: restringir a dominio

4. **Data Protection**:
   - Sin autenticación (no hay passwords)
   - Sin datos sensibles guardados
   - DB local (no en cloud)

## Testing

### Niveles de Test

1. **Unit**: Funciones individuales

   ```python
   test_database.py
   test_prompts.py
   ```

2. **Integration**: Flujos completos

   ```python
   test_exam_flow.py
   demo.py (manual)
   ```

3. **Acceptance**: Desde navegador
   - Registrar estudiante ✓
   - Completar examen ✓
   - Ver resultados ✓

## Deployement (Futuro)

### Opciones

1. **Heroku** (sin costo con limitaciones):

   ```sh
   git push heroku main
   ```

2. **Azure App Service** (integración):

   ```sh
   az webapp up
   ```

3. **Docker** (portabilidad):

   ```sh
   docker build -t tfm-ai .
   docker run -p 5000:5000 tfm-ai
   ```

## Extensiones Futuras

### Phase 2

- [ ] RAG Light (búsqueda en knowledge base)
- [ ] Dashboard docente
- [ ] Exportar resultados (PDF/Excel)
- [ ] Más temas (Geografía, Matemática)

### Phase 3

- [ ] Mobile app nativa
- [ ] Gamificación (badges, puntos)
- [ ] Video explicaciones
- [ ] Soporte multiidioma

### Phase 4

- [ ] Machine Learning (predicción desempeño)
- [ ] Análisis LLM (pattern detection)
- [ ] Integration con SIS escolar
- [ ] API pública

---

**Arquitectura diseñada para**:
✓ Escalabilidad (agregación de estudiantes)
✓ Mantenibilidad (código limpio, documentado)
✓ Investigación (datos para análisis)
✓ Inclusión (accesibilidad integral)
✓ Defensa (justificación académica sólida)
