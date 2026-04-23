from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from observatorio_comunitario.domain.scoring import calculate_priority
from observatorio_comunitario.infra.repository import DemandRepository


def build_metrics(repository: DemandRepository) -> dict[str, object]:
    demandas = repository.list_all()
    priorities = [calculate_priority(demanda) for demanda in demandas]

    return {
        "total_demandas": len(demandas),
        "por_status": dict(Counter(demanda.status.value for demanda in demandas)),
        "por_categoria": dict(Counter(demanda.categoria for demanda in demandas)),
        "por_bairro": dict(Counter(demanda.bairro for demanda in demandas)),
        "faixas_prioridade": dict(Counter(item.band for item in priorities)),
        "media_prioridade": round(
            sum(item.value for item in priorities) / len(priorities), 2
        )
        if priorities
        else 0.0,
    }


def export_report(repository: DemandRepository, output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    demandas = repository.list_all()
    report = {
        "resumo": build_metrics(repository),
        "demandas": [
            {
                "id": demanda.id,
                "titulo": demanda.titulo,
                "categoria": demanda.categoria,
                "bairro": demanda.bairro,
                "status": demanda.status.value,
                "prioridade": asdict(calculate_priority(demanda)),
            }
            for demanda in demandas
        ],
    }

    output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return output
