# Definition of Done

A DoD é um padrão de qualidade para incrementar o produto. Não é sinônimo de Acceptance Criteria (específicos de cada PBI), nem depende de uma aprovação formal do Sprint Review.

Para o laboratório, item Done pressupõe implementação funcional local, critério de aceite demonstrável, dados fictícios ou autorizados, revisão de integridade, documentação suficiente e ausência de erro conhecido nos testes relevantes. Integrações externas exigiriam execução real autorizada, não são consideradas Done apenas por documentação.

O quadro abaixo reconcilia o estado simulado dos PBIs com as evidências do produto final. O resultado dos testes do repositório é real; as etapas, pessoas, sprints e aceitações narradas são ficcionais.

| PBI | Fechamento do cenário | Evidência final |
|---|---|---|
| P01 | Done | [gerador](../src/generate_data.py) e [runs](../data/job_runs.csv) |
| P02 | Done | [validador](../src/model.py) e [testes](../tests/test_model.py) |
| P03 | Done | [reporte](../outputs/metrics.json) |
| P04 | Done na S2 | função classify em [model](../src/model.py) |
| P05 | Done | função triage; fila dry-run no [dashboard](../dashboard/app.py) |
| P06 | Done | funções sprint_metrics e sprint_series em [model](../src/model.py) |
| P07 | Done | [registro de impedimentos](../data/impediments.json) |
| P08 | Done | teste de exclusão de cancelamentos em [test_model.py](../tests/test_model.py) |
| P09 | Done | [aplicação](../dashboard/app.py) e [testes de interface](../tests/test_dashboard.py) |
| P10 | Done | [CSV local](../templates/azure-boards-import.csv); não é importação executada |
| P11 | Done | [log de testes](../docs/evidence/pytest.txt) |
| P12 | Done | [README](../README.md) e documentação |
| P13 | Não Done | agendamento externo de PDF não executado |
| P14 | Backlog | conector real depende de autorização |
| P15 | Backlog | dados insuficientes para inferir tendências reais |

Não há pontuação parcial para itens não Done. O carry-over de P04 não é contado duas vezes.
