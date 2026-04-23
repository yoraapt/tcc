from __future__ import annotations

from observatorio_comunitario.domain.models import Demanda
from observatorio_comunitario.infra.repository import SQLiteDemandRepository
from observatorio_comunitario.web import render_home_page


def test_home_page_contains_dashboard(tmp_path) -> None:
    db_path = tmp_path / "web.db"
    repo = SQLiteDemandRepository(db_path)
    repo.create_schema()
    repo.add(
        Demanda(
            titulo="Teste",
            descricao="Descricao de teste",
            categoria="infraestrutura",
            bairro="Centro",
            publico_afetado="Moradores",
            impacto=5,
            urgencia=4,
            viabilidade=3,
        )
    )
    body = render_home_page(repo)

    assert "Observatorio Comunitario" in body
    assert "Registros recentes" in body
