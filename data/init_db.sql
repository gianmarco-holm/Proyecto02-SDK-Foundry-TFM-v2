-- init_db.sql - Script de inicialización de la base de datos
-- Crea las tablas necesarias para el Sistema de Aprendizaje Adaptativo

-- Tabla de estudiantes
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de exámenes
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
);

-- Tabla de respuestas detalladas
CREATE TABLE IF NOT EXISTS answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_id INTEGER NOT NULL,
    question_number INTEGER NOT NULL,
    question_text TEXT NOT NULL,
    student_answer TEXT NOT NULL,
    correct_answer TEXT NOT NULL,
    is_correct INTEGER NOT NULL,
    difficulty_level INTEGER,
    feedback TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(exam_id) REFERENCES exams(id)
);

-- Índices para mejorar rendimiento
CREATE INDEX IF NOT EXISTS idx_students_name ON students(name);
CREATE INDEX IF NOT EXISTS idx_exams_student_id ON exams(student_id);
CREATE INDEX IF NOT EXISTS idx_exams_date ON exams(exam_date);
CREATE INDEX IF NOT EXISTS idx_answers_exam_id ON answers(exam_id);

-- ============================================================================
-- BASE DE DATOS DE PREGUNTAS (RAG LIGHT - Controladas para TFM)
-- Permite comparación científica entre examen tradicional vs adaptativo
-- Contenido: Historia del Perú para primaria (Incas, Conquista, Independencia)
-- ============================================================================

CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tema TEXT NOT NULL,
    dificultad INTEGER NOT NULL CHECK(dificultad BETWEEN 1 AND 10),
    pregunta TEXT NOT NULL,
    opcion_a TEXT NOT NULL,
    opcion_b TEXT NOT NULL,
    opcion_c TEXT NOT NULL,
    opcion_d TEXT NOT NULL,
    correcta TEXT NOT NULL CHECK(correcta IN ('A', 'B', 'C', 'D')),
    justificacion TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_questions_dificultad ON questions(dificultad);
CREATE INDEX IF NOT EXISTS idx_questions_tema ON questions(tema);

-- ============================================================================
-- INSERTAR 20+ PREGUNTAS CONTROLADAS DE HISTORIA DEL PERÚ
-- ============================================================================

-- NIVEL FÁCIL (Dificultad 1-3)
INSERT OR IGNORE INTO questions (tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, correcta, justificacion) VALUES
('Incas', 1, '¿En qué país vivieron los incas?', 'Perú', 'Chile', 'Colombia', 'Argentina', 'A', 'Los incas fue una civilización que se desarrolló en el territorio que hoy es Perú.'),
('Incas', 2, '¿Cuál fue la capital del imperio inca?', 'Lima', 'Cusco', 'Arequipa', 'Trujillo', 'B', 'Cusco fue la capital del imperio inca, ubicada en las montañas de Perú.'),
('Incas', 2, '¿Cuál es el nombre del emperador inca más famoso?', 'Atahualpa', 'Pachacútec', 'Tupac Amaru', 'Huayna Cápac', 'B', 'Pachacútec fue un gran emperador que expandió el imperio inca.'),
('Conquista', 1, '¿De qué país vinieron los conquistadores?', 'España', 'Portugal', 'Italia', 'Francia', 'A', 'Los conquistadores españoles llegaron a América y Perú en el siglo XVI.'),
('Conquista', 2, '¿Cuál fue el año en que comenzó la conquista de Perú?', '1400', '1532', '1821', '1750', 'B', 'En 1532 los españoles bajo Pizarro comenzaron la conquista del Perú.'),
('Conquista', 2, '¿Quién fue el principal conquistador de Perú?', 'Cristóbal Colón', 'Francisco Pizarro', 'Hernán Cortés', 'Diego de Almagro', 'B', 'Francisco Pizarro fue quien encabezó la conquista del imperio inca.'),
('Independencia', 1, '¿En qué siglo se independizó Perú de España?', 'Siglo XVI', 'Siglo XVII', 'Siglo XVIII', 'Siglo XIX', 'D', 'Perú se independizó de España en el siglo XIX, en 1821.'),
('Independencia', 2, '¿En qué año se declaró la independencia de Perú?', '1821', '1810', '1880', '1900', 'A', 'Perú declaró su independencia el 28 de julio de 1821.'),
('Incas', 3, '¿Cuál era la función principal del emperador inca llamado Sapa Inca?', 'Comerciante', 'Sacerdote', 'Gobernante supremo', 'Guerrero común', 'C', 'El Sapa Inca era el gobernante supremo y tenía poder absoluto sobre todo el imperio.'),

-- NIVEL MEDIO (Dificultad 4-6)
('Incas', 4, '¿Cuál fue la red de caminos que conectaba el imperio inca?', 'Ruta de la Seda', 'Camino Real', 'Sistema de Quipus', 'Red Inca', 'B', 'El Camino Real (o Qhapaq Ñan) fue la red de caminos que conectaba el vasto imperio inca.'),
('Incas', 4, '¿Qué sistema de escritura utilizaban los incas?', 'Alfabeto latino', 'Jeroglíficos', 'Quipus', 'Símbolos mayas', 'C', 'Los quipus eran nudos en cuerdas que utilizaban los incas para registrar información.'),
('Incas', 5, '¿Cuál era la principal religión de los incas?', 'Cristianismo', 'Islamismo', 'Adoración del sol (Inti)', 'Budismo', 'C', 'Los incas adoraban al sol, llamado Inti, como su dios principal.'),
('Conquista', 4, '¿Cuál fue una de las principales razones por la que los conquistadores ganaron a los incas?', 'Tenían mejores armas', 'Había división en el imperio inca', 'Tenían caballos', 'Todas las anteriores', 'D', 'La combinación de armas superiores, conflictos internos y enfermedades ayudó a los conquistadores.'),
('Conquista', 5, '¿Qué enfermedad europea fue devastadora para los incas?', 'Gripe común', 'Viruela', 'Tuberculosis', 'Cólera', 'B', 'La viruela y otras enfermedades europeas mataron a millones de indígenas americanos.'),
('Independencia', 4, '¿Cuál fue uno de los líderes principales de la independencia peruana?', 'Tupac Amaru II', 'José de San Martín', 'Miguel Grau', 'Ramón Castilla', 'B', 'José de San Martín fue un militar clave que liberó al Perú de la dominación española.'),
('Independencia', 5, '¿Durante qué período estuvo Perú bajo el dominio español?', '200 años', '250 años', '300 años', '150 años', 'C', 'El Perú estuvo bajo dominio español aproximadamente 300 años (1532-1821).'),
('Incas', 6, '¿Cuál era el tributo principal que los pueblos sometidos debían pagar al imperio inca?', 'Oro puro', 'Trabajo y servicio militar', 'Alimentos y telas', 'Esclavos', 'B', 'El sistema de tributos incas se basaba en el trabajo obligatorio llamado Mita.'),

-- NIVEL DIFÍCIL (Dificultad 7-10)
('Incas', 7, '¿Cuál fue la Guerra de Sucesión Inca que debilitó el imperio antes de la conquista?', 'Entre Huayna Cápac y Pachacútec', 'Entre Atahualpa y Huáscar', 'Entre Tupac Amaru y Huanca Cápac', 'Entre Manco Inca y Francisco Pizarro', 'B', 'La guerra civil entre los hermanos Atahualpa y Huáscar debilitó gravemente al imperio inca.'),
('Incas', 8, '¿Qué provincia inca fue la más grande territorialmente?', 'Chinchaysuyu', 'Antisuyu', 'Collasuyu', 'Kuntisuyu', 'A', 'Chinchaysuyu era la provincia más grande del imperio inca, ubicada al norte.'),
('Conquista', 7, '¿Cuál fue el principal conflicto entre Francisco Pizarro y Diego de Almagro?', 'Disputa por el oro conquistado', 'División territorial del Perú', 'Rivalidad personal', 'Todas las anteriores', 'D', 'Pizarro y Almagro tuvieron conflictos por el control territorial y los recursos del Perú.'),
('Independencia', 6, '¿Qué movimiento indígena ocurrió antes de la independencia formal en 1821?', 'Rebelión de Tupac Amaru II', 'Guerra de los Tres Años', 'Batalla de Ayacucho', 'Revolución de Pumacahua', 'A', 'Tupac Amaru II lideró una rebelión indígena en 1780-1781 contra el dominio español.'),
('Historia general', 8, '¿En qué período el Perú experimentó mayor estabilidad política después de la independencia?', 'República Aristocrática', 'Período de Guano', 'Era de Castilla', 'Siglo XX temprano', 'C', 'El período bajo Ramón Castilla (1844-1862) brindó mayor estabilidad política y económica.'),
('Incas', 9, '¿Cuál era la elite gobernante inca compuesta principalmente por?', 'Comerciantes ricos', 'Familia real y nobleza', 'Sacerdotes solamente', 'Guerreros elegidos', 'B', 'La nobleza inca (Orejones) estaba compuesta principalmente por la familia real y sus parientes.');
