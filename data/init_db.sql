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
    epoca TEXT NOT NULL,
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
CREATE INDEX IF NOT EXISTS idx_questions_epoca ON questions(epoca);

-- ============================================================================
-- INSERTAR 60 PREGUNTAS CONTROLADAS POR EPOCA (20 POR EPOCA)
-- ============================================================================

INSERT OR IGNORE INTO questions (epoca, tema, dificultad, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, correcta, justificacion) VALUES
-- PERU ANTIGUO (20)
('antiguo', 'Incas', 2, '¿Cuál fue la capital del Imperio Inca?', 'Cusco', 'Lima', 'Arequipa', 'Trujillo', 'A', 'Cusco fue la capital del Imperio Inca.'),
('antiguo', 'Incas', 1, '¿Qué idioma hablaban principalmente los incas?', 'Quechua', 'Aymara', 'Guaraní', 'Mapudungun', 'A', 'El quechua fue la lengua principal.'),
('antiguo', 'Incas', 2, '¿Cómo se llamó el imperio de los incas?', 'Tahuantinsuyo', 'Virreinato', 'República', 'Colonia', 'A', 'El imperio inca se llamó Tahuantinsuyo.'),
('antiguo', 'Incas', 2, '¿Qué sistema de nudos usaban para contar?', 'Quipus', 'Mapas', 'Libros', 'Cartas', 'A', 'Los quipus servían para registrar números.'),
('antiguo', 'Incas', 2, '¿Cómo se llamaba la red de caminos inca?', 'Qhapaq Ñan', 'Camino Real', 'Ruta del Sol', 'Ruta Inca', 'A', 'El Qhapaq Ñan conectaba el imperio.'),
('antiguo', 'Incas', 2, '¿Qué famosa ciudadela inca está en Cusco?', 'Machu Picchu', 'Chan Chan', 'Caral', 'Nazca', 'A', 'Machu Picchu es una ciudadela inca.'),
('antiguo', 'Incas', 1, '¿Cómo se llamaba el dios del sol inca?', 'Inti', 'Pachamama', 'Viracocha', 'Illapa', 'A', 'Inti era el dios del sol.'),
('antiguo', 'Incas', 3, '¿Quién era el gobernante del imperio?', 'Sapa Inca', 'Virrey', 'Presidente', 'Alcalde', 'A', 'El Sapa Inca era el gobernante.'),
('antiguo', 'Incas', 3, '¿Cómo se llamaba el grupo familiar en los Andes?', 'Ayllu', 'Cabildo', 'Virreinato', 'República', 'A', 'El ayllu era la unidad familiar.'),
('antiguo', 'Incas', 3, '¿Cómo se llamaban los mensajeros incas?', 'Chasquis', 'Virreyes', 'Capitanes', 'Cronistas', 'A', 'Los chasquis llevaban mensajes.'),
('antiguo', 'Culturas', 4, '¿Cuál es una de las ciudades más antiguas de América en Perú?', 'Caral', 'Cusco', 'Lima', 'Piura', 'A', 'Caral es una de las ciudades más antiguas.'),
('antiguo', 'Culturas', 4, '¿Qué cultura es famosa por sus cabezas clavas?', 'Chavín', 'Nazca', 'Mochica', 'Wari', 'A', 'Chavín dejó esculturas de cabezas clavas.'),
('antiguo', 'Culturas', 3, '¿Qué cultura hizo las Líneas de Nazca?', 'Nazca', 'Mochica', 'Inca', 'Wari', 'A', 'Las Líneas de Nazca fueron hechas por esa cultura.'),
('antiguo', 'Culturas', 3, '¿Qué cultura destacó por su cerámica?', 'Mochica', 'Chavín', 'Inca', 'Paracas', 'A', 'Los mochicas son conocidos por su cerámica.'),
('antiguo', 'Incas', 3, '¿Cómo se llama la agricultura en terrazas?', 'Andenes', 'Canales', 'Puentes', 'Ríos', 'A', 'Los andenes ayudaban a cultivar en los cerros.'),
('antiguo', 'Incas', 2, '¿Qué animal andino se usaba para cargar?', 'Llama', 'Caballo', 'Vaca', 'Cerdo', 'A', 'La llama era un animal de carga.'),
('antiguo', 'Incas', 2, '¿Qué animal da lana fina en los Andes?', 'Alpaca', 'Perro', 'Gato', 'Conejo', 'A', 'La alpaca da lana muy fina.'),
('antiguo', 'Culturas', 4, '¿Qué cultura se desarrolló cerca del lago Titicaca?', 'Tiahuanaco', 'Nazca', 'Chimú', 'Inca', 'A', 'Tiahuanaco estuvo cerca del Titicaca.'),
('antiguo', 'Culturas', 4, '¿Dónde se desarrolló la cultura Wari?', 'Ayacucho', 'Piura', 'Tacna', 'Iquitos', 'A', 'La cultura Wari se desarrolló en Ayacucho.'),
('antiguo', 'Incas', 2, '¿Qué alimento era muy importante para los incas?', 'Papa', 'Trigo', 'Arroz', 'Maíz dulce', 'A', 'La papa fue base de su alimentación.'),

-- PERU VIRREINAL (20)
('virreinal', 'Virreinato', 1, '¿Cuál fue la capital del Virreinato del Perú?', 'Lima', 'Cusco', 'Arequipa', 'Puno', 'A', 'Lima fue la capital del Virreinato.'),
('virreinal', 'Virreinato', 2, '¿Cómo se llamaba el representante del rey?', 'Virrey', 'Presidente', 'Sapa Inca', 'Alcalde', 'A', 'El virrey gobernaba en nombre del rey.'),
('virreinal', 'Virreinato', 3, '¿Qué era la Real Audiencia?', 'Un tribunal', 'Un mercado', 'Un ejército', 'Un puerto', 'A', 'La Audiencia era un tribunal de justicia.'),
('virreinal', 'Virreinato', 3, '¿Cómo se llamaba el gobierno local en la ciudad?', 'Cabildo', 'Ayllu', 'Congreso', 'Ministerio', 'A', 'El cabildo era el gobierno municipal.'),
('virreinal', 'Economia', 3, '¿Cómo se llamó el sistema de trabajo obligatorio indígena?', 'Mita', 'Voto', 'Mitin', 'Ruta', 'A', 'La mita fue trabajo obligatorio.'),
('virreinal', 'Economia', 2, '¿Qué metal se extraía mucho en la colonia?', 'Plata', 'Oro', 'Cobre', 'Hierro', 'A', 'La plata fue muy importante.'),
('virreinal', 'Religion', 1, '¿Qué religión se difundió en el Virreinato?', 'Católica', 'Budista', 'Hindú', 'Musulmana', 'A', 'La religión católica fue la principal.'),
('virreinal', 'Sociedad', 2, '¿Cómo se llamaban los hijos de españoles nacidos en América?', 'Criollos', 'Incas', 'Virreyes', 'Ayllus', 'A', 'Los criollos eran españoles nacidos en América.'),
('virreinal', 'Sociedad', 2, '¿Cómo se llamaba la mezcla de culturas?', 'Mestizaje', 'Reinado', 'Virreinato', 'Ayllu', 'A', 'La mezcla se llama mestizaje.'),
('virreinal', 'Economia', 2, '¿Cuál fue el puerto principal del Virreinato?', 'Callao', 'Paita', 'Mollendo', 'Ilo', 'A', 'El Callao fue el puerto principal.'),
('virreinal', 'Cultura', 4, '¿Cuál fue la primera universidad de América?', 'San Marcos', 'San Antonio', 'San Pedro', 'San Juan', 'A', 'San Marcos es la universidad más antigua.'),
('virreinal', 'Economia', 3, '¿Qué producto se cultivaba en las haciendas?', 'Caña de azúcar', 'Trigo', 'Soja', 'Café', 'A', 'La caña de azúcar fue importante.'),
('virreinal', 'Religion', 2, '¿Quiénes enseñaban la religión a los indígenas?', 'Misioneros', 'Soldados', 'Mercaderes', 'Ministros', 'A', 'Los misioneros enseñaban la religión.'),
('virreinal', 'Idioma', 1, '¿Qué idioma se impuso como principal?', 'Español', 'Quechua', 'Aymara', 'Guaraní', 'A', 'El español fue el idioma principal.'),
('virreinal', 'Economia', 2, '¿Cómo llegaban productos desde España?', 'Barcos', 'Trenes', 'Aviones', 'Bicicletas', 'A', 'Los barcos traían productos.'),
('virreinal', 'Sociedad', 3, '¿Cómo se llamó a la población indígena?', 'Indígenas', 'Criollos', 'Virreyes', 'Conquistadores', 'A', 'Se les llamaba indígenas.'),
('virreinal', 'Virreinato', 3, '¿Qué era el Virreinato del Perú?', 'Un territorio de España en América', 'Un país independiente', 'Un reino inca', 'Un municipio', 'A', 'Era una colonia española.'),
('virreinal', 'Cultura', 3, '¿Dónde estaba el Palacio del Virrey?', 'Lima', 'Cusco', 'Trujillo', 'Piura', 'A', 'El Palacio del Virrey estaba en Lima.'),
('virreinal', 'Religion', 2, '¿Qué fiesta religiosa era muy importante?', 'Semana Santa', 'Carnaval', 'Halloween', 'Navidad andina', 'A', 'Semana Santa fue una fiesta central.'),
('virreinal', 'Economia', 2, '¿Qué trabajo era común en las minas?', 'Minería', 'Pesca', 'Textiles', 'Turismo', 'A', 'La minería fue clave en el Virreinato.'),

-- PERU REPUBLICANO (20)
('republicano', 'Independencia', 1, '¿En qué fecha se celebra la independencia del Perú?', '28 de julio', '7 de junio', '9 de diciembre', '1 de mayo', 'A', 'Se celebra el 28 de julio.'),
('republicano', 'Independencia', 2, '¿Quién proclamó la independencia en Lima?', 'José de San Martín', 'Simón Bolívar', 'Miguel Grau', 'Ramón Castilla', 'A', 'San Martín proclamó la independencia.'),
('republicano', 'Independencia', 2, '¿Qué batalla selló la independencia del Perú?', 'Ayacucho', 'Junín', 'Arica', 'Miraflores', 'A', 'Ayacucho selló la independencia.'),
('republicano', 'Independencia', 3, '¿Qué libertador ayudó a terminar la independencia?', 'Simón Bolívar', 'Francisco Pizarro', 'Atahualpa', 'Virrey Abascal', 'A', 'Bolívar apoyó la independencia.'),
('republicano', 'Simbolos', 1, '¿De qué colores es la bandera del Perú?', 'Rojo y blanco', 'Azul y blanco', 'Verde y blanco', 'Amarillo y rojo', 'A', 'La bandera es roja y blanca.'),
('republicano', 'Simbolos', 2, '¿Cómo se llama la canción patria del Perú?', 'Himno Nacional', 'Marcha real', 'Canción del inca', 'Himno del sol', 'A', 'La canción patria es el Himno Nacional.'),
('republicano', 'Historia', 3, '¿Quién fue Miguel Grau?', 'Un héroe naval', 'Un virrey', 'Un inca', 'Un rey', 'A', 'Miguel Grau es héroe naval del Perú.'),
('republicano', 'Historia', 3, '¿Con qué país fue la Guerra del Pacífico?', 'Chile', 'Brasil', 'Ecuador', 'Argentina', 'A', 'La Guerra del Pacífico fue contra Chile.'),
('republicano', 'Republica', 2, '¿Qué es una república?', 'Un país con autoridades elegidas', 'Un reino con rey', 'Un imperio inca', 'Un virreinato', 'A', 'En una república se eligen autoridades.'),
('republicano', 'Geografia', 1, '¿Cuál es la capital del Perú?', 'Lima', 'Cusco', 'Arequipa', 'Piura', 'A', 'La capital del Perú es Lima.'),
('republicano', 'Simbolos', 3, '¿Qué animal aparece en el escudo del Perú?', 'Vicuña', 'Llama', 'Cóndor', 'Jaguar', 'A', 'La vicuña aparece en el escudo.'),
('republicano', 'Economia', 3, '¿Qué recurso dio riqueza al Perú en el siglo XIX?', 'Guano', 'Petróleo', 'Oro', 'Café', 'A', 'El guano fue muy importante.'),
('republicano', 'Historia', 4, '¿Qué presidente abolió la esclavitud en el Perú?', 'Ramón Castilla', 'José de la Riva Agüero', 'José de San Martín', 'Miguel Grau', 'A', 'Ramón Castilla abolió la esclavitud.'),
('republicano', 'Fiestas', 1, '¿Cómo se llaman las fiestas de julio?', 'Fiestas Patrias', 'Carnavales', 'Fiesta del Sol', 'Semana Santa', 'A', 'En julio se celebran las Fiestas Patrias.'),
('republicano', 'Republica', 3, '¿Qué institución hace las leyes en el Perú?', 'Congreso', 'Ayllu', 'Virreinato', 'Cabildo', 'A', 'El Congreso crea las leyes.'),
('republicano', 'Republica', 3, '¿Qué significa democracia?', 'Que el pueblo elige', 'Que manda un rey', 'Que manda un virrey', 'Que manda un inca', 'A', 'En democracia el pueblo elige.'),
('republicano', 'Geografia', 3, '¿Qué río atraviesa la ciudad de Lima?', 'Rímac', 'Amazonas', 'Mantaro', 'Titicaca', 'A', 'El río Rímac atraviesa Lima.'),
('republicano', 'Simbolos', 2, '¿Qué símbolo patrio es una canción?', 'Himno Nacional', 'Bandera', 'Escudo', 'Flor', 'A', 'El himno es un símbolo patrio.'),
('republicano', 'Geografia', 2, '¿Cómo se llama la ciudad conocida como la Ciudad Blanca?', 'Arequipa', 'Tacna', 'Piura', 'Puno', 'A', 'Arequipa es la Ciudad Blanca.'),
('republicano', 'Historia', 2, '¿Qué héroe peruano es conocido como el Caballero de los Mares?', 'Miguel Grau', 'José Olaya', 'Francisco Bolognesi', 'Andrés A. Cáceres', 'A', 'Miguel Grau es el Caballero de los Mares.');
