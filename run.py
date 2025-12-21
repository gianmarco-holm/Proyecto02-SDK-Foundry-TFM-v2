"""
Script de inicialización rápida del TFM
Verifica requisitos, inicializa BD y arranca servidor
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


def check_python_version():
    """Verifica que Python sea 3.9+"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print(
            f"❌ Python 3.9+ requerido. Tienes Python {version.major}.{version.minor}"
        )
        return False
    print(f"✓ Python {version.major}.{version.minor} OK")
    return True


def check_venv():
    """Verifica que esté activado el entorno virtual"""
    if sys.prefix == sys.base_prefix:
        print("❌ Entorno virtual no activado")
        print("Por favor ejecuta: .\.venv\Scripts\Activate.ps1")
        return False
    print("✓ Entorno virtual activado")
    return True


def check_requirements():
    """Verifica que las dependencias estén instaladas"""
    required = ["flask", "flask_cors", "dotenv", "azure.ai.inference", "azure.core"]
    missing = []

    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)

    if missing:
        print(f"❌ Faltan dependencias: {', '.join(missing)}")
        print("Ejecuta: pip install -r backend/requirements.txt")
        return False

    print("✓ Todas las dependencias instaladas")
    return True


def check_env_file():
    """Verifica que .env esté configurado"""
    env_path = Path("config/.env")
    if not env_path.exists():
        print("❌ Archivo config/.env no encontrado")
        return False

    with open(env_path) as f:
        content = f.read()
        if "AZURE_AI_ENDPOINT" not in content or "your-" in content:
            print("⚠️  config/.env no está completamente configurado")
            print("   Asegúrate de establecer AZURE_AI_ENDPOINT y AZURE_AI_KEY")

    print("✓ Archivo config/.env encontrado")
    return True


def initialize_database():
    """Inicializa la base de datos"""
    print("\n📊 Inicializando base de datos...")
    try:
        from backend.database import Database

        db = Database()
        stats = db.get_statistics()
        print(f"✓ Base de datos inicializada correctamente")
        print(f"  - Estudiantes: {stats['total_students']}")
        print(f"  - Exámenes: {stats['total_exams']}")
        return True
    except Exception as e:
        print(f"❌ Error inicializando BD: {e}")
        return False


def start_server():
    """Inicia el servidor Flask"""
    print("\n🚀 Iniciando servidor...")
    print("=" * 60)
    print("📌 SERVIDOR DISPONIBLE EN: http://localhost:5000")
    print("📌 FRONTEND EN: frontend/index.html")
    print("=" * 60)

    try:
        from backend.app import app

        app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
    except Exception as e:
        print(f"❌ Error iniciando servidor: {e}")
        return False

    return True


def main():
    """Ejecuta todas las verificaciones e inicia el sistema"""
    print("🎓 TFM - Sistema de Aprendizaje Adaptativo")
    print("Historia del Perú - Inclusión Educativa")
    print("=" * 60)
    print()

    checks = [
        ("Python 3.9+", check_python_version),
        ("Entorno Virtual", check_venv),
        ("Dependencias", check_requirements),
        ("Configuración Azure", check_env_file),
        ("Base de Datos", initialize_database),
    ]

    all_passed = True
    for name, check_func in checks:
        print(f"\n🔍 Verificando {name}...")
        if not check_func():
            all_passed = False

    if not all_passed:
        print("\n❌ Corrija los errores antes de continuar")
        sys.exit(1)

    print("\n✅ Todas las verificaciones completadas")

    # Iniciar servidor
    if start_server():
        print("✓ Servidor finalizado correctamente")
    else:
        print("❌ Error durante la ejecución")
        sys.exit(1)


if __name__ == "__main__":
    main()
