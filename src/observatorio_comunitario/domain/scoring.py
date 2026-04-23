from __future__ import annotations

from dataclasses import dataclass

from observatorio_comunitario.domain.models import Demanda


@dataclass(frozen=True, slots=True)
class PriorityScore:
    value: float
    band: str


def _clamp_metric(value: int) -> int:
    if not 1 <= value <= 5:
        raise ValueError("As metricas devem variar entre 1 e 5.")
    return value


def calculate_priority(demanda: Demanda) -> PriorityScore:
    impacto = _clamp_metric(demanda.impacto)
    urgencia = _clamp_metric(demanda.urgencia)
    viabilidade = _clamp_metric(demanda.viabilidade)

    weighted_value = (impacto * 0.45) + (urgencia * 0.4) + (viabilidade * 0.15)

    if weighted_value >= 4.3:
        band = "critica"
    elif weighted_value >= 3.5:
        band = "alta"
    elif weighted_value >= 2.5:
        band = "media"
    else:
        band = "baixa"

    return PriorityScore(value=round(weighted_value, 2), band=band)

