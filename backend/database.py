"""
database.py - Gestión de base de datos SQLite para TFM
Módulo para crear, conectar y gestionar la base de datos de estudiantes y resultados.
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class Database:
    """Gestor de base de datos SQLite para el sistema de aprendizaje adaptativo."""

    def __init__(self, db_path: str = "data/tfm_learning.db"):
        """Inicializa la conexión a la base de datos.

        Args:
            db_path: Ruta a la base de datos SQLite
        """
        self.db_path = db_path
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.init_database()

    def get_connection(self) -> sqlite3.Connection:
        """Obtiene una conexión a la base de datos."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_database(self) -> None:
        """Inicializa las tablas de la base de datos."""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Tabla de estudiantes
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        # Tabla de exámenes
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                exam_mode TEXT NOT NULL,
                total_questions INTEGER NOT NULL,
                correct_answers INTEGER NOT NULL,
                score REAL NOT NULL,
                exam_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                responses TEXT,
                FOREIGN KEY(student_id) REFERENCES students(id)
            )
        """
        )

        # Tabla de respuestas detalladas (MODELO ANDAMIAJE)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_id INTEGER NOT NULL,
                question_id INTEGER NOT NULL,
                question_number INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                student_answer TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                is_correct INTEGER NOT NULL,
                difficulty_level INTEGER,
                feedback TEXT,
                attempt_number INTEGER DEFAULT 1,
                options_order TEXT,
                hint_shown INTEGER DEFAULT 0,
                reformulated INTEGER DEFAULT 0,
                ai_explanation_used INTEGER DEFAULT 0,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(exam_id) REFERENCES exams(id)
            )
        """
        )

        # Tabla para guardar feedback de IA (TRACKING)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS ai_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                answer_id INTEGER NOT NULL,
                model_name TEXT NOT NULL,
                prompt_used TEXT,
                explanation_text TEXT NOT NULL,
                tokens_used INTEGER,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(answer_id) REFERENCES answers(id)
            )
        """
        )

        # Tabla para feedback final de IA al terminar examen (REGLAS PEDAGÓGICAS)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS final_ai_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_id INTEGER NOT NULL,
                prompt_used TEXT,
                ai_message TEXT NOT NULL,
                performance_summary TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(exam_id) REFERENCES exams(id)
            )
        """
        )

        # Tabla de preguntas (si no existe)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                epoca TEXT NOT NULL,
                tema TEXT NOT NULL,
                dificultad INTEGER NOT NULL,
                pregunta TEXT NOT NULL,
                opcion_a TEXT NOT NULL,
                opcion_b TEXT NOT NULL,
                opcion_c TEXT NOT NULL,
                opcion_d TEXT NOT NULL,
                correcta TEXT NOT NULL CHECK (correcta IN ('A','B','C','D')),
                justificacion TEXT
            )
        """
        )

        # Migracion suave: agregar columna epoca si no existe
        cursor.execute("PRAGMA table_info(questions)")
        columns = [row[1] for row in cursor.fetchall()]
        if "epoca" not in columns:
            cursor.execute(
                "ALTER TABLE questions ADD COLUMN epoca TEXT NOT NULL DEFAULT 'antiguo'"
            )

        # Normalizar epoca para bases existentes
        cursor.execute(
            """
            UPDATE questions
            SET epoca = 'virreinal'
            WHERE (epoca IS NULL OR epoca = '' OR epoca = 'antiguo')
              AND tema IN ('Virreinato', 'Conquista', 'Economia', 'Religion', 'Sociedad', 'Idioma', 'Cultura')
        """
        )
        cursor.execute(
            """
            UPDATE questions
            SET epoca = 'republicano'
            WHERE (epoca IS NULL OR epoca = '' OR epoca = 'antiguo')
              AND tema IN ('Independencia', 'República', 'Historia general', 'Historia', 'Simbolos', 'Geografia', 'Fiestas', 'Republica')
        """
        )
        cursor.execute(
            """
            UPDATE questions
            SET epoca = 'antiguo'
            WHERE (epoca IS NULL OR epoca = '')
              AND tema IN ('Incas', 'Culturas')
        """
        )

        # Sembrar preguntas mínimas si la tabla está vacía (para pruebas)
        try:
            cursor.execute("SELECT COUNT(1) FROM questions")
            count = cursor.fetchone()[0]
            if count == 0:
                sample_questions = [
                    ("antiguo", "Incas", 3, "¿Cuál fue la capital del Imperio Inca?", "Cusco", "Lima", "Arequipa", "Trujillo", "A", "El Cusco fue el centro político y cultural del Tahuantinsuyo."),
                    ("antiguo", "Conquista", 4, "¿Quién lideró la expedición que capturó a Atahualpa?", "Simón Bolívar", "Francisco Pizarro", "Hernán Cortés", "Diego de Almagro", "B", "Pizarro encabezó la expedición que tomó prisionero a Atahualpa en Cajamarca."),
                    ("republicano", "Independencia", 5, "¿En qué año se proclamó la independencia del Perú?", "1810", "1821", "1824", "1830", "B", "La independencia se proclamó el 28 de julio de 1821 en Lima."),
                    ("antiguo", "Incas", 2, "¿Cómo se llamaban los caminos Incas?", "Qhapaq Ñan", "Camino Real", "Vía Inca", "Carretera del Sol", "A", "El Qhapaq Ñan era la extensa red vial del Tahuantinsuyo."),
                    ("virreinal", "Virreinato", 6, "¿Qué institución administraba justicia en el Virreinato del Perú?", "Cabildo", "Audiencia", "Cacicazgo", "Ayuntamiento", "B", "La Real Audiencia era el tribunal superior de justicia."),
                    ("republicano", "República", 4, "¿Qué batalla consolidó la independencia del Perú?", "Ayacucho", "Junín", "Pichincha", "Maipú", "A", "La batalla de Ayacucho (1824) selló la independencia en Sudamérica."),
                    ("antiguo", "Incas", 1, "¿Qué idioma hablaban principalmente los incas?", "Aymara", "Quechua", "Mapudungun", "Guaraní", "B", "El quechua fue la lengua general del imperio."),
                    ("antiguo", "Conquista", 5, "¿Dónde fue ejecutado Atahualpa?", "Cusco", "Lima", "Cajamarca", "Quito", "C", "Atahualpa fue ejecutado en Cajamarca en 1533."),
                    ("antiguo", "Incas", 1, "¿Qué animal era sagrado para los incas?", "Cóndor", "Cebra", "Tigre", "Pingüino", "A", "El cóndor era un símbolo importante en la cosmovisión andina."),
                    ("antiguo", "Incas", 2, "¿Cómo se llamaba el sistema de nudos que usaban los incas para contar?", "Quipus", "Mapas", "Libros", "Cartas", "A", "Los quipus eran cuerdas con nudos para registrar números."),
                    ("virreinal", "Virreinato", 3, "¿Cuál era la ciudad más importante durante el Virreinato del Perú?", "Cusco", "Lima", "Piura", "Tacna", "B", "Lima fue la capital del Virreinato del Perú."),
                    ("republicano", "Independencia", 3, "¿Qué libertador proclamó la independencia del Perú en Lima?", "Simón Bolívar", "José de San Martín", "Miguel Grau", "Andrés Avelino Cáceres", "B", "José de San Martín proclamó la independencia en Lima."),
                    ("republicano", "República", 2, "¿En qué mes se celebra la independencia del Perú?", "Enero", "Marzo", "Julio", "Noviembre", "C", "Las Fiestas Patrias se celebran en julio."),
                    ("republicano", "Historia general", 2, "¿Cómo se llama la bandera del Perú?", "Bandera roja y blanca", "Bandera azul y blanca", "Bandera verde y blanca", "Bandera amarilla y roja", "A", "La bandera del Perú es roja y blanca."),
                ]

                cursor.executemany(
                    """
                    INSERT INTO questions (epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, correcta, justificacion)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    sample_questions,
                )
        except Exception:
            # Si falla la siembra, continuar igualmente (tabla creada)
            pass

        conn.commit()
        conn.close()

    def create_student(self, name: str) -> int:
        """Crea un nuevo estudiante o retorna el ID si ya existe.
        
        IMPORTANTE: Permite que estudiantes den múltiples exámenes.
        Esto es necesario para el flujo completo del TFM.

        Args:
            name: Nombre del estudiante

        Returns:
            ID del estudiante (creado o existente)
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        # Primero verificar si ya existe
        cursor.execute("SELECT id FROM students WHERE name = ?", (name,))
        result = cursor.fetchone()
        
        if result:
            conn.close()
            return result[0]  # Retornar ID existente
        
        try:
            cursor.execute("INSERT INTO students (name) VALUES (?)", (name,))
            conn.commit()
            student_id = cursor.lastrowid
            conn.close()
            return student_id
        except sqlite3.IntegrityError:
            conn.close()
            # Si por alguna razón falla, intentar obtener el ID existente
            cursor.execute("SELECT id FROM students WHERE name = ?", (name,))
            result = cursor.fetchone()
            return result[0] if result else None

    def get_student_id(self, name: str) -> Optional[int]:
        """Obtiene el ID de un estudiante por nombre.

        Args:
            name: Nombre del estudiante

        Returns:
            ID del estudiante o None si no existe
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM students WHERE name = ?", (name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None

    def create_exam(
        self,
        student_id: int,
        exam_mode: str,
        total_questions: int,
        correct_answers: int,
        score: float,
        responses: List[Dict],
    ) -> int:
        """Crea un nuevo registro de examen.

        Args:
            student_id: ID del estudiante
            exam_mode: Modo del examen ('tradicional' o 'adaptativo')
            total_questions: Número total de preguntas
            correct_answers: Número de respuestas correctas
            score: Puntuación del examen
            responses: Lista de respuestas del estudiante

        Returns:
            ID del examen creado
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        responses_json = json.dumps(responses, ensure_ascii=False, indent=2)

        cursor.execute(
            """
            INSERT INTO exams 
            (student_id, exam_mode, total_questions, correct_answers, score, responses)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (
                student_id,
                exam_mode,
                total_questions,
                correct_answers,
                score,
                responses_json,
            ),
        )

        conn.commit()
        exam_id = cursor.lastrowid
        conn.close()
        return exam_id

    def add_answer(
        self,
        exam_id: int,
        question_id: int,
        question_number: int,
        question_text: str,
        student_answer: str,
        correct_answer: str,
        is_correct: bool,
        difficulty_level: int = 0,
        feedback: str = "",
        attempt_number: int = 1,
        options_order: str = None,
        hint_shown: bool = False,
        reformulated: bool = False,
        ai_explanation_used: bool = False,
    ) -> int:
        """Registra una respuesta detallada del estudiante (MODELO ANDAMIAJE).

        Args:
            exam_id: ID del examen
            question_id: ID de la pregunta
            question_number: Número de la pregunta
            question_text: Texto de la pregunta
            student_answer: Respuesta del estudiante
            correct_answer: Respuesta correcta
            is_correct: Si la respuesta es correcta
            difficulty_level: Nivel de dificultad
            feedback: Retroalimentación
            attempt_number: 1 o 2 (intento)
            options_order: JSON con orden de opciones
            hint_shown: Si se mostró pista
            reformulated: Si fue reformulada
            ai_explanation_used: Si se usó IA

        Returns:
            ID de la respuesta insertada
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO answers
            (exam_id, question_id, question_number, question_text, student_answer, 
             correct_answer, is_correct, difficulty_level, feedback, attempt_number,
             options_order, hint_shown, reformulated, ai_explanation_used)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                exam_id,
                question_id,
                question_number,
                question_text,
                student_answer,
                correct_answer,
                1 if is_correct else 0,
                difficulty_level,
                feedback,
                attempt_number,
                options_order,
                1 if hint_shown else 0,
                1 if reformulated else 0,
                1 if ai_explanation_used else 0,
            ),
        )

        conn.commit()
        answer_id = cursor.lastrowid
        conn.close()
        return answer_id

    def save_ai_feedback(
        self,
        answer_id: int,
        model_name: str,
        prompt_used: str,
        explanation_text: str,
        tokens_used: int = 0,
    ) -> None:
        """Guarda el feedback generado por Azure AI para análisis.

        Args:
            answer_id: ID de la respuesta
            model_name: Nombre del modelo (gpt-4o-mini)
            prompt_used: Prompt enviado a la IA
            explanation_text: Explicación generada
            tokens_used: Tokens consumidos
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO ai_feedback
            (answer_id, model_name, prompt_used, explanation_text, tokens_used)
            VALUES (?, ?, ?, ?, ?)
        """,
            (answer_id, model_name, prompt_used, explanation_text, tokens_used),
        )

        conn.commit()
        conn.close()

    def save_final_ai_feedback(
        self,
        exam_id: int,
        prompt_used: str,
        ai_message: str,
        performance_summary: str,
    ) -> int:
        """Guarda el feedback final de IA al terminar el examen.

        Args:
            exam_id: ID del examen
            prompt_used: Prompt enviado a la IA
            ai_message: Mensaje completo generado por IA
            performance_summary: Resumen del desempeño

        Returns:
            ID del feedback guardado
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO final_ai_feedback
            (exam_id, prompt_used, ai_message, performance_summary)
            VALUES (?, ?, ?, ?)
        """,
            (exam_id, prompt_used, ai_message, performance_summary),
        )

        conn.commit()
        feedback_id = cursor.lastrowid
        conn.close()
        return feedback_id

    def get_student_results(self, name: str) -> Dict:
        """Obtiene los resultados de un estudiante.

        Args:
            name: Nombre del estudiante

        Returns:
            Diccionario con información del estudiante y sus exámenes
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        # Obtener información del estudiante
        cursor.execute(
            "SELECT id, name, created_at FROM students WHERE name = ?", (name,)
        )
        student = cursor.fetchone()

        if not student:
            conn.close()
            return None

        # Obtener exámenes del estudiante
        cursor.execute(
            """
            SELECT id, exam_mode, total_questions, correct_answers, score, exam_date
            FROM exams
            WHERE student_id = ?
            ORDER BY exam_date DESC
        """,
            (student["id"],),
        )

        exams = [dict(row) for row in cursor.fetchall()]
        conn.close()

        return {
            "id": student["id"],
            "name": student["name"],
            "created_at": student["created_at"],
            "exams": exams,
        }

    def get_exam_details(self, exam_id: int) -> Dict:
        """Obtiene detalles de un examen específico.

        Args:
            exam_id: ID del examen

        Returns:
            Diccionario con detalles del examen
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, exam_mode, total_questions, correct_answers, score, exam_date, responses
            FROM exams
            WHERE id = ?
        """,
            (exam_id,),
        )

        exam = cursor.fetchone()
        if not exam:
            conn.close()
            return None

        # Obtener respuestas detalladas
        cursor.execute(
            """
            SELECT question_number, question_text, student_answer, correct_answer, 
                   is_correct, feedback
            FROM answers
            WHERE exam_id = ?
            ORDER BY question_number
        """,
            (exam_id,),
        )

        answers = [dict(row) for row in cursor.fetchall()]
        conn.close()

        exam_dict = dict(exam)
        exam_dict["responses"] = json.loads(exam_dict["responses"])
        exam_dict["answers"] = answers

        return exam_dict

    def get_all_students(self) -> List[Dict]:
        """Obtiene lista de todos los estudiantes.

        Returns:
            Lista de diccionarios con información de estudiantes
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, name, created_at FROM students ORDER BY created_at DESC"
        )
        students = [dict(row) for row in cursor.fetchall()]
        conn.close()

        return students

    def get_statistics(self) -> Dict:
        """Obtiene estadísticas generales del sistema.

        Returns:
            Diccionario con estadísticas del sistema
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        # Total de estudiantes
        cursor.execute("SELECT COUNT(*) as count FROM students")
        total_students = cursor.fetchone()["count"]

        # Total de exámenes
        cursor.execute("SELECT COUNT(*) as count FROM exams")
        total_exams = cursor.fetchone()["count"]

        # Promedio de calificaciones
        cursor.execute("SELECT AVG(score) as avg_score FROM exams")
        avg_score = cursor.fetchone()["avg_score"] or 0

        # Exámenes por modo
        cursor.execute(
            """
            SELECT exam_mode, COUNT(*) as count
            FROM exams
            GROUP BY exam_mode
        """
        )
        exams_by_mode = {row["exam_mode"]: row["count"] for row in cursor.fetchall()}

        conn.close()

        return {
            "total_students": total_students,
            "total_exams": total_exams,
            "average_score": round(avg_score, 2),
            "exams_by_mode": exams_by_mode,
        }

    # ==================== MÉTODOS RAG LIGHT ====================
    # Recuperación de preguntas controladas desde BD (NO generación con IA)

    def get_question_by_id(self, question_id: int) -> Optional[Dict]:
        """Obtiene una pregunta específica por ID.

        Args:
            question_id: ID de la pregunta

        Returns:
            Diccionario con datos de la pregunta o None
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, 
                   correcta, justificacion
            FROM questions WHERE id = ?
        """,
            (question_id,),
        )
        result = cursor.fetchone()
        conn.close()

        if result:
            return {
                "id": result["id"],
                "epoca": result["epoca"],
                "tema": result["tema"],
                "dificultad": result["dificultad"],
                "question": result["pregunta"],
                "options": {
                    "A": result["opcion_a"],
                    "B": result["opcion_b"],
                    "C": result["opcion_c"],
                    "D": result["opcion_d"],
                },
                "correct_answer": result["correcta"],
                "justification": result["justificacion"],
            }
        return None

    def get_questions_by_difficulty(
        self, dificultad: int, limit: int = 5, epoca: str = None
    ) -> List[Dict]:
        """Obtiene preguntas por nivel de dificultad (RAG LIGHT).

        Este es el corazón del modelo adaptativo: selecciona preguntas
        controladas de la BD según la dificultad actual del estudiante.

        Args:
            dificultad: Nivel de dificultad (1-10)
            limit: Número máximo de preguntas a retornar

        Returns:
            Lista de preguntas del nivel especificado
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        # Asegurar que dificultad está en rango válido
        dificultad = max(1, min(10, dificultad))

        if epoca:
            cursor.execute(
                """
                SELECT id, epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, 
                       correcta, justificacion
                FROM questions
                WHERE dificultad = ? AND epoca = ?
                ORDER BY RANDOM()
                LIMIT ?
            """,
                (dificultad, epoca, limit),
            )
        else:
            cursor.execute(
                """
                SELECT id, epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, 
                       correcta, justificacion
                FROM questions
                WHERE dificultad = ?
                ORDER BY RANDOM()
                LIMIT ?
            """,
                (dificultad, limit),
            )

        questions = []
        for row in cursor.fetchall():
            questions.append(
                {
                    "id": row["id"],
                    "epoca": row["epoca"],
                    "tema": row["tema"],
                    "dificultad": row["dificultad"],
                    "question": row["pregunta"],
                    "options": {
                        "A": row["opcion_a"],
                        "B": row["opcion_b"],
                        "C": row["opcion_c"],
                        "D": row["opcion_d"],
                    },
                    "correct_answer": row["correcta"],
                    "justification": row["justificacion"],
                }
            )

        conn.close()
        return questions

    def get_question_by_difficulty_and_topic(
        self, dificultad: int, tema: str = None, epoca: str = None
    ) -> Optional[Dict]:
        """Obtiene una pregunta aleatoria de dificultad y tema específicos.

        RAG LIGHT: Selecciona preguntas controladas adaptando solo
        la dificultad y tema, nunca generando con IA.

        Args:
            dificultad: Nivel (1-10)
            tema: Tema opcional (Incas, Conquista, Independencia, etc)

        Returns:
            Una pregunta aleatoria del nivel/tema solicitado
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        dificultad = max(1, min(10, dificultad))

        if tema and epoca:
            cursor.execute(
                """
                SELECT id, epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, 
                       correcta, justificacion
                FROM questions
                WHERE dificultad = ? AND tema = ? AND epoca = ?
                ORDER BY RANDOM()
                LIMIT 1
            """,
                (dificultad, tema, epoca),
            )
        elif tema:
            cursor.execute(
                """
                SELECT id, epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, 
                       correcta, justificacion
                FROM questions
                WHERE dificultad = ? AND tema = ?
                ORDER BY RANDOM()
                LIMIT 1
            """,
                (dificultad, tema),
            )
        elif epoca:
            cursor.execute(
                """
                SELECT id, epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, 
                       correcta, justificacion
                FROM questions
                WHERE dificultad = ? AND epoca = ?
                ORDER BY RANDOM()
                LIMIT 1
            """,
                (dificultad, epoca),
            )
        else:
            cursor.execute(
                """
                SELECT id, epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, 
                       correcta, justificacion
                FROM questions
                WHERE dificultad = ?
                ORDER BY RANDOM()
                LIMIT 1
            """,
                (dificultad,),
            )

        result = cursor.fetchone()
        conn.close()

        if result:
            return {
                "id": result["id"],
                "epoca": result["epoca"],
                "tema": result["tema"],
                "dificultad": result["dificultad"],
                "question": result["pregunta"],
                "options": {
                    "A": result["opcion_a"],
                    "B": result["opcion_b"],
                    "C": result["opcion_c"],
                    "D": result["opcion_d"],
                },
                "correct_answer": result["correcta"],
                "justification": result["justificacion"],
            }
        return None

    def get_all_questions(self, epoca: str = None) -> List[Dict]:
        """Obtiene TODAS las preguntas para examen tradicional.

        Args:
            None

        Returns:
            Lista de todas las preguntas ordenadas por dificultad
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        if epoca:
            cursor.execute(
                """
                SELECT id, epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, 
                       correcta, justificacion
                FROM questions
                WHERE epoca = ?
                ORDER BY dificultad ASC, id ASC
            """,
                (epoca,),
            )
        else:
            cursor.execute(
                """
                SELECT id, epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, 
                       correcta, justificacion
                FROM questions
                ORDER BY dificultad ASC, id ASC
            """
            )

        questions = []
        for row in cursor.fetchall():
            questions.append(
                {
                    "id": row["id"],
                    "epoca": row["epoca"],
                    "tema": row["tema"],
                    "dificultad": row["dificultad"],
                    "question": row["pregunta"],
                    "options": {
                        "A": row["opcion_a"],
                        "B": row["opcion_b"],
                        "C": row["opcion_c"],
                        "D": row["opcion_d"],
                    },
                    "correct_answer": row["correcta"],
                    "justification": row["justificacion"],
                }
            )

        conn.close()
        return questions


if __name__ == "__main__":
    # Ejemplo de uso
    db = Database()
    print("✓ Base de datos inicializada correctamente")

    # Crear estudiante de prueba
    try:
        student_id = db.create_student("Juan Pérez")
        print(f"✓ Estudiante creado con ID: {student_id}")
    except ValueError as e:
        print(f"! {e}")

    # Ver estadísticas
    stats = db.get_statistics()
    print(f"\n📊 Estadísticas del sistema:")
    print(f"  - Estudiantes: {stats['total_students']}")
    print(f"  - Exámenes: {stats['total_exams']}")
    print(f"  - Calificación promedio: {stats['average_score']}")
