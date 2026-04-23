# Observatorio Comunitario

Projeto profissional em Python para apoiar a extensao universitaria com registro, classificacao, priorizacao e acompanhamento de demandas sociocomunitarias.

## Problema que a solucao atende

Muitas comunidades, associacoes de bairro, escolas e coletivos locais possuem demandas recorrentes, mas sem um fluxo padronizado para:

- registrar necessidades com evidencias;
- priorizar o que e mais urgente;
- acompanhar o status das acoes;
- gerar indicadores para o relatorio do projeto de extensao.

Este projeto entrega uma base realista e reaproveitavel para esse cenario.

## Arquitetura

- `src/observatorio_comunitario/domain`: entidades de negocio e regras de priorizacao.
- `src/observatorio_comunitario/infra`: persistencia SQLite.
- `src/observatorio_comunitario/services`: casos de uso e geracao de relatorios.
- `src/observatorio_comunitario/cli.py`: interface de linha de comando.
- `docs/roteiro_extensao.md`: preenchimento inicial alinhado ao roteiro academico.
- `docs/plano_de_trabalho.md`: cronograma e responsabilidades.

## Recursos tecnicos

- Python 3.11+
- tipagem estatica com `dataclasses`, `Enum` e `Protocol`
- persistencia local com SQLite
- serializacao em JSON
- arquitetura em camadas
- testes automatizados com `pytest`

## Como executar

```bash
cd /home/youra/projeto_python
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
observatorio init-db
observatorio seed examples/demandas_exemplo.json
observatorio list
observatorio report --output artifacts/relatorio.json
```

## Como abrir a interface web

Sem depender de frameworks externos, o projeto inclui uma interface web local em Python puro:

```bash
cd /home/youra/projeto_python
source .venv/bin/activate
python app.py --db data/observatorio.db web --host 127.0.0.1 --port 8000
```

Depois abra `http://127.0.0.1:8000` no navegador.

Pela interface web voce consegue:

- cadastrar novas demandas;
- visualizar indicadores em painel;
- listar demandas com prioridade;
- atualizar status diretamente na pagina.

## Exemplos de comandos

```bash
observatorio add \
  --titulo "Iluminacao publica insuficiente" \
  --descricao "Trecho com baixa iluminacao no entorno da escola." \
  --categoria infraestrutura \
  --bairro Centro \
  --publico "Moradores e estudantes" \
  --impacto 5 \
  --urgencia 4 \
  --viabilidade 3
```

```bash
observatorio update-status --id 1 --status em_andamento
observatorio metrics
observatorio report --output artifacts/relatorio.json
```

## Entregas academicas

Os materiais em `docs/` foram preparados para acelerar a escrita do trabalho:

- contextualizacao do problema;
- justificativa e objetivos;
- referencial teorico inicial;
- plano de trabalho;
- detalhamento tecnico da solucao;
- criterios de avaliacao e indicadores.
# 123
# 123
# 123
