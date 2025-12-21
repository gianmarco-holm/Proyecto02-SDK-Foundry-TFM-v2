"""
__init__.py - Módulo backend del TFM
"""

__version__ = "1.0.0"
__author__ = "Trabajo Final de Máster"
__description__ = "Sistema de Aprendizaje Adaptativo Inclusivo para Historia del Perú"

from .database import Database
from .ai_tutor import AdaptiveAITutor, TraditionalExamGenerator
from .prompts import SYSTEM_PROMPT, ENCOURAGEMENT_PHRASES

__all__ = [
    'Database',
    'AdaptiveAITutor',
    'TraditionalExamGenerator',
    'SYSTEM_PROMPT',
    'ENCOURAGEMENT_PHRASES'
]
