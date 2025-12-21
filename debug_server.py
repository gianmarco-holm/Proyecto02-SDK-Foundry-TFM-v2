#!/usr/bin/env python
"""
debug_server.py - Prueba directa del servidor con diagnóstico
"""

import sys
from pathlib import Path

# Agregar backend al path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

print("=" * 60)
print("DIAGNOSTICO DEL SERVIDOR")
print("=" * 60)

# Test 1: Importar Flask
print("\n1. Importando Flask...")
try:
    from flask import Flask
    print("   ✅ Flask importado exitosamente")
except Exception as e:
    print(f"   ❌ Error importando Flask: {e}")
    sys.exit(1)

# Test 2: Importar Database
print("2. Importando Database...")
try:
    from database import Database
    print("   ✅ Database importado exitosamente")
    db = Database()
    print("   ✅ Base de datos inicializada")
    
    # Probar que tenga preguntas
    questions = db.get_all_questions()
    print(f"   ✅ Base de datos contiene {len(questions)} preguntas")
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: Importar AI Tutor
print("3. Importando AI Tutor...")
try:
    from ai_tutor import AdaptiveAITutor, TraditionalExamGenerator
    print("   ✅ AI Tutor importado exitosamente")
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Importar app.py
print("4. Importando aplicación Flask...")
try:
    from app import app
    print("   ✅ Aplicación Flask importada exitosamente")
except Exception as e:
    print(f"   ❌ Error importando app: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Ejecutar servidor
print("\n5. Iniciando servidor...")
print("=" * 60)
print("\n🌐 SERVIDOR INICIADO EN http://localhost:5000")
print("   Abre el navegador y ve a http://localhost:5000")
print("   Presiona CTRL+C para detener el servidor\n")
print("=" * 60 + "\n")

try:
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=False,
        use_reloader=False,
        threaded=True
    )
except KeyboardInterrupt:
    print("\n\n✅ Servidor detenido correctamente")
except Exception as e:
    print(f"\n❌ Error en el servidor: {e}")
    import traceback
    traceback.print_exc()
