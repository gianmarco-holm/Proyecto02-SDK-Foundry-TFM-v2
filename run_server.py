#!/usr/bin/env python
"""
run_server.py - Ejecuta el servidor Flask de forma robusta
"""

import sys
import os
from pathlib import Path

# Configurar variables de entorno antes de importar
os.environ['FLASK_ENV'] = 'development'
os.environ['FLASK_DEBUG'] = '0'  # Desactivar debug mode

# Agregar el directorio backend al path
backend_dir = Path(__file__).parent / 'backend'
sys.path.insert(0, str(backend_dir))

try:
    from app import app
    
    print("✅ Aplicación Flask importada exitosamente")
    port = int(os.getenv("PORT", "5000"))

    print(f"🌐 Iniciando servidor en http://0.0.0.0:{port}")
    print(f"   Accesible en: http://localhost:{port}")
    print(f"   O en: http://127.0.0.1:{port}\n")
    
    # Ejecutar el servidor
    app.run(
        host="0.0.0.0",
        port=port,
        debug=False,  # Desactivar debug mode
        use_reloader=False,
        threaded=True,
    )
    
except Exception as e:
    print(f"❌ Error al iniciar el servidor: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
