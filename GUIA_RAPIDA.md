# 🚀 Guía Rápida de Uso

## ✅ Servidor API Status
```
🟢 CORRIENDO en http://localhost:5001
📦 5 preguntas + 2 recursos cargados
```

## 🌐 Abrir la Aplicación

1. **Abre el archivo**: `index.html` en tu navegador
   - Ya debería estar abierto
   - Si no, haz doble clic en `index.html`

## 🎮 Usar el Sistema

### Paso 1: Seleccionar Modo
- Click en **"Modo Adaptativo"** (azul) o **"Modo Estático"** (naranja)
- Verás un mensaje: "Iniciando sesión en Modo..."

### Paso 2: Responder Preguntas
- El sistema te hará una pregunta de Historia del Perú
- Escribe tu respuesta en el campo de texto
- Presiona Enter o click en "Enviar"

### Paso 3: Observar Adaptación (Modo Adaptativo)
- ✅ **Si aciertas**: Dificultad sube, nueva pregunta más difícil
- ❌ **Si fallas**: Dificultad baja, nueva pregunta más fácil
- 🎯 **Si fallas 2 veces**: Recibes refuerzo con imagen

## 🎨 Cambiar Tema

- Click en el botón **"Modo Oscuro"** (esquina superior derecha)
- El tema se guarda automáticamente

## 📊 Ver Estadísticas

Panel izquierdo muestra en tiempo real:
- **Preguntas**: Número de preguntas respondidas
- **Aciertos**: Respuestas correctas
- **Dificultad**: Nivel actual (1-10)
- **Errores**: Errores consecutivos

## 🐛 Si Algo No Funciona

### Abrir Consola del Navegador
1. Presiona **F12**
2. Ve a la pestaña **Console**
3. Busca mensajes de error

### Verificar Servidor
En la consola del navegador, ejecuta:
```javascript
fetch('http://localhost:5001/api/health').then(r => r.json()).then(console.log)
```

Deberías ver:
```json
{
  "status": "healthy",
  "assistant_initialized": true
}
```

## 📝 Ejemplo de Sesión

```
1. Click "Modo Adaptativo"
   → Sistema: "Iniciando sesión..."
   → Sistema: "¿Cuál era la capital del Imperio Inca?"

2. Usuario: "Cusco"
   → Sistema: "✓ Correcto! Dificultad sube a 6"
   → Sistema: "¿Cómo se llamaba la red de caminos...?"

3. Usuario: "No sé"
   → Sistema: "✗ Incorrecto. Dificultad baja a 5"
   → Sistema: "¿Qué cultivo era fundamental...?"

4. Usuario: "Papa"
   → Sistema: "✗ Incorrecto. 2 errores consecutivos"
   → Sistema: [REFUERZO] "Los incas cultivaban maíz..."
   → Sistema: [IMAGEN] imagen.jpg
```

## 🔄 Reiniciar Sesión

- Recarga la página (F5)
- Selecciona un modo nuevamente

---

**¡Listo para usar!** 🎓
