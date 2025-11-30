
# green_dream_api.py - API REST para integrar con página web
from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys

# Agregar el directorio actual al path para importar nuestros módulos
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from assistant_rag import AgenteTutorTFM

# Crear aplicación Flask
app = Flask(__name__)
CORS(app)  # Permitir requests desde el frontend

# Inicializar el asistente RAG (una sola vez al inicio)
print("🚀 Inicializando Agente Tutor TFM...")
assistant_initialized = False
assistant_init_error = None
asistente = None
# Estado en memoria para usuarios (módulo del estudiante)
user_states = {}
try:
    asistente = AgenteTutorTFM()
    assistant_initialized = True
    print("✅ Agente Tutor listo para recibir consultas")
except Exception as e:
    assistant_init_error = str(e)
    assistant_initialized = False
    print(f"⚠️ Error inicializando asistente: {e}")

@app.route('/api/chat', methods=['POST'])
def chat():
    """Endpoint principal adaptado para el TFM.

    Espera JSON: {'user_id': str, 'respuesta_alumno': str or null, 'modo_inicio': 'adaptativo'|'estatico'}
    """
    try:
        data = request.get_json()
        if not data or 'user_id' not in data:
            return jsonify({"error": "Campo 'user_id' requerido"}), 400

        user_id = data['user_id']
        respuesta_alumno = data.get('respuesta_alumno')
        modo_inicio = data.get('modo_inicio')

        # Inicializar estado si es la primera vez
        if user_id not in user_states:
            user_states[user_id] = {
                'tema_actual': 'Incas',
                'dificultad_actual': 5,
                'errores_consecutivos': 0,
                'modo': modo_inicio or 'adaptativo',
                'pregunta_actual': None
            }

        current_state = user_states[user_id]

        # Procesar con el agente tutor
        resultado = asistente.procesar_respuesta(current_state, respuesta_alumno)

        # resultado debe contener 'nuevo_estado' y 'output_frontend'
        nuevo_estado = resultado.get('nuevo_estado', current_state)
        output_frontend = resultado.get('output_frontend', {'tipo': 'error', 'texto': 'Error interno', 'url_imagen': None})

        # Actualizar el estado en memoria
        user_states[user_id] = nuevo_estado

        return jsonify(output_frontend)

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    """Endpoint para verificar que la API está funcionando"""
    payload = {
        "status": "healthy",
        "service": "Green Dream Chat API",
        "version": "1.0.0",
        "assistant_initialized": assistant_initialized
    }
    if assistant_init_error:
        payload["assistant_error"] = assistant_init_error

    return jsonify(payload)


@app.route('/api/debug', methods=['GET'])
def debug_info():
    """Información de diagnóstico útil para desarrollo local."""
    return jsonify({
        "service": "Green Dream Chat API",
        "assistant_initialized": assistant_initialized,
        "assistant_error": assistant_init_error
    })

if __name__ == '__main__':
    # Ejecutar en modo desarrollo
    app.run(host='0.0.0.0', port=5001, debug=True)
