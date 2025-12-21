"""
__main__.py - Punto de entrada del servidor Flask
Permite ejecutar el backend como módulo: python -m backend
"""

if __name__ == "__main__":
    from .app import app
    
    print("🚀 Iniciando servidor TFM - Sistema de Aprendizaje Adaptativo")
    print("📝 Base de datos inicializada en: data/tfm_learning.db")
    print("🤖 Tutor IA conectado a Azure AI Foundry")
    print("\n⚠️  IMPORTANTE:")
    print("   - Asegúrate de tener configuradas las variables en config/.env")
    print("   - AZURE_AI_ENDPOINT debe apuntar al servidor de Azure")
    print("   - AZURE_AI_KEY debe contener tu clave de autenticación")
    print("\n🌐 Servidor disponible en: http://localhost:5000")
    print("   Frontend en: http://localhost:5000\n")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False
    )
