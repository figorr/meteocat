from __future__ import annotations

from datetime import datetime
import logging
from typing import Any

from .const import CONDITION_MAPPING
from .helpers import is_night

_LOGGER = logging.getLogger(__name__)


def _normalize_statcel_codes(codi_estatcel: Any) -> list[int]:
    """Devuelve una lista de códigos estatCel numéricos."""
    if codi_estatcel is None:
        return []

    if isinstance(codi_estatcel, (int, float)) and not isinstance(codi_estatcel, bool):
        values = [codi_estatcel]
    elif isinstance(codi_estatcel, (list, tuple, set)):
        values = list(codi_estatcel)
    else:
        values = [codi_estatcel]

    codes: list[int] = []
    for value in values:
        if value is None or isinstance(value, bool):
            continue
        try:
            codes.append(int(value))
            continue
        except (TypeError, ValueError):
            pass
        text = str(value).strip()
        if text.lstrip("+-").isdigit():
            codes.append(int(text))
    return codes


def get_condition_from_statcel(
    codi_estatcel: Any,
    current_time: datetime,
    location,
    is_hourly: bool = True,
) -> dict:
    """
    Convierte el código 'estatCel' en condición de Home Assistant.

    :param codi_estatcel: Código o lista de códigos del estado del cielo.
    :param current_time: Fecha y hora actual (datetime).
    :param location: Ubicación para calcular si es de noche.
    :param is_hourly: Indica si los datos son de predicción horaria (True) o diaria (False).
    :return: Diccionario con la condición y el icono.
    """
    _LOGGER.debug(
        "Entrando en get_condition_from_statcel con codi_estatcel: %s, is_hourly: %s",
        codi_estatcel,
        is_hourly,
    )

    codes = _normalize_statcel_codes(codi_estatcel)
    is_night_flag = is_night(current_time, location)

    for condition, mapped_codes in CONDITION_MAPPING.items():
        if any(code in mapped_codes for code in codes):
            if condition == "sunny" and is_night_flag:
                _LOGGER.debug(
                    "Códigos EstatCel: %s, Es Noche: %s, Condición Devuelta: clear-night",
                    codes,
                    is_night_flag,
                )
                return {"condition": "clear-night", "icon": None}

            _LOGGER.debug(
                "Códigos EstatCel: %s, Es Noche: %s, Condición Devuelta: %s",
                codes,
                is_night_flag,
                condition,
            )
            return {"condition": condition, "icon": None}

    return {"condition": "unknown", "icon": None}
