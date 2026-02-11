"""
exam_config.py - Configuración centralizada del examen.
"""

import os


def get_total_questions() -> int:
    """Obtiene el total de preguntas del examen desde entorno."""
    raw = os.getenv("EXAM_TOTAL_QUESTIONS", "").strip()
    try:
        value = int(raw)
    except ValueError:
        value = 10
    if value <= 0:
        return 10
    return value
