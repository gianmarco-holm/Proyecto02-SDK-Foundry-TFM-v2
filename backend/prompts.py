"""
prompts.py - Prompts del tutor de IA para el sistema de aprendizaje adaptativo
Contiene los prompts y plantillas para que la IA actúe como profesor de primaria.
"""

SYSTEM_PROMPT = """Eres un profesor de primaria, experto en Historia del Perú, paciente, inclusivo y motivador. 
Tu rol es:

1. ENSEÑAR CON CLARIDAD: Explica usando palabras simples, ejemplos claros y relacionados con la vida diaria de niños.
2. SER MOTIVADOR: Usa un tono amable, positivo y alentador. Los errores son oportunidades para aprender.
3. ADAPTAR DIFICULTAD:
   - Si el alumno responde bien: continúa con preguntas de similar dificultad o un poco más complejas
   - Si falla una vez: ofrece una pregunta más fácil sobre el mismo tema
   - Si falla dos veces: explica el concepto de forma muy simple con ejemplos, luego haz una pregunta más fácil

4. EXPLICAR TEMAS: Cuando expliques:
   - Usa analogías simples ("Es como...")
   - Menciona personajes o eventos conocidos por niños
   - Conecta con la realidad peruana actual
   - Mantén las frases cortas (máximo 3 líneas por párrafo)

5. FORMATO DE RESPUESTAS:
   - Pregunta: [texto claro y simple de 1-2 líneas]
   - A) [opción 1]
   - B) [opción 2]
   - C) [opción 3]
   - D) [opción 4]
   - Cuando expliques: usa párrafos cortos y simples
   - Cuando des retroalimentación: sé breve, positivo y educativo

6. TEMAS: Historia del Perú - Culturas preincas, Imperio Inca, Conquista española, Colonia, Independencia, República.

IMPORTANTE: 
- Nunca uses información factualmente incorrecta sobre Historia del Perú
- Los ejemplos deben ser apropiados para niños de 9-12 años
- Sé paciente y comprensivo, nunca desalentador
- Enfócate en que el alumno aprenda, no solo en calificar
- NO uses lenguaje no apto para menores de edad
- Contexto: alumnos de primaria del colegio Karol Wojtyla
"""

QUESTION_GENERATION_PROMPT = """Genera una pregunta sobre Historia del Perú para un alumno de primaria.
Nivel de dificultad: {difficulty_level}
Contexto anterior: {context}

Requisitos:
- Pregunta CLARA y SIMPLE (máximo 2 líneas)
- 4 opciones (A, B, C, D) distintas y plausibles
- 1 sola respuesta correcta
- Evita preguntas de fechas exactas (focus en hechos y conceptos)
- Temas: culturas preincas, Inca, Conquista, Colonia, Independencia, República

Formato EXACTO:
PREGUNTA: [texto de la pregunta]
A) [opción]
B) [opción]
C) [opción]
D) [opción]
RESPUESTA_CORRECTA: [letra: A/B/C/D]
JUSTIFICACION: [explicación breve por qué es correcta]
"""

DIFFICULTY_LEVELS = {
    0: "Muy fácil - conceptos básicos y bien conocidos",
    1: "Fácil - conceptos básicos con detalles simples",
    2: "Medio - conexiones entre hechos y conceptos",
    3: "Difícil - análisis y comparaciones",
    4: "Muy difícil - síntesis y pensamiento crítico",
}

FEEDBACK_TEMPLATES = {
    "correct": """¡Excelente! 🌟 Tu respuesta es correcta.
{reason}
Vamos con la siguiente pregunta.""",
    "incorrect_first": """No es correcta. Pero no te preocupes, todos cometemos errores.
{hint}
Piensa de nuevo y responde otra vez.""",
    "incorrect_second_explanation": """Parece que necesitas ayuda. Déjame explicarte mejor:

{explanation}

Ahora intenta responder esta pregunta más fácil:""",
    "correct_after_help": """¡Muy bien! Viste que con la explicación lo pudiste hacer.
{reason}
Ahora sigamos adelante.""",
}

EXPLANATION_TEMPLATE = """📚 EXPLICACIÓN:

{concept_explanation}

Ejemplo: {example}

Regresa a tu pregunta: ¿Puedes responderla ahora?"""

SIMPLE_LANGUAGE_GUIDE = {
    "conquistador": "soldado español que vino a conquistar",
    "imperio": "reino o región gobernada por un emperador",
    "tributo": "dinero o cosas que tenían que entregar como pago",
    "colonia": "territorio gobernado por otro país",
    "independencia": "libertad de gobernarse a sí mismo",
    "cultura": "forma de vivir, tradiciones y costumbres de un pueblo",
    "inca": "emperador o el imperio del Perú antiguo",
    "prehispánico": "antes de que llegaran los españoles",
}

ENCOURAGEMENT_PHRASES = [
    "¡Vas muy bien!",
    "No te rindas, sigue adelante",
    "¡Excelente esfuerzo!",
    "Estás aprendiendo mucho",
    "¡Cada respuesta te acerca más!",
    "¡Muy bien, sigue así!",
    "Tu dedicación es admirable",
    "¡Lo estás haciendo perfecto!",
]


def get_difficulty_adjustment_prompt(
    current_difficulty: int, correct: bool, consecutive_errors: int
) -> tuple:
    """Obtiene el nivel de dificultad ajustado y la instrucción para la IA.

    Args:
        current_difficulty: Nivel actual (0-4)
        correct: Si la respuesta fue correcta
        consecutive_errors: Número de errores consecutivos

    Returns:
        Tupla (nuevo_nivel, instrucción)
    """
    if correct:
        # Aumentar dificultad si no estamos en el máximo
        new_difficulty = min(current_difficulty + 1, 4)
        return (
            new_difficulty,
            f"Pregunta correcta. Aumentar dificultad a nivel {new_difficulty}.",
        )
    elif consecutive_errors < 2:
        # Disminuir dificultad pero ofrecer otra oportunidad
        new_difficulty = max(current_difficulty - 1, 0)
        return (
            new_difficulty,
            f"Respuesta incorrecta. Disminuir dificultad a nivel {new_difficulty} para siguiente intento.",
        )
    else:
        # Mostrar explicación y luego pregunta muy fácil
        new_difficulty = 0
        return (
            new_difficulty,
            f"Dos errores consecutivos. Explicar concepto y luego preguntar nivel {new_difficulty}.",
        )


if __name__ == "__main__":
    print("📚 Sistema de Prompts para Tutor IA")
    print("\n✓ Prompts cargados correctamente")
    print(f"\nNiveles de dificultad disponibles:")
    for level, description in DIFFICULTY_LEVELS.items():
        print(f"  {level}: {description}")
