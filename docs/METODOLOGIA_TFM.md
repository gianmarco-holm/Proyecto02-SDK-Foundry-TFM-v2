# 📚 Documentación Metodológica del TFM

## Sistema de Aprendizaje Adaptativo con IA para Historia del Perú

---

## 1. INTRODUCCIÓN Y JUSTIFICACIÓN

### 1.1 Problema de Investigación

La evaluación tradicional en educación primaria presenta limitaciones significativas:
- **Retroalimentación genérica** que no considera las necesidades individuales del estudiante
- **Falta de adaptación** al ritmo y estilo de aprendizaje de cada alumno
- **Desmotivación** ante errores repetidos sin guía pedagógica
- **Exclusión** de estudiantes con necesidades educativas especiales

### 1.2 Pregunta de Investigación

> ¿Puede un sistema de evaluación basado en Inteligencia Artificial proporcionar retroalimentación pedagógica personalizada que mejore la experiencia de aprendizaje y los resultados académicos en comparación con evaluaciones tradicionales?

### 1.3 Hipótesis

**H1**: Los estudiantes que utilizan el modo adaptativo con feedback personalizado de IA mostrarán mayor engagement y mejores resultados que aquellos en modo tradicional.

**H2**: La personalización del feedback según el perfil del estudiante (avatar, estilo de aprendizaje, nivel) aumentará la motivación y comprensión.

### 1.4 Objetivos

#### Objetivo General
Diseñar, implementar y evaluar un sistema de aprendizaje adaptativo que utilice IA para proporcionar retroalimentación pedagógica personalizada según el perfil del estudiante.

#### Objetivos Específicos
1. Implementar un modelo de andamiaje pedagógico (scaffolding) con dos intentos antes de intervención de IA
2. Desarrollar un sistema de perfiles con avatares, estilos de aprendizaje y niveles
3. Diseñar prompts de IA que generen feedback obligatoriamente personalizado
4. Comparar métricas de desempeño entre modo tradicional y adaptativo
5. Recopilar datos cuantitativos y cualitativos para análisis

---

## 2. MARCO TEÓRICO

### 2.1 Aprendizaje Adaptativo

El aprendizaje adaptativo se basa en ajustar la experiencia educativa según las necesidades del estudiante. Según Brusilovsky & Peylo (2003), los sistemas adaptativos pueden:
- Modificar la dificultad del contenido
- Personalizar la retroalimentación
- Adaptar el ritmo de aprendizaje

### 2.2 Andamiaje Pedagógico (Scaffolding)

Basado en la Zona de Desarrollo Próximo de Vygotsky (1978), el andamiaje proporciona apoyo temporal que se retira gradualmente. En este sistema:

```
┌─────────────────────────────────────────────────────────┐
│           MODELO DE ANDAMIAJE IMPLEMENTADO              │
├─────────────────────────────────────────────────────────┤
│ INTENTO 1: Respuesta incorrecta                         │
│   → Mensaje de ánimo: "Intentémoslo otra vez"           │
│   → Opciones barajeadas (reduce adivinación)            │
│   → NO se revela la respuesta correcta                  │
├─────────────────────────────────────────────────────────┤
│ INTENTO 2: Respuesta incorrecta                         │
│   → Intervención de IA con explicación personalizada    │
│   → Revelación de respuesta correcta                    │
│   → Motivación para continuar                           │
└─────────────────────────────────────────────────────────┘
```

### 2.3 Gamificación Educativa

La gamificación incorpora elementos de juego en contextos educativos (Deterding et al., 2011). Este sistema implementa:

| Elemento | Implementación | Beneficio Pedagógico |
|----------|----------------|---------------------|
| Avatares | 6 compañeros de aprendizaje | Conexión emocional |
| Niveles | 3 niveles de progresión | Sensación de logro |
| Feedback | Personalizado por perfil | Motivación intrínseca |

### 2.4 Estilos de Aprendizaje

Basado en teorías de diferenciación instruccional (Tomlinson, 2001), el sistema ofrece tres estilos:

| Estilo | Fundamento | Aplicación en el Sistema |
|--------|------------|-------------------------|
| Detallado | Aprendices analíticos | Contexto histórico completo |
| Ejemplos | Aprendices concretos | Analogías del día a día |
| Breve | Aprendices directos | Información esencial |

### 2.5 IA Generativa en Educación

Los modelos de lenguaje grande (LLM) como GPT-4 pueden generar contenido educativo contextualizado (Kasneci et al., 2023). La clave está en el **prompt engineering** para garantizar respuestas pedagógicamente apropiadas.

---

## 3. METODOLOGÍA

### 3.1 Tipo de Investigación

**Investigación aplicada** con enfoque **mixto** (cuantitativo y cualitativo):
- **Cuantitativo**: Métricas de desempeño, tasas de acierto, uso de IA
- **Cualitativo**: Análisis de feedback generado, experiencia de usuario

### 3.2 Diseño Experimental

```
┌─────────────────────────────────────────────────────────┐
│              DISEÑO CUASI-EXPERIMENTAL                  │
├─────────────────────────────────────────────────────────┤
│                                                         │
│   GRUPO CONTROL          GRUPO EXPERIMENTAL             │
│   (Modo Tradicional)     (Modo Adaptativo)              │
│                                                         │
│   - 5 preguntas fijas    - 5 preguntas adaptativas     │
│   - Sin reintentos       - Modelo de andamiaje          │
│   - Feedback genérico    - Feedback IA personalizado    │
│   - Sin perfiles         - Avatar + Estilo + Nivel      │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 3.3 Población y Muestra

- **Población**: Estudiantes de primaria del Colegio Karol Wojtyla
- **Muestra**: Estudiantes de 4to a 6to grado
- **Asignación**: Cada estudiante puede usar ambos modos (diseño intra-sujeto)

### 3.4 Variables

#### Variables Independientes
| Variable | Tipo | Valores |
|----------|------|---------|
| Modo de examen | Categórica | Tradicional / Adaptativo |
| Avatar | Categórica | 6 opciones |
| Estilo de aprendizaje | Categórica | Detallado / Ejemplos / Breve |

#### Variables Dependientes
| Variable | Tipo | Medición |
|----------|------|----------|
| Puntuación | Continua | Porcentaje (0-100%) |
| Uso de IA | Binaria | Sí/No por pregunta |
| Intentos por pregunta | Discreta | 1 o 2 |
| Nivel alcanzado | Ordinal | 1, 2 o 3 |

### 3.5 Instrumentos de Recolección de Datos

#### 3.5.1 Base de Datos SQLite

```sql
-- Datos de exámenes
SELECT 
    exam_mode,
    AVG(score) as promedio,
    COUNT(*) as total_examenes
FROM exams
GROUP BY exam_mode;

-- Uso de IA
SELECT 
    COUNT(CASE WHEN ai_explanation_used = 1 THEN 1 END) as con_ia,
    COUNT(*) as total_respuestas
FROM answers
WHERE exam_id IN (SELECT id FROM exams WHERE exam_mode = 'adaptativo');

-- Efectividad del andamiaje
SELECT 
    attempt_number,
    AVG(CASE WHEN is_correct = 1 THEN 1.0 ELSE 0.0 END) as tasa_acierto
FROM answers
GROUP BY attempt_number;
```

#### 3.5.2 Logs de Prompts y Respuestas IA

La tabla `ai_feedback` almacena:
- Prompt enviado a Azure AI
- Respuesta generada
- Tokens utilizados
- Timestamp

#### 3.5.3 Feedback Final Personalizado

La tabla `final_ai_feedback` almacena:
- Mensaje de feedback final
- Resumen del desempeño
- Perfil del estudiante utilizado

### 3.6 Procedimiento

```
FASE 1: PREPARACIÓN (2 semanas)
├── Desarrollo del sistema
├── Configuración de Azure AI
├── Pruebas piloto
└── Ajustes de prompts

FASE 2: RECOLECCIÓN DE DATOS (4 semanas)
├── Sesión 1: Estudiantes usan modo tradicional
├── Sesión 2: Estudiantes usan modo adaptativo
├── Registro automático en base de datos
└── Observación de sesiones

FASE 3: ANÁLISIS (2 semanas)
├── Extracción de datos de SQLite
├── Análisis estadístico (t-test, ANOVA)
├── Análisis cualitativo de feedback IA
└── Elaboración de conclusiones
```

---

## 4. ANÁLISIS DE DATOS

### 4.1 Métricas Cuantitativas

#### 4.1.1 Comparación de Modos

```sql
-- Query para comparar modos
SELECT 
    exam_mode,
    COUNT(*) as n,
    AVG(score) as media,
    MIN(score) as min,
    MAX(score) as max
FROM exams
GROUP BY exam_mode;
```

**Análisis estadístico sugerido**:
- Test t de Student para comparar medias
- Tamaño del efecto (Cohen's d)

#### 4.1.2 Efectividad del Andamiaje

```sql
-- Tasa de corrección en segundo intento
SELECT 
    (SELECT COUNT(*) FROM answers WHERE attempt_number = 2 AND is_correct = 1) * 100.0 /
    (SELECT COUNT(*) FROM answers WHERE attempt_number = 2) as tasa_correccion_2do_intento;
```

#### 4.1.3 Uso de IA

```sql
-- Porcentaje de preguntas que requirieron IA
SELECT 
    exam_id,
    COUNT(CASE WHEN ai_explanation_used = 1 THEN 1 END) * 100.0 / COUNT(*) as pct_ia
FROM answers
GROUP BY exam_id;
```

### 4.2 Métricas por Perfil

#### 4.2.1 Por Avatar

```sql
SELECT 
    e.avatar,
    COUNT(*) as examenes,
    AVG(e.score) as promedio
FROM exams e
WHERE e.exam_mode = 'adaptativo'
GROUP BY e.avatar;
```

#### 4.2.2 Por Estilo de Aprendizaje

```sql
SELECT 
    e.learning_style,
    AVG(e.score) as promedio,
    AVG(a.attempt_number) as promedio_intentos
FROM exams e
JOIN answers a ON e.id = a.exam_id
GROUP BY e.learning_style;
```

### 4.3 Análisis Cualitativo

#### 4.3.1 Análisis de Feedback de IA

Categorizar las respuestas de IA según:
- **Personalización**: ¿Menciona el avatar? ¿Adapta al estilo?
- **Claridad**: ¿La explicación es comprensible?
- **Motivación**: ¿Incluye elementos motivacionales?

```sql
-- Extraer feedback para análisis
SELECT 
    e.avatar,
    e.learning_style,
    af.prompt_used,
    af.explanation_text
FROM ai_feedback af
JOIN answers a ON af.answer_id = a.id
JOIN exams e ON a.exam_id = e.id
LIMIT 50;  -- Muestra para análisis cualitativo
```

---

## 5. CONSIDERACIONES ÉTICAS

### 5.1 Consentimiento Informado
- Consentimiento de padres/tutores para menores
- Explicación clara del propósito educativo
- Derecho a retirarse en cualquier momento

### 5.2 Privacidad de Datos
- Solo se almacena nombre (primer nombre)
- No se recopilan datos personales sensibles
- Datos anonimizados para publicación

### 5.3 Uso de IA
- IA supervisada con prompts diseñados pedagógicamente
- Contenido apropiado para la edad
- Sin recopilación de datos por parte de Azure

---

## 6. RESULTADOS ESPERADOS

### 6.1 Cuantitativos

| Hipótesis | Métrica | Resultado Esperado |
|-----------|---------|-------------------|
| H1 | Puntuación promedio | Adaptativo > Tradicional |
| H1 | Tasa de finalización | Adaptativo ≥ Tradicional |
| H2 | Corrección 2do intento | > 50% después de andamiaje |
| H2 | Satisfacción | Alta correlación con personalización |

### 6.2 Cualitativos

- Feedback de IA efectivamente personalizado según perfil
- Estudiantes muestran preferencia por avatares específicos
- Estilos de aprendizaje influyen en comprensión

---

## 7. LIMITACIONES

1. **Muestra limitada**: Un solo colegio, contexto específico
2. **Efecto novedad**: El modo adaptativo puede beneficiarse de ser "nuevo"
3. **Generalización**: Resultados específicos para Historia del Perú
4. **Dependencia de IA**: Requiere conexión a Azure AI

---

## 8. CRONOGRAMA

| Fase | Actividad | Duración |
|------|-----------|----------|
| 1 | Desarrollo del sistema | 4 semanas |
| 2 | Pruebas piloto | 1 semana |
| 3 | Recolección de datos | 4 semanas |
| 4 | Análisis de datos | 2 semanas |
| 5 | Redacción del informe | 2 semanas |
| 6 | Revisión y defensa | 1 semana |

---

## 9. REFERENCIAS BIBLIOGRÁFICAS

- Brusilovsky, P., & Peylo, C. (2003). Adaptive and intelligent web-based educational systems. *International Journal of Artificial Intelligence in Education*, 13(2-4), 159-172.

- Deterding, S., Dixon, D., Khaled, R., & Nacke, L. (2011). From game design elements to gamefulness: defining "gamification". *Proceedings of the 15th International Academic MindTrek Conference*.

- Kasneci, E., et al. (2023). ChatGPT for good? On opportunities and challenges of large language models for education. *Learning and Individual Differences*, 103, 102274.

- Tomlinson, C. A. (2001). *How to differentiate instruction in mixed-ability classrooms*. ASCD.

- Vygotsky, L. S. (1978). *Mind in society: The development of higher psychological processes*. Harvard University Press.

---

## 10. ANEXOS

### Anexo A: Queries SQL para Extracción de Datos

```sql
-- A.1 Resumen general
SELECT 
    exam_mode,
    COUNT(DISTINCT student_id) as estudiantes,
    COUNT(*) as examenes,
    AVG(score) as promedio,
    STDDEV(score) as desviacion
FROM exams
GROUP BY exam_mode;

-- A.2 Detalle por pregunta
SELECT 
    a.question_number,
    a.question_text,
    AVG(CASE WHEN a.is_correct THEN 1.0 ELSE 0.0 END) as tasa_acierto,
    AVG(a.attempt_number) as promedio_intentos
FROM answers a
GROUP BY a.question_number, a.question_text
ORDER BY tasa_acierto ASC;

-- A.3 Análisis de perfiles
SELECT 
    e.avatar,
    e.learning_style,
    COUNT(*) as n,
    AVG(e.score) as promedio
FROM exams e
WHERE e.exam_mode = 'adaptativo'
GROUP BY e.avatar, e.learning_style;
```

### Anexo B: Prompt de IA Completo

Ver archivo `backend/ai_tutor.py`, función `generate_ai_explanation()`.

### Anexo C: Capturas de Pantalla del Sistema

[Incluir capturas de las pantallas principales]

---

*Documento generado como parte de la documentación metodológica del TFM.*
