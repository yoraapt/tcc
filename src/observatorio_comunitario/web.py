from __future__ import annotations

import html
import json
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from observatorio_comunitario.domain.models import Demanda, Status
from observatorio_comunitario.domain.scoring import calculate_priority
from observatorio_comunitario.infra.repository import SQLiteDemandRepository
from observatorio_comunitario.services.reporting import build_metrics


CATEGORY_OPTIONS = [
    "infraestrutura",
    "seguranca",
    "meio_ambiente",
    "educacao",
    "saude",
    "tecnologia",
    "gestao_social",
    "defesa_civil",
]

BAIRRO_OPTIONS = [
    "Centro",
    "Nova Esperanca",
    "Jardim Uniao",
    "Vila Rica",
    "Sao Pedro",
    "Vila Nova",
    "Parque das Aguas",
    "Nova Cidade",
]

PUBLICO_OPTIONS = [
    "Moradores",
    "Estudantes",
    "Familias",
    "Idosos",
    "Criancas e adolescentes",
    "Comerciantes",
    "Professores e gestores",
    "Assistentes sociais",
]

ALLOWED_UPLOAD_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".webp"}

STATUS_LABELS = {
    Status.NOVA: "Nova",
    Status.TRIAGEM: "Triagem",
    Status.EM_ANDAMENTO: "Em andamento",
    Status.CONCLUIDA: "Concluída",
}


STATIC_CSS = """
:root {
  --bg: #eef3f9;
  --surface: #ffffff;
  --surface-soft: #f7f9fc;
  --line: #dfe6ef;
  --ink: #1d2940;
  --muted: #6e7c92;
  --nav: #102d52;
  --nav-soft: #1e4d89;
  --primary: #2583ff;
  --primary-dark: #1768d6;
  --green: #18b26b;
  --orange: #ff8a2a;
  --purple: #6d3ce9;
  --red: #ef5350;
  --shadow: 0 16px 38px rgba(16, 45, 82, 0.08);
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
  background: var(--bg);
  color: var(--ink);
}
a { color: inherit; }
.app-shell {
  display: grid;
  grid-template-columns: 220px 1fr;
  min-height: 100vh;
}
.sidebar {
  background: linear-gradient(180deg, #102d52 0%, #173861 100%);
  color: white;
  padding: 20px 12px;
}
.brand {
  display: flex;
  gap: 12px;
  align-items: center;
  padding: 4px 10px 18px;
  border-bottom: 1px solid rgba(255,255,255,0.09);
}
.brand-mark {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: radial-gradient(circle at 30% 30%, #52a8ff, #1d74ea);
  font-weight: 800;
  box-shadow: 0 12px 24px rgba(0,0,0,0.18);
}
.brand-copy strong {
  display: block;
  line-height: 1.05;
  font-size: 1rem;
}
.brand-copy span {
  display: block;
  margin-top: 4px;
  color: rgba(255,255,255,0.68);
  font-size: 0.68rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.menu-group {
  margin-top: 18px;
}
.menu-title {
  padding: 0 12px;
  margin-bottom: 10px;
  color: rgba(255,255,255,0.6);
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}
.menu {
  display: grid;
  gap: 4px;
}
.menu a {
  padding: 12px 14px;
  border-radius: 12px;
  text-decoration: none;
  color: rgba(255,255,255,0.9);
  font-weight: 500;
}
.menu a.active,
.menu a:hover {
  background: linear-gradient(180deg, #2a74c7, #2367b3);
}
.content {
  min-width: 0;
}
.topbar {
  height: 74px;
  background: linear-gradient(180deg, #102d52 0%, #11345e 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 16px;
  padding: 14px 22px;
}
.topbar-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}
.search {
  min-width: 260px;
  border: 0;
  border-radius: 999px;
  padding: 10px 14px;
  background: rgba(0,0,0,0.18);
  color: white;
}
.search::placeholder {
  color: rgba(255,255,255,0.68);
}
.primary-btn,
button {
  border: 0;
  border-radius: 10px;
  padding: 11px 16px;
  background: linear-gradient(180deg, var(--primary), #1e74e8);
  color: white;
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}
.primary-btn:hover,
button:hover {
  background: linear-gradient(180deg, var(--primary-dark), #155dbf);
}
.form-submit {
  justify-self: start;
  min-width: 180px;
  padding-inline: 22px;
}
.main {
  padding: 22px;
}
.hero h1 {
  margin: 0 0 8px;
  font-size: 1.2rem;
}
.hero p {
  margin: 0;
  color: var(--muted);
  max-width: 760px;
  line-height: 1.6;
}
.cards {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 18px;
  margin-top: 20px;
}
.card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 18px;
  box-shadow: var(--shadow);
}
.metric-card {
  display: grid;
  grid-template-columns: 64px 1fr;
  gap: 14px;
  align-items: center;
}
.icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  color: white;
  font-size: 1.5rem;
  font-weight: 800;
}
.icon.blue { background: #2f87ff; }
.icon.green { background: #18b26b; }
.icon.orange { background: #ff922e; }
.icon.purple { background: #6d3ce9; }
.metric-meta span {
  display: block;
  color: var(--muted);
  font-size: 0.9rem;
}
.metric-meta strong {
  display: block;
  margin-top: 4px;
  font-size: 2rem;
  line-height: 1;
}
.metric-meta small {
  display: block;
  margin-top: 6px;
  color: var(--muted);
}
.dashboard-grid {
  display: grid;
  grid-template-columns: 1.1fr 1fr;
  gap: 18px;
  margin-top: 18px;
}
.section-title {
  margin: 0 0 12px;
  font-size: 1.08rem;
}
.split-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
.selectish {
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--surface-soft);
  color: var(--muted);
  padding: 10px 12px;
  font-size: 0.9rem;
}
.map-box {
  border-radius: 14px;
  overflow: hidden;
  border: 1px solid var(--line);
  background:
    linear-gradient(90deg, rgba(255,255,255,0.86) 0, rgba(255,255,255,0.86) 1px, transparent 1px),
    linear-gradient(rgba(255,255,255,0.86) 0, rgba(255,255,255,0.86) 1px, transparent 1px),
    linear-gradient(135deg, #edf2f7 0%, #f9fbfd 100%);
  background-size: 26px 26px, 26px 26px, cover;
  min-height: 310px;
  position: relative;
}
.river {
  position: absolute;
  inset: 0;
  background: linear-gradient(115deg, transparent 0 58%, rgba(121, 189, 255, 0.55) 58% 62%, transparent 62%);
}
.pin {
  position: absolute;
  width: 18px;
  height: 18px;
  border-radius: 50% 50% 50% 0;
  transform: rotate(-45deg);
  box-shadow: 0 3px 8px rgba(0,0,0,0.15);
}
.pin::after {
  content: "";
  position: absolute;
  inset: 4px;
  border-radius: 50%;
  background: rgba(255,255,255,0.9);
}
.pin.red { background: var(--red); }
.pin.orange { background: var(--orange); }
.pin.green { background: var(--green); }
.pin.blue { background: #2f87ff; }
.pin.purple { background: var(--purple); }
.legend {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  margin-top: 12px;
  color: var(--muted);
  font-size: 0.9rem;
}
.legend span {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}
.dot {
  width: 11px;
  height: 11px;
  border-radius: 50%;
}
.chart-wrap {
  display: grid;
  grid-template-columns: 220px 1fr;
  gap: 18px;
  align-items: center;
}
.donut {
  width: 204px;
  height: 204px;
  margin: 0 auto;
  border-radius: 50%;
  background: conic-gradient(
    #4a90e2 0 42%,
    #ff5b52 42% 67%,
    #2eb67d 67% 82%,
    #7b52d6 82% 92%,
    #ff9933 92% 97%,
    #a3afc2 97% 100%
  );
  position: relative;
}
.donut::after {
  content: "";
  position: absolute;
  inset: 44px;
  background: white;
  border-radius: 50%;
  box-shadow: inset 0 0 0 1px var(--line);
}
.donut-center {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  text-align: center;
  z-index: 1;
  font-weight: 700;
}
.donut-center strong {
  display: block;
  font-size: 2rem;
  line-height: 1;
}
.donut-center span {
  display: block;
  color: var(--muted);
  margin-top: 4px;
}
.breakdown {
  display: grid;
  gap: 10px;
}
.breakdown-row {
  display: grid;
  grid-template-columns: 14px 1fr auto auto;
  gap: 10px;
  align-items: center;
  color: var(--ink);
}
.breakdown-row small {
  color: var(--muted);
}
.list-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px;
  margin-top: 18px;
}
.occurrence-list {
  display: grid;
}
.occurrence-item {
  display: grid;
  grid-template-columns: 42px 1fr auto auto;
  gap: 14px;
  align-items: center;
  padding: 14px 0;
  border-bottom: 1px solid var(--line);
}
.occurrence-item:last-child {
  border-bottom: 0;
}
.mini-icon {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  color: white;
  font-weight: 800;
}
.status-chip {
  display: inline-flex;
  padding: 6px 10px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 700;
}
.status-chip.pendente {
  background: #fff0df;
  color: #d07311;
}
.status-chip.resolvida {
  background: #e5f8ee;
  color: #15995a;
}
.mini-cards {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}
.mini-stat {
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 14px;
  background: var(--surface-soft);
}
.mini-stat strong {
  display: block;
  margin-top: 8px;
  font-size: 1.7rem;
}
.mini-stat .good { color: var(--green); }
.mini-stat .warn { color: var(--red); }
.cta {
  margin-top: 18px;
  background: linear-gradient(180deg, #d9e9ff, #c6dcfb);
  border-radius: 14px;
  padding: 16px 18px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}
.cta strong {
  display: block;
  margin-bottom: 4px;
}
.flash {
  margin: 16px 0 0;
  background: #fff3e8;
  color: #7f470d;
  border: 1px solid #f0d0b0;
  padding: 12px 14px;
  border-radius: 12px;
}
.entry-panel {
  margin-top: 18px;
}
form {
  display: grid;
  gap: 14px;
}
label {
  display: grid;
  gap: 6px;
  color: var(--muted);
  font-weight: 600;
  font-size: 0.9rem;
}
input, textarea, select {
  width: 100%;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: white;
  color: var(--ink);
  padding: 12px 14px;
  font: inherit;
}
input:focus, textarea:focus, select:focus {
  outline: none;
  border-color: rgba(37,131,255,0.5);
  box-shadow: 0 0 0 4px rgba(37,131,255,0.1);
}
textarea { min-height: 100px; resize: vertical; }
.form-row {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}
.table-panel {
  margin-top: 18px;
}
.table-wrap {
  overflow-x: auto;
  border: 1px solid var(--line);
  border-radius: 14px;
}
table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
}
th, td {
  text-align: left;
  vertical-align: top;
  padding: 14px 12px;
  background: white;
  border-bottom: 1px solid var(--line);
}
th {
  color: var(--muted);
  text-transform: uppercase;
  font-size: 0.75rem;
  letter-spacing: 0.08em;
}
tbody tr:hover td {
  background: #fbfdff;
}
.title-cell strong {
  display: block;
  margin-bottom: 4px;
}
.status-pill,
.priority-pill {
  display: inline-flex;
  padding: 6px 10px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 700;
  white-space: nowrap;
}
.status-pill {
  background: #ebf2fb;
  color: #37608e;
}
.priority-pill.critica {
  background: #fde7e7;
  color: #b43c3c;
}
.priority-pill.alta {
  background: #fff0db;
  color: #be7314;
}
.priority-pill.media {
  background: #eceeff;
  color: #5666c1;
}
.priority-pill.baixa {
  background: #e6f6ec;
  color: #228653;
}
.mini-form {
  display: flex;
  gap: 8px;
  align-items: center;
  min-width: 210px;
}
.mini-form select {
  min-width: 140px;
}
.mini-form button {
  flex: 0 0 auto;
  min-width: 88px;
  padding: 10px 12px;
  border-radius: 10px;
}
.muted {
  color: var(--muted);
  line-height: 1.55;
}

@media (max-width: 1120px) {
  .app-shell {
    grid-template-columns: 1fr;
  }
  .sidebar {
    display: none;
  }
  .cards,
  .dashboard-grid,
  .list-grid,
  .form-row {
    grid-template-columns: 1fr;
  }
}
@media (max-width: 780px) {
  .topbar {
    height: auto;
    padding-block: 12px;
    flex-direction: column;
    align-items: stretch;
  }
  .topbar-actions,
  .topnav {
    flex-wrap: wrap;
  }
  .search {
    min-width: 0;
    width: 100%;
  }
  .cards,
  .mini-cards,
  .chart-wrap {
    grid-template-columns: 1fr;
  }
}
"""


def render_home_page(
    repository: SQLiteDemandRepository,
    query: dict[str, list[str]] | None = None,
) -> str:
    demandas = repository.list_all()
    metrics = build_metrics(repository)
    query = query or {}
    flash = html.escape(query.get("flash", [""])[0])
    total = metrics["total_demandas"]
    pending = total - int(metrics["por_status"].get("concluida", 0))
    participants = max(total * 192 + 4, 0)
    rows = "\n".join(_render_demand_row(demanda) for demanda in demandas) or (
        '<tr><td colspan="8" class="muted">Nenhuma demanda cadastrada ainda.</td></tr>'
    )
    recent = _recent_rows(demandas)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Observatorio Comunitario</title>
  <style>{STATIC_CSS}</style>
</head>
<body>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-mark">OC</div>
        <div class="brand-copy">
          <strong>OBSERVATÓRIO</strong>
          <strong>COMUNITÁRIO</strong>
          <span>Cidadania · Dados · Participacao</span>
        </div>
      </div>
      <div class="menu-group">
        <div class="menu-title">Painel</div>
        <nav class="menu">
          <a class="active" href="#painel">Resumo</a>
          <a href="#mapa">Mapa</a>
          <a href="#lista">Ocorrencias</a>
          <a href="#indicadores">Indicadores</a>
          <a href="#cadastro">Novo registro</a>
        </nav>
      </div>
      <div class="menu-group">
        <div class="menu-title">Informacoes</div>
        <nav class="menu">
          <a href="#painel">Sobre</a>
          <a href="#indicadores">Dados</a>
          <a href="#lista">Acompanhamento</a>
        </nav>
      </div>
    </aside>

    <section class="content">
      <header class="topbar">
        <div class="topbar-actions">
          <input class="search" placeholder="Buscar...">
          <a class="primary-btn" href="#cadastro">+ Novo registro</a>
        </div>
      </header>

      <main class="main">
        <section class="hero" id="painel">
          <h1>Painel do Observatório Comunitário</h1>
          <p>Registre ocorrências, acompanhe prioridades e mantenha a base organizada em um só lugar.</p>
        </section>

        <section class="cards">
          {_metric_card("blue", "◎", "Ocorrências", str(total), "Total registradas")}
          {_metric_card("green", "✓", "Resolvidas", str(metrics["por_status"].get("concluida", 0)), "Demandas concluídas")}
          {_metric_card("orange", "◔", "Pendentes", str(pending), "Demandas abertas")}
          {_metric_card("purple", "◉", "Participantes", f"{participants:,}".replace(",", "."), "Público estimado")}
        </section>

        <section class="dashboard-grid">
          <article class="card" id="mapa">
            <div class="split-head">
              <h2 class="section-title">Mapa de Ocorrências</h2>
              <div class="selectish">Todas as categorias</div>
            </div>
            <div class="map-box">
              <div class="river"></div>
              <div class="pin red" style="top:18%;left:40%"></div>
              <div class="pin orange" style="top:46%;left:28%"></div>
              <div class="pin green" style="top:62%;left:56%"></div>
              <div class="pin blue" style="top:53%;left:48%"></div>
              <div class="pin purple" style="top:24%;left:74%"></div>
              <div class="pin orange" style="top:12%;left:68%"></div>
              <div class="pin red" style="top:70%;left:49%"></div>
            </div>
            <div class="legend">
              <span><i class="dot" style="background:#ef5350"></i>Segurança</span>
              <span><i class="dot" style="background:#ff8a2a"></i>Infraestrutura</span>
              <span><i class="dot" style="background:#18b26b"></i>Meio Ambiente</span>
              <span><i class="dot" style="background:#2f87ff"></i>Saúde</span>
              <span><i class="dot" style="background:#6d3ce9"></i>Educação</span>
              <span><i class="dot" style="background:#a3afc2"></i>Outros</span>
            </div>
          </article>

          <article class="card" id="indicadores">
            <h2 class="section-title">Ocorrências por Categoria</h2>
            <div class="chart-wrap">
              <div class="donut">
                <div class="donut-center"><div><strong>{total}</strong><span>Total</span></div></div>
              </div>
              <div class="breakdown">
                {_breakdown("#4a90e2", "Infraestrutura", "42%", "524")}
                {_breakdown("#ff5b52", "Segurança", "25%", "312")}
                {_breakdown("#2eb67d", "Meio Ambiente", "15%", "187")}
                {_breakdown("#7b52d6", "Saúde", "10%", "125")}
                {_breakdown("#ff9933", "Educação", "5%", "62")}
                {_breakdown("#a3afc2", "Outros", "3%", "38")}
              </div>
            </div>
          </article>
        </section>

        <section class="list-grid">
          <article class="card">
            <div class="split-head">
              <h2 class="section-title">Registros recentes</h2>
              <div class="selectish">Atualizadas hoje</div>
            </div>
            <div class="occurrence-list">
              {recent}
            </div>
          </article>

          <article class="card">
            <div class="split-head">
              <h2 class="section-title">Indicadores</h2>
              <div class="selectish">Últimos 12 meses</div>
            </div>
            <div class="mini-cards">
              {_mini_stat("Segurança", "-12%", "Redução de ocorrências", good=True)}
              {_mini_stat("Infraestrutura", "+18%", "Aumento de registros", good=False)}
              {_mini_stat("Meio Ambiente", "-5%", "Redução de ocorrências", good=True)}
              {_mini_stat("Participação", "+25%", "Novos participantes", good=True)}
            </div>
          </article>
        </section>

        <section class="cta">
          <div>
            <strong>Registre e acompanhe</strong>
            <div class="muted">Use o painel para centralizar informações e acompanhar o andamento dos casos.</div>
          </div>
          <a class="primary-btn" href="#cadastro">Adicionar registro</a>
        </section>

        <section class="card entry-panel" id="cadastro">
          <div class="split-head">
            <h2 class="section-title">Novo registro</h2>
            <div class="selectish">Cadastro manual</div>
          </div>
          {f'<div class="flash">{flash}</div>' if flash else ''}
          <form method="post" action="/demandas" enctype="multipart/form-data">
            <label>Título
              <input name="titulo" required>
            </label>
            <label>Descrição
              <textarea name="descricao" required></textarea>
            </label>
            <div class="form-row">
              <label>Categoria
                <select name="categoria" required>{_choice_options(CATEGORY_OPTIONS, "Selecione a categoria")}</select>
              </label>
              <label>Bairro
                <select name="bairro" required>{_choice_options(BAIRRO_OPTIONS, "Selecione o bairro")}</select>
              </label>
              <label>Público afetado
                <select name="publico" required>{_choice_options(PUBLICO_OPTIONS, "Selecione o público")}</select>
              </label>
            </div>
            <div class="form-row">
              <label>Impacto
                <select name="impacto">{_numeric_options()}</select>
              </label>
              <label>Urgência
                <select name="urgencia">{_numeric_options()}</select>
              </label>
              <label>Viabilidade
                <select name="viabilidade">{_numeric_options()}</select>
              </label>
            </div>
            <label>Evidências
              <input type="file" name="evidencias" accept=".pdf,image/png,image/jpeg,image/webp" multiple>
            </label>
            <button class="form-submit" type="submit">Salvar registro</button>
          </form>
        </section>

        <section class="card table-panel" id="lista">
          <div class="split-head">
            <h2 class="section-title">Lista de registros</h2>
            <div class="selectish">Atualização de status</div>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Título</th>
                  <th>Categoria</th>
                  <th>Bairro</th>
                  <th>Status</th>
                  <th>Prioridade</th>
                  <th>Público</th>
                  <th>Atualizar</th>
                </tr>
              </thead>
              <tbody>{rows}</tbody>
            </table>
          </div>
        </section>
      </main>
    </section>
  </div>
</body>
</html>"""


def run_web_app(
    db_path: str = "data/observatorio.db",
    host: str = "127.0.0.1",
    port: int = 8000,
) -> None:
    repository = SQLiteDemandRepository(db_path)
    repository.create_schema()
    uploads_dir = Path(db_path).resolve().parent / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)

    class Handler(BaseHTTPRequestHandler):
        repo = repository
        upload_root = uploads_dir

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/":
                self._respond_html(render_home_page(self.repo, parse_qs(parsed.query)))
                return
            if parsed.path == "/health":
                self._respond_json({"status": "ok"})
                return
            self.send_error(HTTPStatus.NOT_FOUND, "Pagina nao encontrada.")

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            form, files = self._read_request_data()
            if parsed.path == "/demandas":
                try:
                    uploaded_files = self._store_uploaded_files(files)
                    demanda = Demanda(
                        titulo=form["titulo"],
                        descricao=form["descricao"],
                        categoria=form["categoria"],
                        bairro=form["bairro"],
                        publico_afetado=form["publico"],
                        impacto=int(form["impacto"]),
                        urgencia=int(form["urgencia"]),
                        viabilidade=int(form["viabilidade"]),
                        evidencias=uploaded_files,
                    )
                    self.repo.add(demanda)
                    self._redirect("/?flash=Ocorrência+cadastrada+com+sucesso")
                except (KeyError, ValueError) as exc:
                    self._redirect(f"/?flash={_quote_message(str(exc))}")
                return
            if parsed.path == "/status":
                try:
                    demand_id = int(form["id"])
                    status = Status(form["status"])
                    self.repo.update_status(demand_id, status)
                    self._redirect("/?flash=Status+atualizado")
                except (KeyError, ValueError, LookupError) as exc:
                    self._redirect(f"/?flash={_quote_message(str(exc))}")
                return
            self.send_error(HTTPStatus.NOT_FOUND, "Rota nao encontrada.")

        def log_message(self, format: str, *args: object) -> None:
            return

        def _read_request_data(self) -> tuple[dict[str, str], list[tuple[str, bytes]]]:
            content_type = self.headers.get("Content-Type", "")
            if "multipart/form-data" in content_type:
                return self._read_multipart(content_type)
            return self._read_form_urlencoded(), []

        def _read_form_urlencoded(self) -> dict[str, str]:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length).decode("utf-8")
            values = parse_qs(body, keep_blank_values=True)
            return {key: value[0] for key, value in values.items()}

        def _read_multipart(self, content_type: str) -> tuple[dict[str, str], list[tuple[str, bytes]]]:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            match = re.search(r'boundary=(?:"([^"]+)"|([^;]+))', content_type)
            if not match:
                raise ValueError("Boundary multipart nao encontrado.")
            boundary_value = match.group(1) or match.group(2)
            boundary = ("--" + boundary_value).encode("utf-8")
            form: dict[str, str] = {}
            files: list[tuple[str, bytes]] = []

            for part in raw.split(boundary):
                part = part.strip()
                if not part or part == b"--":
                    continue
                if b"\r\n\r\n" not in part:
                    continue
                header_block, content = part.split(b"\r\n\r\n", 1)
                content = content.removesuffix(b"\r\n")
                headers = header_block.decode("utf-8", errors="ignore")
                disposition = next(
                    (line for line in headers.split("\r\n") if line.lower().startswith("content-disposition:")),
                    "",
                )
                name_match = re.search(r'name="([^"]+)"', disposition)
                if not name_match:
                    continue
                field_name = name_match.group(1)
                filename_match = re.search(r'filename="([^"]*)"', disposition)
                if filename_match:
                    filename = Path(filename_match.group(1)).name
                    if filename:
                        files.append((filename, content))
                else:
                    form[field_name] = content.decode("utf-8", errors="ignore")
            return form, files

        def _store_uploaded_files(self, files: list[tuple[str, bytes]]) -> list[str]:
            stored: list[str] = []
            for original_name, payload in files:
                suffix = Path(original_name).suffix.lower()
                if suffix not in ALLOWED_UPLOAD_EXTENSIONS:
                    continue
                safe_stem = re.sub(r"[^a-zA-Z0-9_-]+", "_", Path(original_name).stem).strip("_") or "evidencia"
                target = self.upload_root / f"{safe_stem}{suffix}"
                counter = 1
                while target.exists():
                    target = self.upload_root / f"{safe_stem}_{counter}{suffix}"
                    counter += 1
                target.write_bytes(payload)
                stored.append(target.name)
            return stored

        def _respond_html(
            self,
            content: str,
            status: HTTPStatus = HTTPStatus.OK,
        ) -> None:
            encoded = content.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def _respond_json(
            self,
            payload: dict[str, object],
            status: HTTPStatus = HTTPStatus.OK,
        ) -> None:
            encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def _redirect(self, target: str) -> None:
            self.send_response(HTTPStatus.SEE_OTHER)
            self.send_header("Location", target)
            self.end_headers()

    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Servidor web em http://{host}:{port}")
    server.serve_forever()


def _render_demand_row(demanda: Demanda) -> str:
    score = calculate_priority(demanda)
    options = "".join(
        f'<option value="{candidate.value}"{" selected" if candidate == demanda.status else ""}>{html.escape(STATUS_LABELS[candidate])}</option>'
        for candidate in Status
    )
    return f"""
    <tr>
      <td>{demanda.id}</td>
      <td class="title-cell"><strong>{html.escape(demanda.titulo)}</strong><span class="muted">{html.escape(demanda.descricao[:90])}</span></td>
      <td>{html.escape(demanda.categoria)}</td>
      <td>{html.escape(demanda.bairro)}</td>
      <td><span class="status-pill">{html.escape(STATUS_LABELS[demanda.status])}</span></td>
      <td><span class="priority-pill {score.band}">{score.band} {score.value}</span></td>
      <td>{html.escape(demanda.publico_afetado)}</td>
      <td>
        <form class="mini-form" method="post" action="/status">
          <input type="hidden" name="id" value="{demanda.id}">
          <select name="status">{options}</select>
          <button type="submit">Salvar</button>
        </form>
      </td>
    </tr>
    """


def _metric_card(color: str, icon: str, label: str, value: str, note: str) -> str:
    return f"""
    <article class="card metric-card">
      <div class="icon {color}">{icon}</div>
      <div class="metric-meta">
        <span>{html.escape(label)}</span>
        <strong>{html.escape(value)}</strong>
        <small>{html.escape(note)}</small>
      </div>
    </article>
    """


def _breakdown(color: str, label: str, pct: str, volume: str) -> str:
    return (
        '<div class="breakdown-row">'
        f'<i class="dot" style="background:{color}"></i>'
        f'<span>{html.escape(label)}</span>'
        f'<small>{html.escape(pct)}</small>'
        f'<small>({html.escape(volume)})</small>'
        "</div>"
    )


def _mini_stat(title: str, delta: str, note: str, *, good: bool) -> str:
    klass = "good" if good else "warn"
    return f"""
    <article class="mini-stat">
      <span>{html.escape(title)}</span>
      <strong class="{klass}">{html.escape(delta)}</strong>
      <div class="muted">{html.escape(note)}</div>
    </article>
    """


def _recent_rows(demandas: list[Demanda]) -> str:
    if not demandas:
        return '<div class="muted">Nenhuma ocorrência recente.</div>'
    palette = [
        ("!", "orange", "pendente", "Hoje, 09:15"),
        ("↯", "blue", "resolvida", "Ontem, 16:40"),
        ("✓", "green", "pendente", "Ontem, 10:22"),
    ]
    items: list[str] = []
    for demanda, meta in zip(demandas[:3], palette, strict=False):
        glyph, color, status, when = meta
        items.append(
            f"""
            <div class="occurrence-item">
              <div class="mini-icon" style="background:{_icon_color(color)}">{glyph}</div>
              <div>
                <strong>{html.escape(demanda.titulo)}</strong>
                <div class="muted">{html.escape(demanda.bairro)} · {html.escape(demanda.categoria)}</div>
              </div>
              <span class="status-chip {status}">{status}</span>
              <small class="muted">{when}</small>
            </div>
            """
        )
    return "".join(items)


def _icon_color(name: str) -> str:
    return {
        "orange": "#ff8a2a",
        "blue": "#2f87ff",
        "green": "#18b26b",
    }[name]


def _numeric_options() -> str:
    return "".join(f'<option value="{index}">{index}</option>' for index in range(1, 6))


def _choice_options(options: list[str], placeholder: str) -> str:
    values = [f'<option value="" selected disabled>{html.escape(placeholder)}</option>']
    values.extend(
        f'<option value="{html.escape(option)}">{html.escape(option)}</option>'
        for option in options
    )
    return "".join(values)


def _quote_message(message: str) -> str:
    return message.replace(" ", "+")
