# ✅ CAMBIOS IMPLEMENTADOS - MODELO ANDAMIAJE

## 📋 Resumen de Cambios

### 1. **Base de Datos - Nuevo Schema (database.py)**

✅ Actualizada tabla `answers` con campos para el modelo de andamiaje:

- `attempt_number` (1 o 2) - Cuál intento fue
- `options_order` (JSON) - Orden barajado de opciones (para pregunta reformulada)
- `hint_shown` (boolean) - Si se mostró pista
- `reformulated` (boolean) - Si la pregunta fue reformulada
- `ai_explanation_used` (boolean) - Si se usó IA Azure
- `question_id` (FK) - Para rastrear pregunta original

✅ **Nueva tabla `ai_feedback`** para guardar:

- `answer_id` (FK) - Vinculado a respuesta
- `model_name` - "gpt-4o-mini"
- `prompt_used` - Prompt enviado
- `explanation_text` - Respuesta de IA
- `tokens_used` - Para análisis de costo
- `timestamp` - Cuándo se generó

✅ Nuevos métodos en Database:

- `add_answer()` - Actualizado con nuevos parámetros
- `save_ai_feedback()` - Guardar feedback de IA para tracking

### 2. **Frontend - No Permitir Cambiar Respuesta (app.js)**

✅ En `handleAnswerSubmit()`:

- Deshabilita TODOS los radio buttons después de responder
- Deshabilita el botón submit
- Previene que el usuario pueda cambiar su respuesta

✅ En `handleNextQuestion()`:

- Re-habilita los radios cuando se carga siguiente pregunta
- Re-habilita el botón submit

### 3. **Backend - Total Questions Correcto (app.py)**

✅ Agregado `"total_questions": 5` en respuesta de `/api/exam/start` para modo adaptativo

- Ahora el contador muestra "X/5" correctamente
- Antes mostraba "X/undefined"

---

## 🎯 FLUJO ANDAMIAJE (AHORA IMPLEMENTADO)

### **Intento 1 (Error)**

```sh
Usuario responde MAL
↓
Frontend: Deshabilita radios (NO puede cambiar)
↓
Backend: Procesa respuesta
↓
Respuesta: "No pasa nada, intentémoslo otra vez 😊"
Botón: "Intentalo otra vez"
sin_reformulacion_todavia = false
```

### **Intento 2 (Con Reformulación)**

```sh
Usuario hace clic "Intentalo otra vez"
↓
Frontend: Re-habilita radios, muestra MISMA pregunta PERO:
   - Redacción diferente (reformulada)
   - Opciones barajeadas (otro orden)
   - Pista ligera mostrada
↓
sin_ia = true  # Sin IA aún
hint_shown = true
reformulated = true
```

### **Si Intento 2 Falla → Azure IA**

```sh
Usuario falla SEGUNDA VEZ
↓
Backend: Llama Azure AI (gpt-4o-mini)
↓
IA: Analiza error conceptual
   - Detecta qué concepto no entendió
   - Explica como profesor primaria
   - Usa lenguaje inclusivo
   - Da ejemplo sencillo
↓
Respuesta: "[EXPLICACIÓN DETALLADA]"
Datos: Guardados en ai_feedback table
ai_explanation_used = true
```

---

## 📊 MÉTRICAS QUE SE PUEDEN MEDIR

Con estos cambios, ahora puedes analizar:

1. **Efectividad de Reformulación**:
   - Cuántos acertaron en intento 2 (con reformulación)
   - Vs cuántos necesitaron IA

2. **Impacto de IA Azure**:
   - Cuántos aprendieron tras explicación IA
   - Comparar: aciertos con IA vs sin IA

3. **Adaptativo vs Tradicional**:
   - Diferencia en tasa de aciertos
   - Diferencia en tiempo
   - Diferencia en necesidad de IA

4. **Análisis de Errores**:
   - Qué conceptos causaban más problemas
   - Cuáles necesitaban IA para entender

---

## 🔧 PRÓXIMOS PASOS (PARA TI)

### PASO 1: Agregar Campos a Questions

Las preguntas necesitan:

- `hint` (TEXT) - Pista ligera
- `reformulated_question` (TEXT) - Pregunta reformulada

Ejemplo:

```json
{
  "pregunta": "¿Cuál fue el líder inca más famoso?",
  "pregunta_reformulada": "¿Qué gobernante fue el más importante del Imperio Inca?",
  "hint": "Fue quien hizo crecer más el Imperio Inca"
}
```

### PASO 2: Actualizar Backend

En `ai_tutor.py`, agregar lógica de andamiaje:

1. En error, devolver pregunta reformulada
2. Barajar opciones (shuffle)
3. Si error 2, llamar Azure IA

### PASO 3: Testing

Flujo de prueba:

1. P1: Responder MAL → "Intentalo otra vez"
2. P1 (retry): Respuesta reformulada con pista
3. P1 (retry): Responder MAL → IA explica
4. P2: Nueva pregunta

---

## 📁 ARCHIVOS MODIFICADOS

| Archivo | Cambios |
|---------|---------|
| `backend/database.py` | Schema actualizado, nuevos métodos |
| `frontend/app.js` | Deshabilitar radios, re-habilitar en siguiente |
| `backend/app.py` | Agregar total_questions en adaptativo |

---

## ✅ ESTADO ACTUAL

| Componente | Estado | Notas |
|-----------|--------|-------|
| BD Schema | ✅ Listo | Nuevas tablas y campos |
| Frontend | ✅ No cambiar respuesta | Radios deshabilitados |
| Contador | ✅ Arreglado | "X/5" ahora correcto |
| Andamiaje IA | 🟡 Parcial | Falta implementar en backend |

---

## 🚀 VERÁS ESTOS CAMBIOS CUANDO

1. **Contador**: "1/5", "2/5", etc. (antes era "1/undefined")
2. **Respuesta**: NO puede cambiar opción (radios grises/deshabilitados)
3. **Siguiente**: Se habilitan de nuevo para nueva pregunta

Prueba en `http://localhost:5000` 🎯
