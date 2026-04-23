from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum


class Status(StrEnum):
    NOVA = "nova"
    TRIAGEM = "triagem"
    EM_ANDAMENTO = "em_andamento"
    CONCLUIDA = "concluida"


@dataclass(slots=True, kw_only=True)
class Demanda:
    titulo: str
    descricao: str
    categoria: str
    bairro: str
    publico_afetado: str
    impacto: int
    urgencia: int
    viabilidade: int
    status: Status = Status.NOVA
    evidencias: list[str] = field(default_factory=list)
    id: int | None = None
    criada_em: datetime = field(default_factory=lambda: datetime.now(UTC))

    def normalized_title(self) -> str:
        return " ".join(self.titulo.lower().split())

