"""Test del Sistema TFM - Agente Tutor Inteligente"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from assistant_rag import AgenteTutorTFM

def test_modo_adaptativo():
    """Prueba del modo adaptativo"""
    print("=" * 60)
    print("🧪 TEST: MODO ADAPTATIVO")
    print("=" * 60)
    
    agente = AgenteTutorTFM()
    
    # Estado inicial del alumno
    user_state = {
        'tema_actual': 'Incas',
        'dificultad_actual': 5,
        'errores_consecutivos': 0,
        'modo': 'adaptativo',
        'pregunta_actual': None
    }
    
    # Primera interacción: obtener pregunta inicial
    print("\n1️⃣ Solicitar primera pregunta...")
    resultado = agente.procesar_respuesta(user_state, None)
    user_state = resultado['nuevo_estado']
    output = resultado['output_frontend']
    
    print(f"   Tipo: {output['tipo']}")
    print(f"   Pregunta: {output['texto']}")
    print(f"   Dificultad actual: {user_state['dificultad_actual']}")
    
    # Segunda interacción: respuesta INCORRECTA
    print("\n2️⃣ Responder INCORRECTAMENTE...")
    resultado = agente.procesar_respuesta(user_state, "respuesta incorrecta")
    user_state = resultado['nuevo_estado']
    output = resultado['output_frontend']
    
    print(f"   Tipo: {output['tipo']}")
    print(f"   Nueva dificultad: {user_state['dificultad_actual']}")
    print(f"   Errores consecutivos: {user_state['errores_consecutivos']}")
    if output['tipo'] == 'pregunta':
        print(f"   Nueva pregunta: {output['texto']}")
    
    # Tercera interacción: otra respuesta INCORRECTA (debería dar refuerzo)
    print("\n3️⃣ Responder INCORRECTAMENTE de nuevo...")
    resultado = agente.procesar_respuesta(user_state, "otra respuesta incorrecta")
    user_state = resultado['nuevo_estado']
    output = resultado['output_frontend']
    
    print(f"   Tipo: {output['tipo']}")
    if output['tipo'] == 'refuerzo':
        print(f"   ✅ REFUERZO ACTIVADO!")
        print(f"   Texto: {output['texto']}")
        print(f"   Imagen: {output['url_imagen']}")
        print(f"   Errores reseteados: {user_state['errores_consecutivos']}")

def test_modo_estatico():
    """Prueba del modo estático"""
    print("\n" + "=" * 60)
    print("🧪 TEST: MODO ESTÁTICO")
    print("=" * 60)
    
    agente = AgenteTutorTFM()
    
    # Estado inicial del alumno en modo estático
    user_state = {
        'tema_actual': 'Incas',
        'dificultad_actual': 5,
        'errores_consecutivos': 0,
        'modo': 'estatico',
        'pregunta_actual': None
    }
    
    # Primera pregunta
    print("\n1️⃣ Solicitar primera pregunta en modo estático...")
    resultado = agente.procesar_respuesta(user_state, None)
    user_state = resultado['nuevo_estado']
    output = resultado['output_frontend']
    
    print(f"   Tipo: {output['tipo']}")
    print(f"   Pregunta: {output['texto']}")
    
    # Responder (en modo estático solo avanza, no evalúa)
    print("\n2️⃣ Enviar respuesta en modo estático...")
    resultado = agente.procesar_respuesta(user_state, "cualquier respuesta")
    user_state = resultado['nuevo_estado']
    output = resultado['output_frontend']
    
    print(f"   Tipo: {output['tipo']}")
    print(f"   Siguiente pregunta: {output['texto']}")
    print(f"   Dificultad (no debería cambiar): {user_state['dificultad_actual']}")

def test_respuesta_correcta():
    """Prueba de respuesta correcta"""
    print("\n" + "=" * 60)
    print("🧪 TEST: RESPUESTA CORRECTA")
    print("=" * 60)
    
    agente = AgenteTutorTFM()
    
    user_state = {
        'tema_actual': 'Incas',
        'dificultad_actual': 3,
        'errores_consecutivos': 0,
        'modo': 'adaptativo',
        'pregunta_actual': None
    }
    
    # Obtener pregunta
    resultado = agente.procesar_respuesta(user_state, None)
    user_state = resultado['nuevo_estado']
    output = resultado['output_frontend']
    
    pregunta_texto = output['texto']
    respuesta_correcta = user_state['pregunta_actual']['respuesta_correcta']
    
    print(f"\n   Pregunta: {pregunta_texto}")
    print(f"   Respuesta correcta: {respuesta_correcta}")
    print(f"   Dificultad antes: {user_state['dificultad_actual']}")
    
    # Responder correctamente
    print("\n   ✅ Respondiendo correctamente...")
    resultado = agente.procesar_respuesta(user_state, respuesta_correcta)
    user_state = resultado['nuevo_estado']
    output = resultado['output_frontend']
    
    print(f"   Dificultad después: {user_state['dificultad_actual']} (debería subir)")
    print(f"   Errores consecutivos: {user_state['errores_consecutivos']} (debería ser 0)")

if __name__ == "__main__":
    print("\n🎓 SISTEMA DE APRENDIZAJE ADAPTATIVO - TFM")
    print("   Pruebas del Agente Tutor Inteligente\n")
    
    try:
        test_modo_adaptativo()
        test_modo_estatico()
        test_respuesta_correcta()
        
        print("\n" + "=" * 60)
        print("✅ TODAS LAS PRUEBAS COMPLETADAS")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ ERROR EN LAS PRUEBAS: {e}")
        import traceback
        traceback.print_exc()
