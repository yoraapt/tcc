from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterable
from datetime import datetime
from dataclasses import replace
from pathlib import Path
from typing import Protocol

from observatorio_comunitario.domain.models import Demanda, Status


class DemandRepository(Protocol):
    def create_schema(self) -> None: ...
    def add(self, demanda: Demanda) -> Demanda: ...
    def list_all(self) -> list[Demanda]: ...
    def update_status(self, demand_id: int, status: Status) -> None: ...


class SQLiteDemandRepository:
    def __init__(self, database_path: str | Path = "observatorio.db") -> None:
        self.database_path = Path(database_path)

    def create_schema(self) -> None:
        with sqlite3.connect(self.database_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS demandas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    titulo TEXT NOT NULL,
                    descricao TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    bairro TEXT NOT NULL,
                    publico_afetado TEXT NOT NULL,
                    impacto INTEGER NOT NULL,
                    urgencia INTEGER NOT NULL,
                    viabilidade INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    evidencias TEXT NOT NULL,
                    criada_em TEXT NOT NULL
                )
                """
            )
            connection.commit()

    def add(self, demanda: Demanda) -> Demanda:
        with sqlite3.connect(self.database_path) as connection:
            cursor = connection.execute(
                """
                INSERT INTO demandas (
                    titulo, descricao, categoria, bairro, publico_afetado,
                    impacto, urgencia, viabilidade, status, evidencias, criada_em
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    demanda.titulo,
                    demanda.descricao,
                    demanda.categoria,
                    demanda.bairro,
                    demanda.publico_afetado,
                    demanda.impacto,
                    demanda.urgencia,
                    demanda.viabilidade,
                    demanda.status.value,
                    json.dumps(demanda.evidencias, ensure_ascii=True),
                    demanda.criada_em.isoformat(),
                ),
            )
            connection.commit()
        return replace(demanda, id=cursor.lastrowid)

    def list_all(self) -> list[Demanda]:
        with sqlite3.connect(self.database_path) as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(
                """
                SELECT id, titulo, descricao, categoria, bairro, publico_afetado,
                       impacto, urgencia, viabilidade, status, evidencias, criada_em
                FROM demandas
                ORDER BY id ASC
                """
            ).fetchall()
        return [self._to_model(row) for row in rows]

    def update_status(self, demand_id: int, status: Status) -> None:
        with sqlite3.connect(self.database_path) as connection:
            cursor = connection.execute(
                "UPDATE demandas SET status = ? WHERE id = ?",
                (status.value, demand_id),
            )
            connection.commit()
        if cursor.rowcount == 0:
            raise LookupError(f"Demanda {demand_id} nao encontrada.")

    def bulk_add(self, demandas: Iterable[Demanda]) -> list[Demanda]:
        created: list[Demanda] = []
        for demanda in demandas:
            created.append(self.add(demanda))
        return created

    @staticmethod
    def _to_model(row: sqlite3.Row) -> Demanda:
        return Demanda(
            id=row["id"],
            titulo=row["titulo"],
            descricao=row["descricao"],
            categoria=row["categoria"],
            bairro=row["bairro"],
            publico_afetado=row["publico_afetado"],
            impacto=row["impacto"],
            urgencia=row["urgencia"],
            viabilidade=row["viabilidade"],
            status=Status(row["status"]),
            evidencias=json.loads(row["evidencias"]),
            criada_em=datetime.fromisoformat(row["criada_em"]),
        )
