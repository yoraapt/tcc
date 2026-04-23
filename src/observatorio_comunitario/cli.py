from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from observatorio_comunitario.domain.models import Demanda, Status
from observatorio_comunitario.domain.scoring import calculate_priority
from observatorio_comunitario.infra.repository import SQLiteDemandRepository
from observatorio_comunitario.services.intake import import_demands
from observatorio_comunitario.services.reporting import build_metrics, export_report
from observatorio_comunitario.web import run_web_app


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="observatorio",
        description="Gerencia demandas sociocomunitarias com Python e SQLite.",
    )
    parser.add_argument("--db", default="data/observatorio.db", help="Caminho do banco SQLite.")

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("init-db", help="Cria o schema do banco.")

    add_parser = subparsers.add_parser("add", help="Adiciona uma nova demanda.")
    add_parser.add_argument("--titulo", required=True)
    add_parser.add_argument("--descricao", required=True)
    add_parser.add_argument("--categoria", required=True)
    add_parser.add_argument("--bairro", required=True)
    add_parser.add_argument("--publico", required=True)
    add_parser.add_argument("--impacto", type=int, required=True)
    add_parser.add_argument("--urgencia", type=int, required=True)
    add_parser.add_argument("--viabilidade", type=int, required=True)
    add_parser.add_argument("--evidencia", action="append", default=[])

    list_parser = subparsers.add_parser("list", help="Lista todas as demandas.")
    list_parser.add_argument("--json", action="store_true", help="Emite JSON.")

    status_parser = subparsers.add_parser("update-status", help="Atualiza o status.")
    status_parser.add_argument("--id", type=int, required=True)
    status_parser.add_argument(
        "--status",
        required=True,
        choices=[status.value for status in Status],
    )

    seed_parser = subparsers.add_parser("seed", help="Importa demandas de um arquivo JSON.")
    seed_parser.add_argument("input_path")

    metrics_parser = subparsers.add_parser("metrics", help="Mostra indicadores consolidados.")
    metrics_parser.add_argument("--json", action="store_true")

    report_parser = subparsers.add_parser("report", help="Exporta relatorio em JSON.")
    report_parser.add_argument("--output", required=True)

    web_parser = subparsers.add_parser("web", help="Inicia a interface web local.")
    web_parser.add_argument("--host", default="127.0.0.1")
    web_parser.add_argument("--port", type=int, default=8000)

    return parser


def _repository(db_path: str) -> SQLiteDemandRepository:
    repo = SQLiteDemandRepository(db_path)
    repo.create_schema()
    return repo


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    repo = _repository(args.db)

    match args.command:
        case "init-db":
            print(f"Banco inicializado em {Path(args.db).resolve()}")
        case "add":
            demanda = repo.add(
                Demanda(
                    titulo=args.titulo,
                    descricao=args.descricao,
                    categoria=args.categoria,
                    bairro=args.bairro,
                    publico_afetado=args.publico,
                    impacto=args.impacto,
                    urgencia=args.urgencia,
                    viabilidade=args.viabilidade,
                    evidencias=args.evidencia,
                )
            )
            prioridade = calculate_priority(demanda)
            print(
                f"Demanda {demanda.id} criada com prioridade {prioridade.band} "
                f"({prioridade.value})."
            )
        case "list":
            demandas = repo.list_all()
            if args.json:
                print(
                    json.dumps(
                        [
                            {
                                "id": demanda.id,
                                "titulo": demanda.titulo,
                                "status": demanda.status.value,
                                "bairro": demanda.bairro,
                            }
                            for demanda in demandas
                        ],
                        indent=2,
                        ensure_ascii=False,
                    )
                )
            else:
                for demanda in demandas:
                    prioridade = calculate_priority(demanda)
                    print(
                        f"[{demanda.id}] {demanda.titulo} | {demanda.status.value} | "
                        f"{demanda.bairro} | prioridade={prioridade.band}:{prioridade.value}"
                    )
        case "update-status":
            repo.update_status(args.id, Status(args.status))
            print(f"Status da demanda {args.id} atualizado para {args.status}.")
        case "seed":
            imported = asyncio.run(import_demands(repo, args.input_path))
            print(f"{len(imported)} demandas importadas.")
        case "metrics":
            metrics = build_metrics(repo)
            if args.json:
                print(json.dumps(metrics, indent=2, ensure_ascii=False))
            else:
                for key, value in metrics.items():
                    print(f"{key}: {value}")
        case "report":
            report_path = export_report(repo, args.output)
            print(f"Relatorio gerado em {report_path.resolve()}")
        case "web":
            run_web_app(db_path=args.db, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
