# Agile DataOps Command Center | DIO Scrum Master — V2

[![Formação DIO](https://img.shields.io/badge/DIO-Scrum%20Master%20Formation-6B46C1?style=flat-square)](https://www.dio.me/curso-certificacao-scrum-master)
[![Scrum Guide](https://img.shields.io/badge/Scrum-Guide%202020-005F87?style=flat-square)](https://scrumguides.org/download.html)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-HTML%20%2B%20SVG-009688?style=flat-square&logo=fastapi&logoColor=white)](dashboard/app.py)
[![Azure Boards](https://img.shields.io/badge/Azure%20Boards-CSV%20template-0078D4?style=flat-square)](templates/azure-boards-import.csv)
[![Testes](https://img.shields.io/badge/Pytest-44%20aprovados-2E8B57?style=flat-square)](docs/evidence/revalidation-v2.txt)
[![Cobertura](https://img.shields.io/badge/Cobertura-100%25-2E8B57?style=flat-square)](docs/evidence/revalidation-v2.txt)
[![CI](https://github.com/ricardoleite21-chronos/dio-scrum-master-dataops/actions/workflows/quality.yml/badge.svg)](https://github.com/ricardoleite21-chronos/dio-scrum-master-dataops/actions/workflows/quality.yml)
[![Dados](https://img.shields.io/badge/Dados-Sint%C3%A9ticos-087E89?style=flat-square)](data/job_runs.csv)
[![Licença](https://img.shields.io/badge/C%C3%B3digo-MIT-2E8B57?style=flat-square)](LICENSE)

Estudo de caso independente de gestão ágil de um produto de observabilidade de dados, alinhado à **Formação Scrum Master Certification da DIO**. Integra Scrum, DataOps, indicadores de entrega, qualidade de dados, gestão de impedimentos e um dashboard interativo.

**Autor:** Ricardo Oliveira Junqueira Leite

> Portfólio educacional: as Sprints, reuniões, equipes e execuções operacionais são fictícias. O código, as saídas e os testes automatizados foram efetivamente executados localmente. Não representa certificação PSM I da Scrum.org, atuação em cases públicos ou acesso a ambiente corporativo.

![Prévia executiva com resultados sintéticos, evolução das Sprints e métricas de operação](docs/assets/visao-executiva.svg)

## Problema e objetivo

Em ambientes de dados, incidentes operacionais, dependências, demandas de produto e entregas de melhorias coexistem. Como permitir que um Scrum Team inspecione a entrega de valor e evolua um produto que torne a operação observável, sem confundir quantidade de tarefas com produtividade?

**Product Goal:** construir um centro de controle local que permita inspecionar entregas e riscos de execução com dados confiáveis e triagem segura.

O projeto usa três Sprints simuladas de duas semanas, um backlog ordenado de 15 PBIs, 180 execuções sintéticas e quatro impedimentos. O dashboard final permite observar escopo, entrega e indicadores, filtrar ações sugeridas e praticar questões autorais de Scrum.

## Certificação DIO

| Informação | Detalhe |
|---|---|
| Formação | Scrum Master Certification |
| Instituição | Digital Innovation One — DIO |
| Conclusão | 13 de janeiro de 2023 |
| Carga horária | 22 horas |
| Código da credencial | D5B36013 |
| Evidência | [Certificado original (PDF)](docs/certificates/formacao-scrum-master-dio.pdf) |
| Fonte | [Página oficial da formação](https://www.dio.me/curso-certificacao-scrum-master) |

A credencial anexada comprova a formação DIO, não a aprovação no exame internacional PSM I. A avaliação Scrum.org é independente. O repositório não inclui selo de certificação internacional nem afirma que o exame foi realizado.

## Mapa curricular

| Eixo da DIO | Aplicação prática |
|---|---|
| 01 — Fundamentos Scrum | [Empirismo, valores e análise de casos](01-scrum-fundamentals/README.md) |
| 02 — Temas abordados no PSM I | [Framework, responsabilidades, eventos, artefatos e board portátil](02-psm-i-framework/README.md) |
| 03 — Aplicação prática | [Product Goal, backlog, Sprints e Definition of Done](03-hands-on-dataops/product-vision.md) |
| 04 — Preparação PSM I | [Roteiro gratuito e links oficiais](04-psm-i-preparation/README.md) |
| 05 — Simulados | [Dois questionários independentes com gabarito comentado](05-practice-assessments/README.md) |

A [grade pública e as fontes](docs/fontes-e-formacao.md) confirmam cinco módulos e 16 atividades. Os dois desafios de portfólio são exemplificados por [comparação de cases](01-scrum-fundamentals/cases.md) e [representação do framework](02-psm-i-framework/README.md) com conteúdo para montagem de board no Miro. O projeto não reproduz o material original das aulas.

## Arquitetura do laboratório

```mermaid
flowchart LR
    A["Dados sintéticos determinísticos"] --> B["Validação de contratos"]
    B --> C["Métricas Scrum e fluxo"]
    B --> D["KPIs operação e triagem dry-run"]
    C --> E["Dashboard FastAPI / SVG"]
    D --> E
    C --> F["Relatório JSON"]
    D --> F
    B --> G["CSV Azure Boards"]
    H["Questões autorais"] --> E
```

### Incrementos simulados

| Sprint | Plano inicial | Escopo final | Pontos Done | Resultado |
|---|---:|---:|---:|---|
| [S1 — Base observável](03-hands-on-dataops/sprint-01.md) | 18 | 18 | 13 | P04 retorna ao Product Backlog |
| [S2 — Triagem acionável](03-hands-on-dataops/sprint-02.md) | 18 | 21 | 21 | Carry-over entregue; +3 pontos negociados |
| [S3 — Visibilidade gerencial](03-hands-on-dataops/sprint-03.md) | 18 | 18 | 16 | Painel e evidências; P13 não concluído |

Cada Sprint descreve Planning, Daily Scrum, Review, Retrospective e decisões de escopo. A [DoD e rastreabilidade](03-hands-on-dataops/definition-of-done.md) relacionam o código final às histórias. Não há histórico real de reuniões ou branches anteriores.

A velocidade é uma métrica complementar, não exigência Scrum ou medida individual de produtividade; o objetivo da Sprint não equivale à quantidade de pontos entregues.

### Indicadores do cenário

| Indicador | Valor |
|---|---:|
| PBIs Done no produto simulado | 12 de 15 |
| Story points Done (sem dupla contagem) | 50 |
| Execuções fictícias | 180 |
| Sucesso operacional entre elegíveis | 90,64% |
| Atendimento SLA entre elegíveis | 59,65% |
| Cancelamentos informativos | 9 |
| Testes automatizados aprovados | 44 |
| Questões autorais de prática | 20 |

A amostra não demonstra melhoria real: a S3, por exemplo, apresentou SLA menor que a S2. As métricas são transparentes sobre denominadores e carry-over. [Definições e dados](docs/metricas-e-dados.md) · [Resultados completos](outputs/metrics.json)

## Funcionalidades

- Visão de entrega: seleção da Sprint, burndown, burnup, WIP, pontos entregues e cycle time.
- Operação: sucesso, SLA, cancelamentos e fila de triagem dry-run com recomendação e exportação CSV.
- Backlog: prioridade, histórias, aceite, estado no cenário e seleção de trabalho por Sprint.
- Exportação para Azure Boards: modelo CSV para processo Scrum; importação depende de projeto autorizado e conferência dos campos.
- Simulados autorais: vinte questões em dois conjuntos interativos, com correção e justificativas.
- Evidências de qualidade: validações de dados, reconciliações, testes de funções e testes HTTP da aplicação FastAPI com TestClient.

## Reprodução

Requer Python 3.12. Não requer conta externa ou credencial de cloud.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.generate_data
python -m src.report
python -m pytest -q
python -m src.visual
python -m uvicorn dashboard.app:app --host 127.0.0.1 --port 8000
```

Abra http://127.0.0.1:8000. O arquivo JSON versionado e a prévia SVG podem ser consultados sem iniciar a aplicação. A interface não executa ações remotas nem requer JavaScript.

Para praticar via terminal:

```bash
python -m src.quiz --group Fundamentos
python -m src.quiz --group Cenários
```

## Qualidade e evidências

| Verificação | Resultado | Evidência |
|---|---|---|
| Dados sintéticos e relatórios | Executados | [JSON](outputs/metrics.json) |
| Testes de domínio, métricas e quizzes | 44/44 aprovados; 390/390 instruções (100%) | [Revalidação V2](docs/evidence/revalidation-v2.txt) |
| FastAPI TestClient: renderização, filtros, exportações e correção | Aprovado | [Testes](tests/test_dashboard.py) |
| Reconstrução a partir de cópia limpa | Aprovada | [Registro](docs/evidence/reproducibility.txt) |
| Preview visual | Gerado | [SVG](docs/assets/visao-executiva.svg) |
| CSV Azure Boards | Gerado e validado localmente | [CSV](templates/azure-boards-import.csv) |
| Miro | Conteúdo portátil, board externo não publicado | [Modelo](templates/miro-cards.csv) |
| Azure Boards importação real | Documentada, não executada | [Guia](templates/README.md) |
| GitHub Actions | Cobertura de 100% obrigatória e dependências auditadas | [Execuções](https://github.com/ricardoleite21-chronos/dio-scrum-master-dataops/actions) |

A V2 removeu Streamlit, Matplotlib, Pandas e Pillow por segurança, substituindo a visualização por HTML/SVG renderizado no servidor. Os 180 registros fictícios, métricas, backlog, CSV e certificado foram preservados; os relatórios regenerados são byte a byte idênticos aos originais. Os testes da interface usam HTTP local; o servidor Uvicorn foi verificado em loopback, sem reivindicar deploy externo. Nenhuma recomendação executa alteração em pipeline real. A prévia PNG e evidências da V1 permanecem como histórico. A auditoria de dependências da V2 não apontou vulnerabilidades conhecidas; o Bandit tem uma única exceção B311 documentada para a semente determinística de dados sintéticos, que não gera tokens ou segredos.

## Estrutura do repositório

```text
.
├── 01-scrum-fundamentals/      # fundamentos e casos públicos
├── 02-psm-i-framework/         # framework e board portátil
├── 03-hands-on-dataops/        # backlog, DoD e registros simulados
├── 04-psm-i-preparation/       # roteiro de estudos
├── 05-practice-assessments/    # questões autorais
├── dashboard/                # FastAPI + HTML/SVG
├── data/                     # snapshots fictícios
├── docs/                     # certificado, fontes, evidências e visual
├── outputs/                  # relatório JSON
├── src/                      # geração, validação, métricas, quiz e visual
├── templates/                # Azure Boards, Miro e eventos
├── tests/                    # domínio e interface
├── .github/workflows/
├── requirements.txt
├── LICENSE
└── README.md
```

## Competências

Agile Project Management · Scrum · DataOps · Data Quality · Gestão de Produto · Gestão de Impedimentos · Engenharia de Dados · Facilitação · Métricas de Fluxo · Python · FastAPI · SVG · Azure Boards

## Licença

Código, dados sintéticos e documentação autoral sob [MIT](LICENSE). Certificado e marcas de terceiros excluídos. Referências: [fontes](docs/fontes-e-formacao.md).
