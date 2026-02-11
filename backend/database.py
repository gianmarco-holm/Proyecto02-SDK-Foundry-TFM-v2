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
                group_id TEXT,
                group_order TEXT,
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

        # Migraciones suaves: columnas nuevas
        cursor.execute("PRAGMA table_info(students)")
        student_cols = [row[1] for row in cursor.fetchall()]
        if "group_id" not in student_cols:
            cursor.execute("ALTER TABLE students ADD COLUMN group_id TEXT")
        if "group_order" not in student_cols:
            cursor.execute("ALTER TABLE students ADD COLUMN group_order TEXT")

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

        # Asegurar un mínimo de 15 preguntas por época (primaria)
        try:
            desired_per_epoca = 15
            seed_pool = {
                "antiguo": [
                    ("antiguo", "Incas", 2, "¿Cuál fue la capital del Imperio Inca?", "Cusco", "Lima", "Arequipa", "Trujillo", "A", "Cusco fue la capital del Imperio Inca."),
                    ("antiguo", "Incas", 1, "¿Qué idioma hablaban principalmente los incas?", "Quechua", "Aymara", "Guaraní", "Mapudungun", "A", "El quechua fue la lengua principal."),
                    ("antiguo", "Incas", 2, "¿Cómo se llamó el imperio de los incas?", "Tahuantinsuyo", "Virreinato", "República", "Colonia", "A", "El imperio inca se llamó Tahuantinsuyo."),
                    ("antiguo", "Incas", 2, "¿Qué sistema de nudos usaban para contar?", "Quipus", "Mapas", "Libros", "Cartas", "A", "Los quipus servían para registrar números."),
                    ("antiguo", "Incas", 2, "¿Cómo se llamaba la red de caminos inca?", "Qhapaq Ñan", "Camino Real", "Ruta del Sol", "Ruta Inca", "A", "El Qhapaq Ñan conectaba el imperio."),
                    ("antiguo", "Incas", 2, "¿Qué famosa ciudadela inca está en Cusco?", "Machu Picchu", "Chan Chan", "Caral", "Nazca", "A", "Machu Picchu es una ciudadela inca."),
                    ("antiguo", "Incas", 1, "¿Cómo se llamaba el dios del sol inca?", "Inti", "Pachamama", "Viracocha", "Illapa", "A", "Inti era el dios del sol."),
                    ("antiguo", "Incas", 3, "¿Quién era el gobernante del imperio?", "Sapa Inca", "Virrey", "Presidente", "Alcalde", "A", "El Sapa Inca era el gobernante."),
                    ("antiguo", "Incas", 3, "¿Cómo se llamaba el grupo familiar en los Andes?", "Ayllu", "Cabildo", "Virreinato", "República", "A", "El ayllu era la unidad familiar."),
                    ("antiguo", "Incas", 3, "¿Cómo se llamaban los mensajeros incas?", "Chasquis", "Virreyes", "Capitanes", "Cronistas", "A", "Los chasquis llevaban mensajes."),
                    ("antiguo", "Culturas", 4, "¿Cuál es una de las ciudades más antiguas de América en Perú?", "Caral", "Cusco", "Lima", "Piura", "A", "Caral es una de las ciudades más antiguas."),
                    ("antiguo", "Culturas", 4, "¿Qué cultura es famosa por sus cabezas clavas?", "Chavín", "Nazca", "Mochica", "Wari", "A", "Chavín dejó esculturas de cabezas clavas."),
                    ("antiguo", "Culturas", 3, "¿Qué cultura hizo las Líneas de Nazca?", "Nazca", "Mochica", "Inca", "Wari", "A", "Las Líneas de Nazca fueron hechas por esa cultura."),
                    ("antiguo", "Culturas", 3, "¿Qué cultura destacó por su cerámica?", "Mochica", "Chavín", "Inca", "Paracas", "A", "Los mochicas son conocidos por su cerámica."),
                    ("antiguo", "Incas", 3, "¿Cómo se llama la agricultura en terrazas?", "Andenes", "Canales", "Puentes", "Ríos", "A", "Los andenes ayudaban a cultivar en los cerros."),
                ],
                "virreinal": [
                    ("virreinal", "Virreinato", 1, "¿Cuál fue la capital del Virreinato del Perú?", "Lima", "Cusco", "Arequipa", "Puno", "A", "Lima fue la capital del Virreinato."),
                    ("virreinal", "Virreinato", 2, "¿Cómo se llamaba el representante del rey?", "Virrey", "Presidente", "Sapa Inca", "Alcalde", "A", "El virrey gobernaba en nombre del rey."),
                    ("virreinal", "Virreinato", 3, "¿Qué era la Real Audiencia?", "Un tribunal", "Un mercado", "Un ejército", "Un puerto", "A", "La Audiencia era un tribunal de justicia."),
                    ("virreinal", "Virreinato", 3, "¿Cómo se llamaba el gobierno local en la ciudad?", "Cabildo", "Ayllu", "Congreso", "Ministerio", "A", "El cabildo era el gobierno municipal."),
                    ("virreinal", "Economia", 3, "¿Cómo se llamó el sistema de trabajo obligatorio indígena?", "Mita", "Voto", "Mitin", "Ruta", "A", "La mita fue trabajo obligatorio."),
                    ("virreinal", "Economia", 2, "¿Qué metal se extraía mucho en la colonia?", "Plata", "Oro", "Cobre", "Hierro", "A", "La plata fue muy importante."),
                    ("virreinal", "Religion", 1, "¿Qué religión se difundió en el Virreinato?", "Católica", "Budista", "Hindú", "Musulmana", "A", "La religión católica fue la principal."),
                    ("virreinal", "Sociedad", 2, "¿Cómo se llamaban los hijos de españoles nacidos en América?", "Criollos", "Incas", "Virreyes", "Ayllus", "A", "Los criollos eran españoles nacidos en América."),
                    ("virreinal", "Sociedad", 2, "¿Cómo se llamaba la mezcla de culturas?", "Mestizaje", "Reinado", "Virreinato", "Ayllu", "A", "La mezcla se llama mestizaje."),
                    ("virreinal", "Economia", 2, "¿Cuál fue el puerto principal del Virreinato?", "Callao", "Paita", "Mollendo", "Ilo", "A", "El Callao fue el puerto principal."),
                    ("virreinal", "Cultura", 4, "¿Cuál fue la primera universidad de América?", "San Marcos", "San Antonio", "San Pedro", "San Juan", "A", "San Marcos es la universidad más antigua."),
                    ("virreinal", "Economia", 3, "¿Qué producto se cultivaba en las haciendas?", "Caña de azúcar", "Trigo", "Soja", "Café", "A", "La caña de azúcar fue importante."),
                    ("virreinal", "Religion", 2, "¿Quiénes enseñaban la religión a los indígenas?", "Misioneros", "Soldados", "Mercaderes", "Ministros", "A", "Los misioneros enseñaban la religión."),
                    ("virreinal", "Idioma", 1, "¿Qué idioma se impuso como principal?", "Español", "Quechua", "Aymara", "Guaraní", "A", "El español fue el idioma principal."),
                    ("virreinal", "Economia", 2, "¿Cómo llegaban productos desde España?", "Barcos", "Trenes", "Aviones", "Bicicletas", "A", "Los barcos traían productos."),
                ],
                "republicano": [
                    ("republicano", "Independencia", 1, "¿En qué fecha se celebra la independencia del Perú?", "28 de julio", "7 de junio", "9 de diciembre", "1 de mayo", "A", "Se celebra el 28 de julio."),
                    ("republicano", "Independencia", 2, "¿Quién proclamó la independencia en Lima?", "José de San Martín", "Simón Bolívar", "Miguel Grau", "Ramón Castilla", "A", "San Martín proclamó la independencia."),
                    ("republicano", "Independencia", 2, "¿Qué batalla selló la independencia del Perú?", "Ayacucho", "Junín", "Arica", "Miraflores", "A", "Ayacucho selló la independencia."),
                    ("republicano", "Independencia", 3, "¿Qué libertador ayudó a terminar la independencia?", "Simón Bolívar", "Francisco Pizarro", "Atahualpa", "Virrey Abascal", "A", "Bolívar apoyó la independencia."),
                    ("republicano", "Simbolos", 1, "¿De qué colores es la bandera del Perú?", "Rojo y blanco", "Azul y blanco", "Verde y blanco", "Amarillo y rojo", "A", "La bandera es roja y blanca."),
                    ("republicano", "Simbolos", 2, "¿Cómo se llama la canción patria del Perú?", "Himno Nacional", "Marcha real", "Canción del inca", "Himno del sol", "A", "La canción patria es el Himno Nacional."),
                    ("republicano", "Historia", 3, "¿Quién fue Miguel Grau?", "Un héroe naval", "Un virrey", "Un inca", "Un rey", "A", "Miguel Grau es héroe naval del Perú."),
                    ("republicano", "Historia", 3, "¿Con qué país fue la Guerra del Pacífico?", "Chile", "Brasil", "Ecuador", "Argentina", "A", "La Guerra del Pacífico fue contra Chile."),
                    ("republicano", "Republica", 2, "¿Qué es una república?", "Un país con autoridades elegidas", "Un reino con rey", "Un imperio inca", "Un virreinato", "A", "En una república se eligen autoridades."),
                    ("republicano", "Geografia", 1, "¿Cuál es la capital del Perú?", "Lima", "Cusco", "Arequipa", "Piura", "A", "La capital del Perú es Lima."),
                    ("republicano", "Simbolos", 3, "¿Qué animal aparece en el escudo del Perú?", "Vicuña", "Llama", "Cóndor", "Jaguar", "A", "La vicuña aparece en el escudo."),
                    ("republicano", "Economia", 3, "¿Qué recurso dio riqueza al Perú en el siglo XIX?", "Guano", "Petróleo", "Oro", "Café", "A", "El guano fue muy importante."),
                    ("republicano", "Historia", 4, "¿Qué presidente abolió la esclavitud en el Perú?", "Ramón Castilla", "José de la Riva Agüero", "José de San Martín", "Miguel Grau", "A", "Ramón Castilla abolió la esclavitud."),
                    ("republicano", "Fiestas", 1, "¿Cómo se llaman las fiestas de julio?", "Fiestas Patrias", "Carnavales", "Fiesta del Sol", "Semana Santa", "A", "En julio se celebran las Fiestas Patrias."),
                    ("republicano", "Republica", 3, "¿Qué institución hace las leyes en el Perú?", "Congreso", "Ayllu", "Virreinato", "Cabildo", "A", "El Congreso crea las leyes."),
                ],
            }

            cursor.execute("SELECT epoca, pregunta FROM questions")
            existing = {(row[0], row[1]) for row in cursor.fetchall()}

            cursor.execute(
                "SELECT epoca, COUNT(*) FROM questions GROUP BY epoca"
            )
            counts = {row[0]: row[1] for row in cursor.fetchall()}

            for epoca, pool in seed_pool.items():
                current = counts.get(epoca, 0)
                if current >= desired_per_epoca:
                    continue
                for q in pool:
                    if (q[0], q[3]) in existing:
                        continue
                    cursor.execute(
                        """
                        INSERT INTO questions (epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, correcta, justificacion)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        q,
                    )
                    existing.add((q[0], q[3]))
                    current += 1
                    if current >= desired_per_epoca:
                        break
        except Exception:
            pass

        conn.commit()
        conn.close()

    def create_student(
        self, name: str, group_id: Optional[str] = None, group_order: Optional[str] = None
    ) -> int:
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
        cursor.execute("SELECT id, group_id, group_order FROM students WHERE name = ?", (name,))
        result = cursor.fetchone()
        
        if result:
            # Si existe y se proporcionan datos de grupo, actualizar
            if group_id or group_order:
                cursor.execute(
                    """
                    UPDATE students
                    SET group_id = COALESCE(?, group_id),
                        group_order = COALESCE(?, group_order)
                    WHERE id = ?
                    """,
                    (group_id, group_order, result[0]),
                )
                conn.commit()
            conn.close()
            return result[0]  # Retornar ID existente
        
        try:
            cursor.execute(
                "INSERT INTO students (name, group_id, group_order) VALUES (?, ?, ?)",
                (name, group_id, group_order),
            )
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

    def update_exam(
        self,
        exam_id: int,
        total_questions: int,
        correct_answers: int,
        score: float,
        responses: list,
        exam_mode: Optional[str] = None,
    ) -> None:
        """Actualiza un examen existente con resultados finales."""
        conn = self.get_connection()
        cursor = conn.cursor()

        if exam_mode:
            cursor.execute(
                """
                UPDATE exams
                SET exam_mode = ?, total_questions = ?, correct_answers = ?, score = ?, responses = ?
                WHERE id = ?
                """,
                (
                    exam_mode,
                    total_questions,
                    correct_answers,
                    score,
                    json.dumps(responses),
                    exam_id,
                ),
            )
        else:
            cursor.execute(
                """
                UPDATE exams
                SET total_questions = ?, correct_answers = ?, score = ?, responses = ?
                WHERE id = ?
                """,
                (
                    total_questions,
                    correct_answers,
                    score,
                    json.dumps(responses),
                    exam_id,
                ),
            )

        conn.commit()
        conn.close()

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
        self, dificultad: int, limit: Optional[int] = None, epoca: str = None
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

        if limit is None:
            try:
                from .exam_config import get_total_questions
            except ImportError:
                from exam_config import get_total_questions

            limit = get_total_questions()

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
