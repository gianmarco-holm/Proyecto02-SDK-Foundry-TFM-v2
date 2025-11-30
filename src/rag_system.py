"""tfm_knowledgebase.py - Base de conocimiento para el TFM
Contiene preguntas de Historia del Perú y recursos de refuerzo.
"""
import json
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class Pregunta:
    id: str
    tema: str
    pregunta: str
    respuesta_correcta: str
    dificultad: int


class TFM_KnowledgeBase:
    """Base de conocimiento especializada en preguntas de Historia del Perú y recursos de refuerzo."""

    def __init__(self, knowledge_base_path: str = None):
        if knowledge_base_path is None:
            knowledge_base_path = os.path.join(os.path.dirname(__file__), '..', 'knowledge_base')
        self.knowledge_base_path = knowledge_base_path
        self.preguntas: List[Dict[str, Any]] = []
        self.recursos: List[Dict[str, Any]] = []
        self.load_knowledge_base()

    def load_knowledge_base(self):
        try:
            preguntas_path = os.path.join(self.knowledge_base_path, 'preguntas_historia.json')
            recursos_path = os.path.join(self.knowledge_base_path, 'recursos_historia.json')

            if os.path.exists(preguntas_path):
                with open(preguntas_path, 'r', encoding='utf-8') as f:
                    self.preguntas = json.load(f)

            if os.path.exists(recursos_path):
                with open(recursos_path, 'r', encoding='utf-8') as f:
                    self.recursos = json.load(f)

            total = len(self.preguntas) + len(self.recursos)
            print(f"✅ Base de conocimiento cargada: {total} elementos ({len(self.preguntas)} preguntas, {len(self.recursos)} recursos)")
        except Exception as e:
            print(f"❌ Error cargando base de conocimiento TFM: {e}")

    def get_pregunta(self, tema: str, dificultad_actual: int, modo_adaptativo: bool = True, static_index: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """Devuelve una pregunta adecuada según tema y dificultad.

        Si modo_adaptativo=True busca la pregunta cuya dificultad sea la más cercana a dificultad_actual.
        Si modo_adaptativo=False devuelve la pregunta por índice estático (si se proporciona) o la siguiente disponible.
        """
        # Filtrar por tema
        pool = [p for p in self.preguntas if p.get('tema', '').lower() == tema.lower()]
        if not pool:
            # si no hay preguntas para el tema, devolver None
            return None

        if not modo_adaptativo:
            if static_index is not None and 0 <= static_index < len(pool):
                return pool[static_index]
            # si no hay índice, devolver la primera disponible (estático)
            return pool[0]

        # Modo adaptativo: buscar por distancia mínima en dificultad
        best = min(pool, key=lambda q: abs(int(q.get('dificultad', 5)) - int(dificultad_actual)))
        return best

    def get_refuerzo(self, tema: str) -> Optional[Dict[str, Any]]:
        """Devuelve un recurso de refuerzo (texto simplificado + url_imagen) para un tema."""
        for r in self.recursos:
            if r.get('tema', '').lower() == tema.lower():
                return r
        return None