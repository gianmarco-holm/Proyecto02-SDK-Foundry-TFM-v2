"""
ai_tutor.py - Tutor Adaptativo RAG LIGHT para TFM

MODELO HÍBRIDO IMPLEMENTADO:
- Retrieval: Preguntas desde SQLite controladas
- Augmentation: IA decide dificultad y reformula explicaciones
- Generation: IA solo explica cuando el estudiante falla 2 veces

La IA NUNCA genera preguntas nuevas, solo explica conceptos.
Esto permite investigación científica comparable en TFM.
"""

import json
import os
import random
import time
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from pathlib import Path

# Nota: El .env ya debe estar cargado por app.py antes de importar este módulo

# Usar AzureOpenAI de la librería openai
from openai import AzureOpenAI

# Importaciones relativas vs absolutas
try:
    from .database import Database
    from .ai_config import build_generation_params
    from .prompts import (
        SYSTEM_PROMPT,
        FEEDBACK_TEMPLATES,
        EXPLANATION_TEMPLATE,
        ENCOURAGEMENT_PHRASES,
        DIFFICULTY_LEVELS,
    )
except ImportError:
    from database import Database
    from ai_config import build_generation_params
    from prompts import (
        SYSTEM_PROMPT,
        FEEDBACK_TEMPLATES,
        EXPLANATION_TEMPLATE,
        ENCOURAGEMENT_PHRASES,
        DIFFICULTY_LEVELS,
    )


class AdaptiveAITutor:
    """
    Tutor Adaptativo RAG LIGHT.

    Las preguntas vienen de SQLite (controladas).
    La IA decide dificultad y explica, nunca genera preguntas.
    """

    def __init__(self, epoca: str = None):
        """Inicializa el tutor con Azure OpenAI y BD."""
        self.endpoint = os.getenv("AZURE_AI_ENDPOINT")
        self.api_key = os.getenv("AZURE_AI_KEY")
        self.deployment = os.getenv("AZURE_AI_DEPLOYMENT", "tfm-v1-imp")
        self.api_version = os.getenv("AZURE_AI_API_VERSION", "2024-12-01-preview")
        self.epoca = epoca

        # Debug de credenciales
        print(
            f"🔐 Azure endpoint: {self.endpoint[:50] if self.endpoint else 'None'}..."
        )
        print(f"🔐 Deployment: {self.deployment}")

        if not self.endpoint or not self.api_key:
            print("⚠️  ADVERTENCIA: Azure credentials no configuradas")
            print("   Las explicaciones usarán fallbacks locales")
            self.client = None
        else:
            try:
                self.client = AzureOpenAI(
                    api_version=self.api_version,
                    azure_endpoint=self.endpoint,
                    api_key=self.api_key,
                )
                print("✅ Cliente Azure OpenAI inicializado correctamente")
            except Exception as e:
                print(f"⚠️  No se pudo conectar a Azure: {e}")
                self.client = None

        # Inicializar BD para acceso RAG LIGHT
        self.db = Database()

        # Estado del estudiante
        self.current_difficulty = 5  # Dificultad inicial (1-10)
        self.consecutive_errors = 0
        self.questions_asked = 0
        self.last_question = None
        self.topics_covered = []
        self._base_pool = self.db.get_all_questions(epoca=self.epoca)
        self.question_pool = self._build_question_pool()

    def reset_student_session(self):
        """Reinicia la sesión del estudiante."""
        self.current_difficulty = 5
        self.consecutive_errors = 0
        self.questions_asked = 0
        self.last_question = None
        self.topics_covered = []
        self._base_pool = self.db.get_all_questions(epoca=self.epoca)
        self.question_pool = self._build_question_pool()

    def _build_question_pool(self) -> list:
        """Crea un pool aleatorio de hasta 10 preguntas para el examen."""
        if len(self._base_pool) <= 10:
            return list(self._base_pool)
        return random.sample(self._base_pool, 10)

    # ==================== MODELO ADAPTATIVO ====================

    def get_next_question(self) -> Dict:
        """
        RAG LIGHT - Selecciona pregunta de BD según dificultad.

        La IA NOT genera preguntas, solo las selecciona de la BD.
        """
        if not self.question_pool:
            return None

        # Filtrar por dificultad dentro del pool
        candidates = [
            q for q in self.question_pool if q["dificultad"] == self.current_difficulty
        ]

        if not candidates:
            # Si no hay del nivel exacto, buscar cercano
            for delta in [1, -1, 2, -2]:
                alt_diff = max(1, min(10, self.current_difficulty + delta))
                candidates = [
                    q for q in self.question_pool if q["dificultad"] == alt_diff
                ]
                if candidates:
                    break

        if not candidates:
            # Fallback: usar cualquiera del pool
            candidates = list(self.question_pool)

        question = random.choice(candidates)
        self.question_pool = [q for q in self.question_pool if q["id"] != question["id"]]

        self.last_question = question
        self.questions_asked += 1
        return {
            "id": question["id"],
            "question_number": self.questions_asked,
            "question": question["question"],
            "options": question["options"],
            "correct_answer": question["correct_answer"],
            "difficulty": question["dificultad"],
            "topic": question["tema"],
        }

    def evaluate_answer(self, student_answer: str, question: Dict) -> Tuple[bool, str]:
        """
        Evalúa la respuesta y genera retroalimentación.

        Lógica adaptativa:
        - Correcta: dificultad += 1
        - 1er error: dificultad -= 1
        - 2do error: llama IA para explicar
        """
        student_answer = student_answer.strip().upper()
        correct_answer = question.get("correct_answer", "A")

        is_correct = student_answer == correct_answer

        if is_correct:
            self.consecutive_errors = 0
            feedback = f"¡Excelente! {ENCOURAGEMENT_PHRASES[0]}"

        else:
            self.consecutive_errors += 1

            if self.consecutive_errors == 1:
                # Primer error: mostrar respuesta correcta
                feedback = self._first_error_feedback(question)
            else:
                # Segundo error: llamar IA para explicar concepto
                feedback = self._ask_ai_explain(question, student_answer)

        return is_correct, feedback

    def _first_error_feedback(self, question: Dict) -> str:
        """Retroalimentación cuando el estudiante comete primer error."""
        correct_answer = question.get("correct_answer", "A")
        correct_text = question.get("options", {}).get(correct_answer, "")

        return f"Esa no es la respuesta correcta. La respuesta es {correct_answer}: {correct_text}. Intenta nuevamente con otra pregunta."

    def _ask_ai_explain(self, question: Dict, student_answer: str) -> str:
        """
        MODELO HÍBRIDO - IA EXPLICA cuando el estudiante falla 2 veces.

        La IA NO corrige la respuesta, solo explica el concepto.
        """
        result = self.generate_ai_explanation(
            question, student_answer, question.get("correct_answer", "A")
        )
        return result.get("explanation", self._local_explanation(question))

    def generate_ai_explanation(
        self,
        question: Dict,
        student_answer: str,
        correct_answer: str,
        student_profile: Dict = None,
    ) -> Dict:
        """
        MODELO PEDAGÓGICO - IA genera explicación PERSONALIZADA cuando el estudiante falla 2 veces.

        La IA considera:
        - Avatar del estudiante (para personalizar el tono)
        - Estilo de aprendizaje preferido (detailed, examples, brief)
        - Nivel actual del estudiante (Explorador, Aventurero, Sabio Inca)

        Returns:
            Dict con: explanation, ai_used, prompt, tokens
        """
        topic = question.get("tema", "Historia del Perú")
        correct_text = question.get("options", {}).get(correct_answer, "")
        student_text = question.get("options", {}).get(student_answer, "")

        # Extraer información del perfil
        profile = student_profile or {}
        avatar = profile.get("avatar", "🎓")
        avatar_name = profile.get("avatar_name", "estudiante")
        learning_style = profile.get("learning_style", "examples")
        current_level = profile.get("current_level", 1)
        level_name = profile.get("level_name", "Explorador")

        print(f"🎭 PERFIL RECIBIDO EN AI_TUTOR:")
        print(f"   Avatar: {avatar} ({avatar_name})")
        print(f"   Estilo: {learning_style}")
        print(f"   Nivel: {current_level} ({level_name})")

        # Mapeo de estilos de aprendizaje a español
        style_names = {
            "detailed": "Detallado",
            "examples": "Con Ejemplos",
            "brief": "Breve",
        }
        style_display = style_names.get(learning_style, "Con Ejemplos")

        # Emoji de nivel
        level_emoji = {1: "🐢", 2: "🐒", 3: "🐆"}.get(current_level, "🐢")

        prompt = f"""⚠️ ANTES DE RESPONDER, DEBES ANALIZAR OBLIGATORIAMENTE ESTE PERFIL:

═══════════════════════════════════════════════════════
📋 PERFIL DEL ALUMNO (OBLIGATORIO USAR)
═══════════════════════════════════════════════════════
🎭 Avatar elegido: {avatar} {avatar_name}
📚 Estilo de aprendizaje: {style_display}
{level_emoji} Nivel del alumno: {level_name} (nivel {current_level}/3)
═══════════════════════════════════════════════════════

📝 CONTEXTO DE LA PREGUNTA:
- Tema: {topic}
- Pregunta: {question.get("question")}
- Respuesta del estudiante: {student_answer}) {student_text}
- Respuesta correcta: {correct_answer}) {correct_text}

═══════════════════════════════════════════════════════
🚨 INSTRUCCIONES OBLIGATORIAS - NO IGNORAR
═══════════════════════════════════════════════════════

1️⃣ ADAPTAR AL ESTILO DE APRENDIZAJE "{style_display}":
   {"📖 DETALLADO: Escribe 4-5 oraciones con contexto histórico completo." if learning_style == "detailed" else "💡 CON EJEMPLOS: Escribe 3-4 oraciones usando comparaciones del día a día de un niño." if learning_style == "examples" else "⚡ BREVE: Máximo 2 oraciones, directas y claras. Sin rodeos."}

2️⃣ ADAPTAR EL TONO AL NIVEL "{level_name}":
   {"🐢 EXPLORADOR: Tono MUY cariñoso, paciente y alentador. Usa diminutivos. Celebra el esfuerzo." if current_level == 1 else "🐒 AVENTURERO: Tono motivador, reconoce que ya tiene experiencia. Más confianza." if current_level == 2 else "🐆 SABIO INCA: Explicación más profunda y conceptual. Trato respetuoso como experto."}

3️⃣ USAR METÁFORAS DEL AVATAR {avatar} {avatar_name}:
   {"🦜 LORO: Usa referencias a la CURIOSIDAD y hacer preguntas. Ej: 'Como un loro curioso que siempre pregunta...'" if avatar == "🦜" else "🐆 JAGUAR: Usa referencias a la RAPIDEZ MENTAL y AGILIDAD. Ej: 'Con tu mente ágil como un jaguar...'" if avatar == "🐆" else "🐢 TORTUGA: Usa referencias al APRENDIZAJE PASO A PASO. Ej: 'Como la tortuga sabia que avanza segura...'" if avatar == "🐢" else "🐒 MONO: Usa TONO JUGUETÓN y DIVERTIDO. Ej: '¡Qué aventura de aprendizaje, monito!'" if avatar == "🐒" else "🦙 LLAMA: Usa referencias al ESFUERZO y CONSTANCIA. Ej: 'Como la llama que sube montañas con paciencia...'" if avatar == "🦙" else "🦅 CÓNDOR: Usa referencias a la VISIÓN AMPLIA. Ej: 'Desde las alturas, como el cóndor, podemos ver que...'"}

4️⃣ ESTRUCTURA OBLIGATORIA DE LA RESPUESTA:
   a) Saludo personalizado mencionando al {avatar_name}
   b) Explicación adaptada al estilo {style_display}
   c) Mensaje motivador final acorde al nivel {level_name}

═══════════════════════════════════════════════════════
🚫 PROHIBIDO:
- Feedback genérico sin personalización
- Ignorar el avatar, nivel o estilo
- Usar bullet points o listas
- Repetir la pregunta textualmente
- Ser frío o impersonal
- Usar lenguaje no apto para menores de edad
- Salir del contexto de alumnos de primaria del colegio Karol Wojtyla
═══════════════════════════════════════════════════════

Ahora escribe el feedback PERSONALIZADO para este {avatar} {avatar_name} de nivel {level_name} con estilo {style_display}:"""

        if not self.client:
            # Fallback si Azure no está disponible
            return {
                "explanation": self._local_explanation(question),
                "ai_used": False,
                "prompt": prompt,
                "tokens": 0,
                "latency_ms": 0,
            }

        try:
            start_time = time.perf_counter()
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                model=self.deployment,
                **build_generation_params(
                    max_tokens=500,  # Aumentado para estilos detallados
                    temperature=0.8,  # Un poco más creativo para personalización
                ),
            )

            explanation = response.choices[0].message.content
            tokens_used = response.usage.total_tokens if response.usage else 0
            latency_ms = int((time.perf_counter() - start_time) * 1000)

            print(f"🤖 RESPUESTA IA (tokens: {tokens_used}):")
            print(f"   {explanation[:200]}...")

            # Formatear respuesta con avatar y respuesta correcta
            full_explanation = f"{avatar} 🎓 La respuesta correcta es: {correct_answer}) {correct_text}\n\n💡 {explanation}\n\n{level_emoji} ¡Vamos con la siguiente pregunta, {avatar_name}! 💪"

            return {
                "explanation": full_explanation,
                "ai_used": True,
                "prompt": prompt,
                "tokens": tokens_used,
                "latency_ms": latency_ms,
            }

        except Exception as e:
            print(f"⚠️  Error llamando a Azure AI: {e}")
            return {
                "explanation": f"{avatar} La respuesta correcta es: {correct_answer}) {correct_text}. {self._local_explanation(question, avatar_name)}",
                "ai_used": False,
                "prompt": prompt,
                "tokens": 0,
                "latency_ms": 0,
            }

    def _local_explanation(
        self, question: Dict, avatar_name: str = "estudiante"
    ) -> str:
        """Explicación fallback sin Azure."""
        topic = question.get("tema", "Historia del Perú")
        return f"¡No te preocupes, {avatar_name}! Este tema sobre {topic} puede ser difícil. Vamos a intentar con otra pregunta para que sigas aprendiendo."

    def get_difficulty_for_next_question(self, was_correct: bool) -> int:
        """
        Ajusta la dificultad según el desempeño.

        - Correcta: aumentar dificultad
        - Error: disminuir dificultad
        """
        if was_correct:
            self.current_difficulty = min(10, self.current_difficulty + 1)
        else:
            if self.consecutive_errors >= 1:
                self.current_difficulty = max(1, self.current_difficulty - 1)

        return self.current_difficulty

    def generate_final_feedback(
        self,
        student_name: str,
        score: float,
        correct_answers: int,
        total_questions: int,
        responses: list,
        exam_mode: str,
    ) -> Dict:
        """
        Genera feedback final personalizado al terminar el examen.

        REGLAS PEDAGÓGICAS:
        1. Reconocer el esfuerzo
        2. Resumir el desempeño
        3. Sugerir 1 mejora concreta
        4. Motivar sin presionar

        Args:
            student_name: Nombre del estudiante
            score: Puntuación obtenida (0-100)
            correct_answers: Respuestas correctas
            total_questions: Total de preguntas
            responses: Lista de respuestas con detalles
            exam_mode: "adaptativo" o "tradicional"

        Returns:
            Dict con mensaje de IA y metadatos
        """
        # Analizar errores para personalizar feedback
        incorrect_topics = []
        correct_topics = []
        learned_concepts = []

        for resp in responses:
            topic = resp.get("topic", "Historia del Perú")
            question = resp.get("question", "")
            if resp.get("is_correct"):
                correct_topics.append(topic)
                # Extraer concepto aprendido
                if "Inca" in question or "incas" in question.lower():
                    learned_concepts.append("el Imperio Inca")
                elif "independencia" in question.lower():
                    learned_concepts.append("la Independencia del Perú")
                elif "virrey" in question.lower() or "virreinato" in question.lower():
                    learned_concepts.append("el Virreinato")
                elif "conquista" in question.lower() or "Pizarro" in question:
                    learned_concepts.append("la Conquista española")
                elif "batalla" in question.lower():
                    learned_concepts.append("las batallas de la independencia")
            else:
                incorrect_topics.append(topic)

        # Crear resumen del desempeño
        performance_summary = {
            "score": score,
            "correct": correct_answers,
            "total": total_questions,
            "strong_topics": list(set(correct_topics)),
            "weak_topics": list(set(incorrect_topics)),
            "learned": list(set(learned_concepts)),
        }

        # Construir prompt para IA
        prompt = f"""Eres un tutor de Historia del Perú para niños de primaria (8-12 años).
Un estudiante acaba de terminar su examen y necesitas darle un mensaje final personalizado.

DATOS DEL ESTUDIANTE:
- Nombre: {student_name}
- Modo de examen: {exam_mode}
- Puntuación: {score}% ({correct_answers}/{total_questions} correctas)
- Temas donde acertó: {', '.join(set(correct_topics)) if correct_topics else 'Ninguno'}
- Temas donde falló: {', '.join(set(incorrect_topics)) if incorrect_topics else 'Ninguno'}
- Conceptos que aprendió: {', '.join(set(learned_concepts)) if learned_concepts else 'Varios conceptos'}

REGLAS PEDAGÓGICAS (OBLIGATORIAS):
1. 🎉 Reconoce su esfuerzo (aunque no haya sacado buena nota)
2. 🧠 Incluye "Hoy aprendí que..." con algo específico de sus respuestas correctas
3. 💡 Sugiere UNA mejora concreta basada en sus errores
4. 🌟 Motiva sin presionar

FORMATO DE RESPUESTA (usa exactamente esta estructura):
🎉 [Reconocimiento del esfuerzo - 1 oración]

🧠 Hoy aprendí que... [algo específico que demostró saber]

💡 [Sugerencia concreta basada en lo que falló]

🌟 [Mensaje motivador final]

        REGLAS:
- Lenguaje simple para niños
- Máximo 5 oraciones en total
- Sé cálido y cercano
- Usa español peruano
- NO uses palabras difíciles
- NO hagas que se sienta mal por sus errores
- NO uses lenguaje no apto para menores de edad
- Contexto: alumnos de primaria del colegio Karol Wojtyla"""

        if not self.client:
            # Fallback si Azure no está disponible
            return self._local_final_feedback(
                student_name,
                score,
                correct_answers,
                total_questions,
                performance_summary,
            )

        try:
            start_time = time.perf_counter()
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "Eres un tutor amigable de Historia del Perú para niños de primaria.",
                    },
                    {"role": "user", "content": prompt},
                ],
                model=self.deployment,
                **build_generation_params(
                    max_tokens=400,
                    temperature=0.8,
                ),
            )

            ai_message = response.choices[0].message.content
            tokens_used = response.usage.total_tokens if response.usage else 0
            latency_ms = int((time.perf_counter() - start_time) * 1000)

            return {
                "ai_message": ai_message,
                "prompt_used": prompt,
                "performance_summary": json.dumps(performance_summary),
                "tokens_used": tokens_used,
                "ai_used": True,
                "latency_ms": latency_ms,
            }

        except Exception as e:
            print(f"⚠️ Error generando feedback final con IA: {e}")
            return self._local_final_feedback(
                student_name,
                score,
                correct_answers,
                total_questions,
                performance_summary,
            )

    def _local_final_feedback(
        self,
        student_name: str,
        score: float,
        correct_answers: int,
        total_questions: int,
        performance_summary: dict,
    ) -> Dict:
        """Genera feedback local cuando Azure no está disponible."""

        learned = performance_summary.get("learned", ["la Historia del Perú"])
        weak = performance_summary.get("weak_topics", [])

        if score >= 80:
            message = f"""🎉 ¡Excelente trabajo, {student_name}! Has demostrado que te esforzaste mucho.

🧠 Hoy aprendí que... conoces muy bien {learned[0] if learned else 'la Historia del Perú'}.

💡 Sigue así y pronto serás un experto en historia.

🌟 ¡Eres increíble! Cada día aprendes más."""
        elif score >= 60:
            message = f"""🎉 ¡Muy bien, {student_name}! Se nota que pusiste empeño en el examen.

🧠 Hoy aprendí que... sabes sobre {learned[0] if learned else 'varios temas de historia'}.

💡 La próxima vez podemos practicar más sobre {weak[0] if weak else 'los temas que te costaron'}.

🌟 ¡Vas por buen camino! Cada error es una oportunidad de aprender."""
        else:
            message = f"""🎉 ¡Gracias por intentarlo, {student_name}! El esfuerzo es lo que cuenta.

🧠 Hoy aprendí que... estás conociendo {learned[0] if learned else 'la Historia del Perú'}.

💡 Te sugiero repasar sobre {weak[0] if weak else 'los Incas y la Conquista'} con videos o cuentos.

🌟 ¡No te rindas! Los grandes historiadores también empezaron aprendiendo poco a poco."""

        return {
            "ai_message": message,
            "prompt_used": "Fallback local - Azure no disponible",
            "performance_summary": json.dumps(performance_summary),
            "tokens_used": 0,
            "ai_used": False,
        }


class TraditionalExamGenerator:
    """
    Generador de examen TRADICIONAL.

    Usa las mismas preguntas controladas de SQLite,
    pero en orden FIJO (no adaptativo).
    Las preguntas NO se repiten en un examen.
    """

    def __init__(self, epoca: str = None):
        """Inicializa con acceso a BD."""
        self.db = Database()
        self.epoca = epoca
        self.all_questions = self.db.get_all_questions(epoca=self.epoca)
        self.current_index = 0
        self.selected_questions = self._select_exam_questions()

    def reset(self):
        """Reinicia el contador de preguntas."""
        self.current_index = 0
        self.all_questions = self.db.get_all_questions(epoca=self.epoca)
        self.selected_questions = self._select_exam_questions()

    def _select_exam_questions(self) -> list:
        """Selecciona preguntas aleatorias para el examen tradicional."""
        if len(self.all_questions) <= 10:
            return list(self.all_questions)
        return random.sample(self.all_questions, 10)

    def get_next_question(self) -> Optional[Dict]:
        """
        Obtiene la siguiente pregunta en orden fijo.

        RAG LIGHT: Todas las preguntas vienen de SQLite.
        El orden es siempre el mismo (NO adaptativo).
        Límite: 10 preguntas para examen tradicional
        """
        if (
            self.current_index >= len(self.selected_questions)
            or self.current_index >= 10
        ):
            return None

        question = self.selected_questions[self.current_index]
        self.current_index += 1

        return {
            "id": question["id"],
            "question_number": self.current_index,
            "question": question["question"],
            "options": question["options"],
            "correct_answer": question["correct_answer"],
            "difficulty": question["dificultad"],
            "topic": question["tema"],
        }

    def has_next_question(self) -> bool:
        """Verifica si hay más preguntas."""
        return (
            self.current_index < len(self.selected_questions)
            and self.current_index < 10
        )

    def get_total_questions(self) -> int:
        """Obtiene el total de preguntas en el examen tradicional."""
        return min(len(self.selected_questions), 10)


if __name__ == "__main__":
    print("🤖 Sistema de Tutor Adaptativo RAG LIGHT")
    print("✓ Modelo híbrido para investigación TFM")
