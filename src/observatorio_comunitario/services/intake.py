from __future__ import annotations

import asyncio
import json
from pathlib import Path

from observatorio_comunitario.domain.models import Demanda
from observatorio_comunitario.infra.repository import SQLiteDemandRepository


def load_demands_from_json(path: str | Path) -> list[Demanda]:
    source = Path(path)
    payload = json.loads(source.read_text(encoding="utf-8"))
    return [Demanda(**item) for item in payload]


async def import_demands(
    repository: SQLiteDemandRepository,
    path: str | Path,
) -> list[Demanda]:
    demandas = load_demands_from_json(path)
    created: list[Demanda] = []
    for demanda in demandas:
        await asyncio.sleep(0)
        created.append(repository.add(demanda))
    return created
