# Roteiro de Extensao Preenchido

## 1. Diagnostico e Teorizacao

### 1.1 Identificacao das partes interessadas e parceiros

O projeto foi concebido para atender comunidades locais, associacoes de bairro, escolas parceiras e grupos sociocomunitarios que necessitam registrar e priorizar demandas de forma estruturada. O publico participante pode incluir estudantes, familias, moradores, comerciantes e liderancas comunitarias. Como parceiros, o grupo pode formalizar a participacao de uma escola, associacao de moradores ou ONG local, registrando atas de reuniao, formularios de escuta e termos de cooperacao.

### 1.2 Problematica e/ou problemas identificados

Foi identificada a ausencia de um fluxo simples e confiavel para registrar demandas da comunidade, acompanhar status e transformar essas informacoes em indicadores concretos. Em muitos contextos, os pedidos ficam dispersos em mensagens, papeis, planilhas isoladas ou relatos verbais, dificultando a priorizacao e a tomada de decisao.

### 1.3 Justificativa

A proposta e pertinente academicamente porque articula engenharia de software, modelagem de dados, persistencia, analise de indicadores e documentacao tecnica em um problema real. Sob o ponto de vista sociocomunitario, a plataforma melhora a organizacao das demandas e oferece uma base objetiva para acompanhamento das acoes. Para o curso, o projeto reforca competencias de Python avancado, arquitetura em camadas, testes e qualidade de software.

### 1.4 Objetivos, resultados e efeitos esperados

- Desenvolver uma aplicacao em Python para registrar e acompanhar demandas sociocomunitarias.
- Implementar um mecanismo de priorizacao para apoiar a definicao de acoes mais urgentes e viaveis.
- Gerar relatorios e indicadores que sirvam como evidencia tecnica para o projeto de extensao.

### 1.5 Referencial teorico

O projeto dialoga com principios de extensao universitaria orientados pela interacao transformadora entre instituicao e comunidade, em que a escuta ativa e a construcao conjunta definem a pertinencia da intervencao. No campo da computacao, a solucao se apoia em boas praticas de engenharia de software, especialmente separacao de responsabilidades, modularidade, manutencao e testes automatizados. Para o uso de dados no contexto decisorio, a proposta tambem se relaciona com abordagens de analise de informacoes para priorizacao de problemas e acompanhamento de indicadores.

Autores que podem sustentar o texto:

- Paulo Freire, para a perspectiva dialogica e participativa.
- Ian Sommerville, para fundamentos de engenharia de software.
- Martin Fowler, para organizacao de arquitetura e separacao de responsabilidades.

## 2. Planejamento e Desenvolvimento do Projeto

### 2.1 Plano de trabalho

O plano de trabalho detalhado esta em [plano_de_trabalho.md](/home/youra/projeto_python/docs/plano_de_trabalho.md).

### 2.2 Forma de envolvimento do publico participante

O publico participante deve ser envolvido desde a identificacao das dores prioritarias, por meio de reunioes, formularios e validacao das categorias de demanda. Durante o desenvolvimento, a comunidade pode revisar os campos cadastrados, avaliar se a priorizacao faz sentido e testar o sistema com dados reais. Na avaliacao final, a parte interessada pode responder formulario de satisfacao e registrar depoimento.

### 2.3 Grupo de trabalho

- Responsavel por articulacao comunitaria: coleta de evidencias, entrevistas e validacao dos requisitos.
- Responsavel tecnico 1: entidades, banco de dados e integridade das informacoes.
- Responsavel tecnico 2: CLI, relatorios, testes e empacotamento.
- Professor orientador: acompanhamento do cronograma, feedback e validacao.

### 2.4 Metas, criterios ou indicadores

- cadastrar pelo menos 10 demandas reais ou simuladas validadas com a comunidade;
- gerar indicadores por categoria, bairro e status;
- produzir pelo menos 1 relatorio consolidado para a apresentacao final;
- obter retorno da parte interessada sobre clareza, utilidade e aplicabilidade da solucao.

### 2.5 Recursos previstos

- computadores com Python 3.11+;
- ambiente local com SQLite;
- formularios digitais ou impressos para escuta comunitaria;
- evidencias como fotos, videos, capturas de tela e atas;
- equipe discente e docente para execucao e validacao.

### 2.6 Detalhamento tecnico do projeto

A solucao foi implementada como um projeto Python empacotado com `pyproject.toml`, organizado em camadas de dominio, infraestrutura e servicos. O sistema utiliza `sqlite3` para persistencia local, `argparse` para a interface de linha de comando e regras de classificacao para gerar prioridade automatica das demandas. Ha suporte para cadastro manual, importacao assicrona de dados em JSON, atualizacao de status, consolidacao de metricas e exportacao de relatorios estruturados.

## 3. Encerramento do Projeto

### 3.1 Relatorio coletivo

O grupo deve registrar se os objetivos sociocomunitarios foram atingidos, quais demandas foram catalogadas, quais categorias apareceram com mais frequencia e como a comunidade avaliou a utilidade do sistema.

### 3.2 Avaliacao de reacao da parte interessada

Sugere-se aplicar um formulario curto com perguntas sobre facilidade de uso, clareza das informacoes, utilidade da priorizacao e potencial de continuidade da solucao.

### 3.3 Relato de experiencia individual

Cada integrante pode descrever:

- sua participacao no levantamento de requisitos e implementacao;
- as tecnicas de Python e engenharia de software aplicadas;
- dificuldades encontradas e como foram resolvidas;
- aprendizados sobre extensao, comunidade e desenvolvimento de software.

## Evidencias recomendadas

- fotos das reunioes com a comunidade;
- capturas de tela do sistema em uso;
- registros de feedback;
- arquivo JSON exportado com relatorio;
- historico de testes e execucao da aplicacao.

