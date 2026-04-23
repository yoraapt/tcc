from observatorio_comunitario.domain.models import Demanda
from observatorio_comunitario.domain.scoring import calculate_priority


def test_calculate_priority_returns_critical_band() -> None:
    demanda = Demanda(
        titulo="Iluminacao publica",
        descricao="Trecho com baixa visibilidade.",
        categoria="infraestrutura",
        bairro="Centro",
        publico_afetado="Moradores",
        impacto=5,
        urgencia=5,
        viabilidade=4,
    )

    priority = calculate_priority(demanda)

    assert priority.band == "critica"
    assert priority.value == 4.85


def test_calculate_priority_validates_range() -> None:
    demanda = Demanda(
        titulo="Oficina digital",
        descricao="Capacitacao comunitaria.",
        categoria="educacao",
        bairro="Jardim",
        publico_afetado="Adultos",
        impacto=0,
        urgencia=3,
        viabilidade=5,
    )

    try:
        calculate_priority(demanda)
    except ValueError as exc:
        assert "metricas" in str(exc)
    else:
        raise AssertionError("Era esperado ValueError para valores fora da faixa.")

