"""
app.py - Servidor Flask API para el Sistema de Aprendizaje Adaptativo
Proporciona endpoints RESTful para la gestión de estudiantes, exámenes y evaluaciones.
"""

# IMPORTANTE: Cargar .env PRIMERO, antes de cualquier otra importación
from pathlib import Path
from dotenv import load_dotenv

env_paths = [
    Path(__file__).resolve().parent.parent / "config" / ".env",  # ../config/.env
    Path("config/.env"),
    Path("../config/.env"),
]
_env_loaded = False
for env_path in env_paths:
    if env_path.exists():
        load_dotenv(env_path, override=True)
        _env_loaded = True
        print(f"🔧 .env cargado desde: {env_path}")
        break
if not _env_loaded:
    print("⚠️ NO se encontró .env en ninguna ubicación")

import os

# Verificar que las variables se cargaron
_test_endpoint = os.getenv("AZURE_AI_ENDPOINT")
print(
    f"🔧 AZURE_AI_ENDPOINT después de cargar .env: {_test_endpoint[:30] if _test_endpoint else 'NO DEFINIDO'}..."
)

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
import time
import uuid
from datetime import datetime
from typing import Dict, Tuple
import sys

# Intentar importaciones relativas, si no funcionan usar absolutas
try:
    from .database import Database
    from .ai_tutor import AdaptiveAITutor, TraditionalExamGenerator
    from .prompts import ENCOURAGEMENT_PHRASES
    from .exam_config import get_total_questions
except ImportError:
    # Cuando se ejecuta directamente como script
    from database import Database
    from ai_tutor import AdaptiveAITutor, TraditionalExamGenerator
    from prompts import ENCOURAGEMENT_PHRASES
    from exam_config import get_total_questions

import random

# Obtener rutas base - Robusto para diferentes formas de ejecución
current_dir = Path(__file__).resolve().parent  # backend/
BASE_DIR = current_dir.parent  # directorio raíz del proyecto
FRONTEND_DIR = BASE_DIR / "frontend"

# Modo log
LOGGING_ENABLED = os.getenv("LOG_TFM") == "1"
LOG_FILE_PATH = None
if LOGGING_ENABLED:
    logs_dir = BASE_DIR / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_stamp = datetime.now().strftime("%Y%m%d_%H%M")
    LOG_FILE_PATH = logs_dir / f"tfm_log_{log_stamp}.txt"

# Verificar que la carpeta frontend existe
if not FRONTEND_DIR.exists():
    print(f"⚠️  ADVERTENCIA: Carpeta frontend no encontrada en {FRONTEND_DIR}")
    print(f"   Buscando en alternativas...")
    # Intentar buscar frontend en la estructura actual
    alt_frontend = current_dir.parent / "frontend"
    if alt_frontend.exists():
        FRONTEND_DIR = alt_frontend
        print(f"   ✓ Encontrada en {FRONTEND_DIR}")
    else:
        print(f"   ✗ No se encontró carpeta frontend")

print(f"📁 Frontend servido desde: {FRONTEND_DIR}")

# Crear aplicación Flask
app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
CORS(app)

# Inicializar base de datos
db = Database()

# Tutores activos por sesión de estudiante
active_tutors = {}
active_exam_meta = {}

# Tutor global para feedback (usa las credenciales de Azure cargadas)
print("🤖 Inicializando tutor global para feedback...")
global_tutor = AdaptiveAITutor()


# ==================== UTILIDADES ====================


def get_or_create_tutor(student_name: str) -> AdaptiveAITutor:
    """Obtiene o crea un tutor adaptativo para el estudiante."""
    if student_name not in active_tutors:
        active_tutors[student_name] = AdaptiveAITutor()
    return active_tutors[student_name]


def calculate_score(correct_answers: int, total_questions: int) -> float:
    """Calcula la puntuación en porcentaje."""
    if total_questions == 0:
        return 0.0
    return round((correct_answers / total_questions) * 100, 2)


def _log_line(message: str) -> None:
    if not LOGGING_ENABLED or not LOG_FILE_PATH:
        return
    with open(LOG_FILE_PATH, "a", encoding="utf-8") as f:
        f.write(message + "\n")


def _init_exam_meta(student_name: str, exam_mode: str, epoca: str, db_exam_id=None) -> Dict:
    exam_id = db_exam_id or f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:6]}"
    meta = {
        "exam_id": exam_id,
        "mode": exam_mode,
        "epoca": epoca,
        "correct_first": 0,
        "correct_second": 0,
        "ai_calls": 0,
        "tokens_total": 0,
    }
    active_exam_meta[student_name] = meta
    return meta


def _log_question_event(
    meta: Dict,
    question_id: int,
    attempt: int,
    is_correct: bool,
    ai_used: bool,
    tokens_used: int,
    latency_ms: int,
) -> None:
    if not meta:
        return
    _log_line(
        "Q | "
        f"exam_id={meta.get('exam_id')} | "
        f"modo={meta.get('mode')} | "
        f"etapa={meta.get('epoca')} | "
        f"question_id={question_id} | "
        f"intento={attempt} | "
        f"correcta={int(is_correct)} | "
        f"ia={int(ai_used)} | "
        f"tokens_used={tokens_used} | "
        f"latencia_ms={latency_ms}"
    )


def _log_exam_summary(meta: Dict, score: float) -> None:
    if not meta:
        return
    _log_line(
        "RESUMEN | "
        f"exam_id={meta.get('exam_id')} | "
        f"score={score} | "
        f"correctas_intento1={meta.get('correct_first')} | "
        f"correctas_intento2={meta.get('correct_second')} | "
        f"llamadas_ia={meta.get('ai_calls')} | "
        f"tokens_totales={meta.get('tokens_total')}"
    )


# ==================== ENDPOINTS ====================


@app.route("/health", methods=["GET"])
def health_check():
    """Verifica que el servidor esté funcionando."""
    return (
        jsonify(
            {
                "status": "ok",
                "message": "Servidor TFM funcionando correctamente",
                "timestamp": datetime.now().isoformat(),
            }
        ),
        200,
    )


@app.route("/api/config", methods=["GET"])
def get_system_config():
    """Devuelve configuración pública del sistema."""
    return jsonify({"total_questions": get_total_questions()}), 200


# ==================== STATIC FILES / FRONTEND ====================


@app.route("/", methods=["GET"])
def index():
    """Sirve la página principal del frontend."""
    return send_from_directory(str(FRONTEND_DIR), "index.html")


@app.route("/frontend/index.html", methods=["GET"])
def frontend_index():
    """Sirve index.html desde /frontend/"""
    return send_from_directory(str(FRONTEND_DIR), "index.html")


@app.route("/test_chat.html", methods=["GET"])
def test_chat_page():
    """Sirve la página de prueba del chat."""
    return send_from_directory(str(FRONTEND_DIR), "test_chat.html")


# ==================== ENDPOINTS DE PRUEBA AZURE AI ====================


@app.route("/api/test/azure-connection", methods=["GET"])
def test_azure_connection():
    """Prueba la conexión con Azure OpenAI."""
    import time

    # Verificar que las credenciales estén configuradas
    endpoint = os.getenv("AZURE_AI_ENDPOINT")
    key = os.getenv("AZURE_AI_KEY")
    deployment = os.getenv("AZURE_AI_DEPLOYMENT", "tfm-v1-imp")
    api_version = os.getenv("AZURE_AI_API_VERSION", "2024-12-01-preview")

    if not endpoint or not key:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Credenciales no configuradas",
                    "details": {
                        "endpoint_set": bool(endpoint),
                        "key_set": bool(key),
                        "env_file": str(CONFIG_DIR / ".env"),
                    },
                }
            ),
            400,
        )

    # Intentar crear cliente y hacer una llamada simple
    try:
        from openai import AzureOpenAI

        client = AzureOpenAI(
            api_version=api_version, azure_endpoint=endpoint, api_key=key
        )

        start_time = time.time()
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": "Di solo 'OK' si funcionas."}],
            model=deployment,
            max_tokens=10,
        )
        elapsed = round(time.time() - start_time, 2)

        return jsonify(
            {
                "success": True,
                "message": "Conexión exitosa con Azure OpenAI",
                "endpoint": endpoint[:50] + "...",
                "deployment": deployment,
                "response": response.choices[0].message.content,
                "response_time": f"{elapsed}s",
            }
        )

    except Exception as e:
        return (
            jsonify(
                {
                    "success": False,
                    "error": str(e),
                    "endpoint": endpoint[:50] + "..." if endpoint else None,
                    "deployment": deployment,
                }
            ),
            500,
        )


@app.route("/api/test/chat", methods=["POST"])
def test_chat():
    """Endpoint de chat de prueba para verificar Azure OpenAI."""
    import time

    data = request.json
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"success": False, "error": "Mensaje vacío"}), 400

    endpoint = os.getenv("AZURE_AI_ENDPOINT")
    key = os.getenv("AZURE_AI_KEY")
    deployment = os.getenv("AZURE_AI_DEPLOYMENT", "tfm-v1-imp")
    api_version = os.getenv("AZURE_AI_API_VERSION", "2024-12-01-preview")

    if not endpoint or not key:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Azure AI no configurado. Verifica config/.env",
                }
            ),
            400,
        )

    try:
        from openai import AzureOpenAI

        client = AzureOpenAI(
            api_version=api_version, azure_endpoint=endpoint, api_key=key
        )

        start_time = time.time()
        response = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "Eres un asistente amable y conciso. Responde en español.",
                },
                {"role": "user", "content": message},
            ],
            model=deployment,
            max_tokens=500,
        )
        elapsed = round(time.time() - start_time, 2)

        tokens_used = response.usage.total_tokens if response.usage else 0

        return jsonify(
            {
                "success": True,
                "response": response.choices[0].message.content,
                "tokens_used": tokens_used,
                "response_time": f"{elapsed}s",
            }
        )

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/test/pedagogical", methods=["POST"])
def test_pedagogical():
    """Prueba la generación de explicación pedagógica (simula segundo error)."""
    import time

    data = request.json
    question = data.get("question", "")
    student_answer = data.get("student_answer", "")
    student_answer_text = data.get("student_answer_text", "")
    correct_answer = data.get("correct_answer", "")
    correct_answer_text = data.get("correct_answer_text", "")
    topic = data.get("topic", "Historia del Perú")

    endpoint = os.getenv("AZURE_AI_ENDPOINT")
    key = os.getenv("AZURE_AI_KEY")
    deployment = os.getenv("AZURE_AI_DEPLOYMENT", "tfm-v1-imp")
    api_version = os.getenv("AZURE_AI_API_VERSION", "2024-12-01-preview")

    if not endpoint or not key:
        return jsonify({"success": False, "error": "Azure AI no configurado"}), 400

    # Crear el prompt pedagógico exactamente como lo hace ai_tutor.py
    prompt = f"""Eres un profesor de primaria del Perú, paciente, cariñoso e inclusivo.

Un estudiante acaba de fallar DOS VECES esta pregunta sobre {topic}:

PREGUNTA: {question}

RESPUESTA DEL ESTUDIANTE: {student_answer}) {student_answer_text}
RESPUESTA CORRECTA: {correct_answer}) {correct_answer_text}

Tu tarea:
1. Analiza por qué el estudiante pudo confundirse
2. Explica el concepto de forma SIMPLE y CLARA
3. Da UN ejemplo concreto que un niño de primaria pueda entender
4. Termina animándolo a seguir aprendiendo

REGLAS:
- Máximo 4 oraciones
- Lenguaje simple, sin palabras difíciles
- Sé cariñoso y motivador
- NO repitas la pregunta
- NO uses bullet points
- Escribe en español peruano
"""

    try:
        from openai import AzureOpenAI

        client = AzureOpenAI(
            api_version=api_version, azure_endpoint=endpoint, api_key=key
        )

        start_time = time.time()
        response = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "Eres un tutor educativo especializado en enseñar a niños de primaria en Perú.",
                },
                {"role": "user", "content": prompt},
            ],
            model=deployment,
            max_tokens=300,
        )
        elapsed = round(time.time() - start_time, 2)

        tokens_used = response.usage.total_tokens if response.usage else 0
        explanation = response.choices[0].message.content

        # Formato final como lo hace ai_tutor.py
        full_explanation = f"🎓 La respuesta correcta es: {correct_answer}) {correct_answer_text}\n\n💡 {explanation}\n\n¡Vamos con la siguiente pregunta! 💪"

        return jsonify(
            {
                "success": True,
                "explanation": full_explanation,
                "raw_explanation": explanation,
                "tokens_used": tokens_used,
                "response_time": f"{elapsed}s",
                "prompt_used": prompt[:200] + "...",
            }
        )

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/frontend/<path:filename>", methods=["GET"])
def frontend_static(filename):
    """Sirve archivos estáticos del frontend (CSS, JS, etc)."""
    return send_from_directory(str(FRONTEND_DIR), filename)


@app.route("/<path:filename>", methods=["GET"])
def serve_static(filename):
    """Sirve archivos estáticos desde raíz."""
    # NO capturar rutas de API
    if filename.startswith("api/"):
        return jsonify({"error": "Ruta API no encontrada"}), 404

    file_path = FRONTEND_DIR / filename
    if file_path.exists() and file_path.is_file():
        return send_from_directory(str(FRONTEND_DIR), filename)
    # Si no existe, devolver 404
    return jsonify({"error": "Ruta no encontrada"}), 404


@app.route("/api/student/register", methods=["POST"])
def register_student():
    """Registra un nuevo estudiante.

    Body:
        {
            "name": "Nombre del Estudiante",
            "group_id": "A|B (opcional)",
            "group_order": "tradicional->adaptativo (opcional)"
        }
    """
    try:
        data = request.json
        name = data.get("name", "").strip()
        group_id = data.get("group_id")
        group_order = data.get("group_order")

        if not name:
            return jsonify({"error": "El nombre del estudiante es requerido"}), 400

        if len(name) < 3:
            return jsonify({"error": "El nombre debe tener al menos 3 caracteres"}), 400

        # Intentar crear el estudiante
        student_id = db.create_student(name, group_id=group_id, group_order=group_order)

        # Inicializar tutor para este estudiante
        tutor = AdaptiveAITutor()
        active_tutors[name] = tutor

        return (
            jsonify(
                {
                    "status": "success",
                    "student_id": student_id,
                    "student_name": name,
                    "message": f"¡Hola {name}! Bienvenido al examen",
                }
            ),
            201,
        )

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Error al registrar estudiante: {str(e)}"}), 500


@app.route("/api/exam/start", methods=["POST"])
def start_exam():
    """Inicia un examen para un estudiante.

    RAG LIGHT - Modelo Híbrido para TFM:
    - Tradicional: Preguntas en orden fijo desde BD
    - Adaptativo: Preguntas con dificultad variable desde BD

    Body:
        {
            "student_name": "Nombre del Estudiante",
            "exam_mode": "adaptativo" o "tradicional"
        }
    """
    try:
        data = request.json
        student_name = data.get("student_name", "").strip()
        exam_mode = data.get("exam_mode", "").lower()
        epoca = data.get("epoca", "").strip().lower()

        if not student_name:
            return jsonify({"error": "Nombre del estudiante requerido"}), 400

        if exam_mode not in ["adaptativo", "tradicional"]:
            return jsonify({"error": 'Modo debe ser "adaptativo" o "tradicional"'}), 400

        valid_epocas = {"antiguo", "virreinal", "republicano"}
        if epoca not in valid_epocas:
            return jsonify(
                {"error": 'Epoca debe ser "antiguo", "virreinal" o "republicano"'}
            ), 400

        # Verificar que el estudiante existe
        student_id = db.get_student_id(student_name)
        if not student_id:
            return jsonify({"error": "Estudiante no registrado"}), 404

        exam_meta = None
        if LOGGING_ENABLED:
            exam_meta = _init_exam_meta(student_name, exam_mode, epoca)

        if exam_mode == "tradicional":
            # ==================== EXAMEN TRADICIONAL ====================
            # Preguntas en orden FIJO desde SQLite (NO adaptativo)
            traditional_gen = TraditionalExamGenerator(epoca=epoca)
            first_question = traditional_gen.get_next_question()

            if not first_question:
                return jsonify({"error": "No hay preguntas disponibles"}), 500

            # Crear examen en BD al iniciar
            db_exam_id = db.create_exam(
                student_id=student_id,
                exam_mode=exam_mode,
                total_questions=traditional_gen.get_total_questions(),
                correct_answers=0,
                score=0.0,
                responses=[],
            )
            if LOGGING_ENABLED and exam_meta:
                exam_meta["exam_id"] = db_exam_id

            # Guardar generador en memoria
            active_tutors[student_name] = traditional_gen

            return (
                jsonify(
                    {
                        "status": "success",
                        "exam_mode": "tradicional",
                        "student_name": student_name,
                        "epoca": epoca,
                        "exam_id": db_exam_id,
                        "total_questions": traditional_gen.get_total_questions(),
                        "question_number": 1,
                        "question_id": first_question.get("id"),
                        "question": first_question["question"],
                        "options": first_question["options"],
                        "correct_answer": first_question["correct_answer"],
                        "message": f"¡Hola {student_name}! Iniciando examen tradicional. Responde todas las preguntas.",
                    }
                ),
                200,
            )

        else:
            # ==================== EXAMEN ADAPTATIVO ====================
            # Preguntas con dificultad variable desde SQLite (RAG LIGHT)
            tutor = AdaptiveAITutor(epoca=epoca)
            tutor.reset_student_session()

            question = tutor.get_next_question()
            if not question:
                return jsonify({"error": "No hay preguntas disponibles"}), 500

            # Crear examen en BD al iniciar
            db_exam_id = db.create_exam(
                student_id=student_id,
                exam_mode=exam_mode,
                total_questions=get_total_questions(),
                correct_answers=0,
                score=0.0,
                responses=[],
            )
            if LOGGING_ENABLED and exam_meta:
                exam_meta["exam_id"] = db_exam_id

            # Guardar tutor en memoria
            active_tutors[student_name] = tutor

            return (
                jsonify(
                    {
                        "status": "success",
                        "exam_mode": "adaptativo",
                        "student_name": student_name,
                        "epoca": epoca,
                        "exam_id": db_exam_id,
                        "total_questions": get_total_questions(),
                        "question_number": 1,
                        "question_id": question.get("id"),
                        "question": question["question"],
                        "options": question["options"],
                        "difficulty": question["difficulty"],
                        "correct_answer": question["correct_answer"],
                        "message": f"¡Hola {student_name}! Iniciando examen adaptativo. Las preguntas se ajustarán según tus respuestas.",
                    }
                ),
                200,
            )

    except Exception as e:
        import traceback

        print(f"❌ Error en /api/exam/start: {traceback.format_exc()}")
        return jsonify({"error": f"Error al iniciar examen: {str(e)}"}), 500


@app.route("/api/exam/answer", methods=["POST"])
def submit_answer():
    """Procesa la respuesta del estudiante.

    RAG LIGHT - Comportamiento diferente según modo:

    TRADICIONAL:
    - Sin reintentos (responde y avanza)
    - Todas preguntas en orden fijo
    - Evalúa corrección

    ADAPTATIVO:
    - Evalúa respuesta
    - Ajusta dificultad
    - Si 2 errores: IA explica
    - Siguiente pregunta adaptada

    Body:
        {
            "student_name": "Nombre del Estudiante",
            "exam_mode": "adaptativo" o "tradicional",
            "question_id": 1,
            "answer": "A",
            "correct_answer": "C"
        }
    """
    try:
        data = request.json
        student_name = data.get("student_name", "").strip()
        exam_mode = data.get("exam_mode", "").lower()
        question_id = data.get("question_id")
        attempt_number = data.get("attempt_number", 1)
        # Asegurar que question_id es int
        if question_id:
            question_id = int(question_id)
        answer = data.get("answer", "").strip().upper()
        correct_answer = data.get("correct_answer", "").strip().upper()

        if not student_name or not exam_mode or not question_id:
            return jsonify({"error": "Datos incompletos"}), 400

        student_id = db.get_student_id(student_name)
        if not student_id:
            return jsonify({"error": "Estudiante no encontrado"}), 404

        # Obtener generador/tutor activo
        active = active_tutors.get(student_name)
        if not active:
            return jsonify({"error": "Sesión de examen no encontrada"}), 404

        if exam_mode == "tradicional":
            # ==================== EXAMEN TRADICIONAL ====================
            # SIN opción de reintentar
            # Procesar respuesta y pasar a la siguiente

            gen = active  # Es TraditionalExamGenerator

            # Evaluar respuesta
            is_correct = answer == correct_answer
            ai_explanation_used = False
            ai_tokens_used = 0
            ai_latency_ms = 0

            # Guardar respuesta en BD
            current_exam_id = data.get("exam_id")
            question_id = data.get("question_id", 0)
            if current_exam_id:
                db.add_answer(
                    exam_id=current_exam_id,
                    question_id=question_id,
                    question_number=data.get("question_number", 0),
                    question_text=data.get("question", ""),
                    student_answer=answer,
                    correct_answer=correct_answer,
                    is_correct=is_correct,
                    feedback="Tradicional - Sin reintentos",
                )

            # Obtener siguiente pregunta
            next_question = gen.get_next_question()

            response = {
                "status": "success",
                "is_correct": is_correct,
                "correct_answer": correct_answer,
                "feedback": f"¡{'Correcto' if is_correct else 'Incorrecto'}! ",
            }

            if next_question:
                response["has_next"] = True
                response["next_question_id"] = (
                    next_question["id"] if "id" in next_question else None
                )
                response["next_question_number"] = next_question["question_number"]
                response["next_question"] = next_question["question"]
                response["next_options"] = next_question["options"]
                response["next_correct_answer"] = next_question["correct_answer"]
            else:
                response["has_next"] = False
                response["message"] = "Examen completado"

            if LOGGING_ENABLED:
                meta = active_exam_meta.get(student_name)
                if meta and is_correct:
                    if attempt_number == 1:
                        meta["correct_first"] += 1
                    elif attempt_number == 2:
                        meta["correct_second"] += 1
                _log_question_event(
                    meta,
                    question_id,
                    attempt_number,
                    is_correct,
                    ai_explanation_used,
                    ai_tokens_used,
                    ai_latency_ms,
                )

            return jsonify(response), 200

        else:
            # ==================== EXAMEN ADAPTATIVO ====================
            # MODELO ANDAMIAJE: 1er error = reintento, 2do error = IA explica

            tutor = active  # Es AdaptiveAITutor

            # Obtener perfil del estudiante
            student_profile = data.get("student_profile", {})

            print(f"🔍 DEBUG ADAPTATIVO:")
            print(f"   - Intento: {attempt_number}")
            print(f"   - Respuesta estudiante: {answer}")
            print(f"   - Respuesta correcta: {correct_answer}")
            print(f"   - Perfil: {student_profile}")

            # Verificar si la respuesta es correcta
            is_correct = answer == correct_answer

            print(f"   - ¿Es correcta?: {is_correct}")

            # Variables para tracking
            ai_explanation_used = False
            ai_explanation_text = None
            ai_prompt_used = None
            ai_tokens_used = 0
            ai_latency_ms = 0
            hint_shown = False
            reformulated = False

            # Determinar feedback según intento y corrección
            if is_correct:
                # RESPUESTA CORRECTA: Pasar a siguiente
                feedback = f"¡Excelente! Tu respuesta es correcta. 🎉"
                next_difficulty = tutor.get_difficulty_for_next_question(True)

            elif attempt_number == 1:
                # PRIMER ERROR: Ofrecer reintento SIN mostrar respuesta
                feedback = "No pasa nada, intentémoslo otra vez 😊"
                next_difficulty = None  # No cambiar dificultad aún
                hint_shown = True  # El emoji es una pista de ánimo
                reformulated = True  # Las opciones serán barajeadas

            else:  # attempt_number == 2 y no es correcto
                # SEGUNDO ERROR: ¡LLAMAR A LA IA PARA EXPLICAR!
                print(f"   🤖 Llamando a Azure AI para explicación...")
                print(f"   📌 question_id={question_id}, tipo={type(question_id)}")

                # Obtener pregunta de la BD (más confiable que last_question del tutor)
                current_q = db.get_question_by_id(question_id)
                print(f"   📌 Resultado BD: {current_q}")
                current_q = db.get_question_by_id(question_id)

                # También intentar desde tutor si BD falla
                if not current_q:
                    current_q = tutor.last_question

                print(
                    f"   📋 Pregunta obtenida: {current_q.get('question', 'N/A')[:50] if current_q else 'None'}..."
                )

                if current_q:
                    # Llamar a la IA para generar explicación pedagógica PERSONALIZADA
                    ai_result = tutor.generate_ai_explanation(
                        question=current_q,
                        student_answer=answer,
                        correct_answer=correct_answer,
                        student_profile=student_profile,  # NUEVO: Pasar perfil para personalizar
                    )

                    feedback = ai_result.get(
                        "explanation", f"La respuesta correcta es: {correct_answer}"
                    )
                    ai_explanation_used = ai_result.get("ai_used", False)
                    ai_explanation_text = ai_result.get("explanation", "")
                    ai_prompt_used = ai_result.get("prompt", "")
                    ai_tokens_used = ai_result.get("tokens", 0)
                    ai_latency_ms = ai_result.get("latency_ms", 0)

                    print(f"   ✅ IA usada: {ai_explanation_used}")
                    print(f"   📝 Explicación: {feedback[:100]}...")
                else:
                    print(f"   ⚠️ No se pudo obtener pregunta ID={question_id}")
                    feedback = f"La respuesta correcta es: {correct_answer}"

                next_difficulty = tutor.get_difficulty_for_next_question(False)

            print(f"   - Feedback generado: {feedback[:100]}...")

            # Guardar respuesta en BD con tracking completo
            current_exam_id = data.get("exam_id")
            question_id = data.get("question_id", 0)
            options_order = json.dumps(
                data.get("question_options", {})
            )  # Orden de opciones

            answer_id = None
            if current_exam_id:
                answer_id = db.add_answer(
                    exam_id=current_exam_id,
                    question_id=question_id,
                    question_number=data.get("question_number", 0),
                    question_text=data.get("question", ""),
                    student_answer=answer,
                    correct_answer=correct_answer,
                    is_correct=is_correct,
                    feedback=feedback,
                    attempt_number=attempt_number,
                    options_order=options_order,
                    hint_shown=hint_shown,
                    reformulated=reformulated,
                    ai_explanation_used=ai_explanation_used,
                    difficulty_level=tutor.current_difficulty,
                )

                # Si se usó IA, guardar el feedback detallado
                if ai_explanation_used and answer_id:
                    db.save_ai_feedback(
                        answer_id=answer_id,
                        model_name="gpt-4o-mini",
                        prompt_used=ai_prompt_used or "",
                        explanation_text=ai_explanation_text or "",
                        tokens_used=ai_tokens_used,
                    )
                    print(f"   💾 AI feedback guardado en BD")

            # Preparar respuesta
            response_data = {
                "status": "success",
                "is_correct": is_correct,
                "feedback": feedback,
                "attempt_number": attempt_number,
            }

            # Si es correcto o es 2do intento fallido: siguiente pregunta
            if is_correct or attempt_number == 2:
                next_question = tutor.get_next_question()
                if next_question:
                    response_data["next_question_id"] = next_question.get("id")
                    response_data["next_question"] = next_question["question"]
                    response_data["next_options"] = next_question["options"]
                    response_data["next_correct_answer"] = next_question[
                        "correct_answer"
                    ]
                    response_data["next_difficulty"] = next_difficulty
                else:
                    response_data["has_next"] = False
            else:
                # Si es 1er intento fallido: misma pregunta con opciones barajeadas
                import random

                response_data["allow_retry"] = True
                response_data["next_attempt"] = 2

                # Obtener la pregunta actual del tutor
                current_question = tutor.last_question
                if current_question:
                    # Barajear opciones de la pregunta actual
                    options_copy = dict(current_question.get("options", {}))
                    options_keys = list(options_copy.keys())
                    random.shuffle(options_keys)
                    shuffled_options = {key: options_copy[key] for key in options_keys}

                    response_data["retry_question"] = current_question.get("question")
                    response_data["retry_options"] = shuffled_options
                    response_data["retry_correct_answer"] = correct_answer
                else:
                    # Fallback: usar datos del request
                    response_data["retry_question"] = data.get("question", "")
                    response_data["retry_options"] = data.get("options", {})
                    response_data["retry_correct_answer"] = correct_answer

            if LOGGING_ENABLED:
                meta = active_exam_meta.get(student_name)
                if meta and is_correct:
                    if attempt_number == 1:
                        meta["correct_first"] += 1
                    elif attempt_number == 2:
                        meta["correct_second"] += 1
                if meta and ai_explanation_used:
                    meta["ai_calls"] += 1
                    meta["tokens_total"] += ai_tokens_used
                _log_question_event(
                    meta,
                    question_id,
                    attempt_number,
                    is_correct,
                    ai_explanation_used,
                    ai_tokens_used,
                    ai_latency_ms,
                )
            
            return jsonify(response_data), 200

    except Exception as e:
        import traceback

        error_trace = traceback.format_exc()
        print(f"❌ ERROR en /api/exam/answer:")
        print(error_trace)
        return (
            jsonify(
                {
                    "error": f"Error al procesar respuesta: {str(e)}",
                    "detail": error_trace,
                }
            ),
            500,
        )


@app.route("/api/exam/finish", methods=["POST"])
def finish_exam():
    """Finaliza el examen y guarda resultados con feedback de IA.

    Body:
        {
            "student_name": "Nombre del Estudiante",
            "exam_mode": "adaptativo" o "tradicional",
            "total_questions": 10,
            "correct_answers": 8,
            "responses": [...]
        }
    """
    try:
        data = request.json
        student_name = data.get("student_name", "").strip()
        exam_mode = data.get("exam_mode", "").lower()
        total_questions = data.get("total_questions", 0)
        correct_answers = data.get("correct_answers", 0)
        responses = data.get("responses", [])
        existing_exam_id = data.get("exam_id")

        if not student_name:
            return jsonify({"error": "Nombre del estudiante requerido"}), 400

        student_id = db.get_student_id(student_name)
        if not student_id:
            return jsonify({"error": "Estudiante no encontrado"}), 404

        # Resolver modo real desde el tutor activo si existe (evita inconsistencias del cliente)
        active = active_tutors.get(student_name)
        if isinstance(active, TraditionalExamGenerator):
            if exam_mode != "tradicional":
                print(
                    f"⚠️  Modo inconsistente en /api/exam/finish para {student_name}: "
                    f"cliente={exam_mode} -> servidor=tradicional"
                )
            exam_mode = "tradicional"
        elif isinstance(active, AdaptiveAITutor):
            if exam_mode != "adaptativo":
                print(
                    f"⚠️  Modo inconsistente en /api/exam/finish para {student_name}: "
                    f"cliente={exam_mode} -> servidor=adaptativo"
                )
            exam_mode = "adaptativo"

        # Si el cliente no envía total_questions, inferirlo
        if not total_questions:
            total_questions = len(responses) or get_total_questions()

        # Calcular puntuación
        score = calculate_score(correct_answers, total_questions)

        # Guardar o actualizar examen en BD
        if existing_exam_id:
            exam_id = int(existing_exam_id)
            db.update_exam(
                exam_id=exam_id,
                total_questions=total_questions,
                correct_answers=correct_answers,
                score=score,
                responses=responses,
                exam_mode=exam_mode,
            )
        else:
            exam_id = db.create_exam(
                student_id=student_id,
                exam_mode=exam_mode,
                total_questions=total_questions,
                correct_answers=correct_answers,
                score=score,
                responses=responses,
            )

        # Guardar respuestas detalladas (solo si no se guardaron durante el examen)
        if not existing_exam_id:
            for idx, response in enumerate(responses, 1):
                db.add_answer(
                    exam_id=exam_id,
                    question_id=response.get("question_id", 0),
                    question_number=idx,
                    question_text=response.get("question", "") or f"Pregunta {idx}",
                    student_answer=response.get("answer", "") or "Sin respuesta",
                    correct_answer=response.get("correct_answer", "") or "N/A",
                    is_correct=response.get("is_correct", False),
                    feedback=response.get("feedback", ""),
                )

        # Generar feedback final con IA solo en modo adaptativo
        ai_feedback = None
        if exam_mode == "adaptativo":
            print(f"🤖 Generando feedback final para {student_name}...")
            try:
                # Usar tutor global que ya tiene las credenciales de Azure
                ai_feedback = global_tutor.generate_final_feedback(
                    student_name=student_name,
                    score=score,
                    correct_answers=correct_answers,
                    total_questions=total_questions,
                    responses=responses,
                    exam_mode=exam_mode,
                )
                print(
                    f"   ✅ Feedback generado: {ai_feedback.get('ai_message', '')[:100]}..."
                )

                # Guardar feedback en BD
                db.save_final_ai_feedback(
                    exam_id=exam_id,
                    prompt_used=ai_feedback.get("prompt_used", ""),
                    ai_message=ai_feedback.get("ai_message", ""),
                    performance_summary=ai_feedback.get("performance_summary", ""),
                )
                print("   ✅ Feedback guardado en BD")

            except Exception as e:
                print(f"⚠️ Error generando feedback IA: {e}")
                import traceback

                traceback.print_exc()
                ai_feedback = {
                    "ai_message": "¡Buen trabajo! Sigue practicando para mejorar cada día.",
                    "ai_used": False,
                }

        # Limpiar tutor activo
        if student_name in active_tutors:
            del active_tutors[student_name]

        if LOGGING_ENABLED:
            meta = active_exam_meta.get(student_name)
            if meta and ai_feedback:
                if ai_feedback.get("ai_used"):
                    meta["ai_calls"] += 1
                meta["tokens_total"] += ai_feedback.get("tokens_used", 0) or 0
            _log_exam_summary(meta, score)
            if student_name in active_exam_meta:
                del active_exam_meta[student_name]

        # Calificación cualitativa (fallback)
        if score >= 90:
            assessment = "¡Excelente! Has demostrado un dominio excepcional."
        elif score >= 75:
            assessment = "¡Muy bien! Tienes un buen conocimiento del tema."
        elif score >= 60:
            assessment = "Bien. Debes practicar más para mejorar."
        else:
            assessment = "Necesitas estudiar más. No te desanimes, ¡puedes lograrlo!"

        return (
            jsonify(
                {
                    "status": "success",
                    "exam_id": exam_id,
                    "student_name": student_name,
                    "exam_mode": exam_mode,
                    "total_questions": total_questions,
                    "correct_answers": correct_answers,
                    "score": score,
                    "assessment": assessment,
                    "ai_feedback": (
                        ai_feedback.get("ai_message", "") if ai_feedback else ""
                    ),
                    "ai_used": (
                        ai_feedback.get("ai_used", False) if ai_feedback else False
                    ),
                    "message": "Examen completado y guardado correctamente",
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"error": f"Error al finalizar examen: {str(e)}"}), 500


@app.route("/api/student/<name>/results", methods=["GET"])
def get_student_results(name: str):
    """Obtiene los resultados de un estudiante.

    Args:
        name: Nombre del estudiante (URL parameter)
    """
    try:
        results = db.get_student_results(name)

        if not results:
            return jsonify({"error": "Estudiante no encontrado"}), 404

        return jsonify({"status": "success", "student": results}), 200

    except Exception as e:
        return jsonify({"error": f"Error al obtener resultados: {str(e)}"}), 500


@app.route("/api/statistics", methods=["GET"])
def get_statistics():
    """Obtiene estadísticas del sistema."""
    try:
        stats = db.get_statistics()
        return jsonify({"status": "success", "statistics": stats}), 200
    except Exception as e:
        return jsonify({"error": f"Error al obtener estadísticas: {str(e)}"}), 500


@app.route("/api/students", methods=["GET"])
def get_all_students():
    """Obtiene lista de todos los estudiantes."""
    try:
        students = db.get_all_students()
        return (
            jsonify(
                {"status": "success", "students": students, "count": len(students)}
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": f"Error al obtener estudiantes: {str(e)}"}), 500


# ==================== MANEJO DE ERRORES ====================


@app.errorhandler(404)
def not_found(error):
    """Maneja rutas no encontradas."""
    return jsonify({"error": "Ruta no encontrada"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Maneja errores internos."""
    return jsonify({"error": "Error interno del servidor"}), 500


# ==================== MAIN ====================

if __name__ == "__main__":
    print("🚀 Iniciando servidor TFM - Sistema de Aprendizaje Adaptativo")
    print("📝 Base de datos inicializada en: data/tfm_learning.db")
    print("🤖 Tutor IA conectado a Azure AI Foundry")
    print("\n⚠️  IMPORTANTE:")
    print("   - Asegúrate de tener configuradas las variables en config/.env")
    print("   - AZURE_AI_ENDPOINT debe apuntar al servidor de Azure")
    print("   - AZURE_AI_KEY debe contener tu clave de autenticación")
    port = int(os.getenv("PORT", "5000"))

    print(f"\n🌐 Servidor disponible en: http://localhost:{port}")
    print(f"   Frontend en: http://localhost:{port} (cuando se sirva)\n")

    # Ejecutar servidor
    app.run(
        host="0.0.0.0",
        port=port,
        debug=False,  # Desactivado para que no se cierre
        use_reloader=False,  # Desactivar para evitar problemas con Azure SDK
    )
