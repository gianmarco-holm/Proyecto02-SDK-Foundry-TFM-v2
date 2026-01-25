"""
ai_config.py - Utilidades de configuración para generación con Azure OpenAI
"""

import os
from typing import Dict, Optional


def _get_optional_float(env_name: str) -> Optional[float]:
    value = os.getenv(env_name)
    if value is None or value == "":
        return None


def _get_optional_int(env_name: str) -> Optional[int]:
    value = os.getenv(env_name)
    if value is None or value == "":
        return None
    try:
        return int(value)
    except ValueError:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def build_generation_params(
    max_tokens: int,
    temperature: Optional[float] = None,
) -> Dict:
    # Permitir overrides globales por entorno
    max_tokens_override = _get_optional_int("AZURE_AI_MAX_TOKENS")
    temperature_override = _get_optional_float("AZURE_AI_TEMPERATURE")

    effective_max_tokens = max_tokens_override if max_tokens_override is not None else max_tokens
    effective_temperature = (
        temperature_override if temperature_override is not None else temperature
    )

    params: Dict = {
        "max_tokens": effective_max_tokens,
    }
    if effective_temperature is not None:
        params["temperature"] = effective_temperature

    top_p = _get_optional_float("AZURE_AI_TOP_P")
    frequency_penalty = _get_optional_float("AZURE_AI_FREQUENCY_PENALTY")
    presence_penalty = _get_optional_float("AZURE_AI_PRESENCE_PENALTY")

    if top_p is not None:
        params["top_p"] = top_p
    if frequency_penalty is not None:
        params["frequency_penalty"] = frequency_penalty
    if presence_penalty is not None:
        params["presence_penalty"] = presence_penalty

    return params
