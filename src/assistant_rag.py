# assistant_rag.py - Agente Tutor TFM
from typing import Dict, Any, Optional
from rag_system import TFM_KnowledgeBase


class AgenteTutorTFM:
    """Agente Tutor para el TFM: lógica adaptativa, refuerzos y preguntas."""

    def __init__(self):
        self.system_prompt = (
            "Eres un Tutor de Historia del Perú, experto, paciente e inclusivo. "
            "Tu público son niños de primaria. Explica con claridad y ofrece refuerzos si el alumno falla repetidamente."
        )
        self.kb = TFM_KnowledgeBase()

    def procesar_respuesta(self, user_state: Dict[str, Any], respuesta_alumno: Optional[str]) -> Dict[str, Any]:
        """Procesa una respuesta del alumno y devuelve el nuevo estado y la salida para front-end.

        user_state: diccionario con claves: tema_actual, dificultad_actual, errores_consecutivos, modo, pregunta_actual (puede ser None)
        respuesta_alumno: texto con la respuesta que envía el alumno (puede ser None para iniciar)
        """
        modo = user_state.get('modo', 'adaptativo')
        tema = user_state.get('tema_actual', 'Incas')
        dificultad = int(user_state.get('dificultad_actual', 5))

        # Si no hay pregunta actual, entregar la primera pregunta según modo
        if not user_state.get('pregunta_actual'):
            pregunta = self.kb.get_pregunta(tema, dificultad, modo_adaptativo=(modo == 'adaptativo'))
            if pregunta is None:
                output = {'tipo': 'error', 'texto': 'No hay preguntas para este tema.', 'url_imagen': None}
                return {'nuevo_estado': user_state, 'output_frontend': output}

            user_state['pregunta_actual'] = pregunta
            output = {'tipo': 'pregunta', 'texto': pregunta.get('pregunta'), 'url_imagen': None}
            return {'nuevo_estado': user_state, 'output_frontend': output}

        # Si viene una respuesta, evaluar
        if respuesta_alumno is None:
            # No hay respuesta enviada, replicar la pregunta actual
            pregunta = user_state.get('pregunta_actual')
            output = {'tipo': 'pregunta', 'texto': pregunta.get('pregunta'), 'url_imagen': None}
            return {'nuevo_estado': user_state, 'output_frontend': output}

        # Evaluación básica: comparación de strings (case-insensitive)
        pregunta_actual = user_state.get('pregunta_actual')
        correcta = str(pregunta_actual.get('respuesta_correcta', '')).strip().lower()
        respuesta_norm = str(respuesta_alumno).strip().lower()

        acierto = (respuesta_norm == correcta)

        if acierto:
            # subir dificultad
            user_state['dificultad_actual'] = min(10, dificultad + 1)
            user_state['errores_consecutivos'] = 0
        else:
            user_state['dificultad_actual'] = max(1, dificultad - 1)
            user_state['errores_consecutivos'] = int(user_state.get('errores_consecutivos', 0)) + 1

        # Si hay demasiados errores consecutivos, ofrecer refuerzo
        if int(user_state.get('errores_consecutivos', 0)) >= 2:
            recurso = self.kb.get_refuerzo(tema)
            user_state['errores_consecutivos'] = 0
            # Pregunta_actual se mantiene para reintento o se puede cambiar
            output = {
                'tipo': 'refuerzo',
                'texto': recurso.get('texto_simplificado') if recurso else 'Recurso de refuerzo no disponible.',
                'url_imagen': recurso.get('url_imagen') if recurso else None
            }
            return {'nuevo_estado': user_state, 'output_frontend': output}

        # Si no hay refuerzo, obtener nueva pregunta según nueva dificultad
        nueva_dificultad = int(user_state.get('dificultad_actual', dificultad))
        nueva_pregunta = self.kb.get_pregunta(tema, nueva_dificultad, modo_adaptativo=(modo == 'adaptativo'))
        if nueva_pregunta is None:
            output = {'tipo': 'error', 'texto': 'No hay más preguntas disponibles.', 'url_imagen': None}
            return {'nuevo_estado': user_state, 'output_frontend': output}

        user_state['pregunta_actual'] = nueva_pregunta
        output = {'tipo': 'pregunta', 'texto': nueva_pregunta.get('pregunta'), 'url_imagen': None}
        return {'nuevo_estado': user_state, 'output_frontend': output}
