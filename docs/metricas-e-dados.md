# Contrato de dados e métricas

Todos os dados são sintéticos, gerados deterministicamente com seed 2026 em `src/generate_data.py`. Os nomes de pipelines são genéricos. Não são logs reais, não incluem segredo e não comprovam performance de uma empresa.

## Modelo

| Arquivo | Grão | Chave | Campos |
|---|---|---|---|
| sprints.json | 1 linha por Sprint | id | name, start, end, goal, goal_result |
| backlog.csv | 1 PBI de produto | id | title, story, acceptance, points, priority, component |
| allocations.csv | 1 seleção de PBI por Sprint | sprint + item | added_day, start_day, done_day |
| job_runs.csv | 1 execução fictícia | run_id | sprint, day, pipeline, status, duration_min, sla_min, error_class |
| impediments.json | 1 período de impedimento | id | item, sprint, start_day, end_day, description, action |

Sprints possuem índices globais de dias úteis de 1 a 30; cada Sprint usa dias relativos 1 a 10. `added_day=0` indica seleção no Planning. `done_day=0` indica não finalização na Sprint. Um PBI pode retornar ao backlog e ser selecionado posteriormente; concluído só uma vez. A métrica de impedimentos usa dias úteis inclusivos por item, sem alegar horas perdidas. `end_day=null` significa impedimento ainda aberto no fechamento.

## Indicadores de entrega

- **Plano inicial**: soma de pontos selecionados no dia 0.
- **Escopo final**: soma de pontos selecionados até o fechamento.
- **Velocity desta Sprint**: pontos de PBIs Done na Sprint, sem crédito parcial ou dupla contagem. Somar planos entre Sprints pode repetir carry-over, portanto não é medida de trabalho único.
- **Aderência do plano inicial**: pontos Done que estavam no plano inicial / pontos iniciais. Não incluir escopo adicionado no numerador.
- **Throughput**: quantidade de PBIs Done.
- **Cycle time médio**: dias úteis inclusivos do primeiro início até Done; preserva carry-over e inclui espera entre Sprints. Não calcula dias de esforço efetivo.
- **WIP diário**: PBIs na seleção da Sprint iniciados e ainda não Done ao fim do dia. Não é WIP de toda a organização; fechamento da S1 precede reordenação do P04.
- **Burndown**: escopo acumulado menos pontos Done ao fim do dia. Referência ideal é o plano inicial linear.
- **Burnup**: escopo e Done acumulados dentro da Sprint. Indica incremento de escopo de 3 pontos em S2 no dia 5.

## Indicadores de operação

- **Elegíveis:** SUCCEEDED + FAILED. Cancelamentos são informativos e excluídos dos denominadores.
- **Sucesso (%):** SUCCEEDED / elegíveis.
- **SLA (%):** SUCCEEDED com duração <= SLA / elegíveis. Falhas contam como SLA não atendido; cancelamentos excluídos.
- **Triagem:** FAILED (alta), SUCCEEDED fora do SLA (média), CANCELLED (informativo).
- Denominador zero retorna N/D (None), nunca zero artificial.
- Recomendações são DRY_RUN sem conector, sem reparo e sem ação externa.

## Resultados calculados

| Sprint | Plano inicial | Escopo final | Done | Aderência | Cycle time médio | SLA |
|---|---:|---:|---:|---:|---:|---:|
| S1 | 18 | 18 | 13 | 72,22% | 3,33 dias úteis | 50,91% |
| S2 | 18 | 21 | 21 | 100,00% | 4,80 dias úteis | 66,07% |
| S3 | 18 | 18 | 16 | 88,89% | 3,50 dias úteis | 61,67% |

Total de 50 story points Done, 12 PBIs concluídos de 15; 1 não Done, 2 ainda não selecionados. São 180 execuções: 155 sucessos, 16 falhas, 9 cancelamentos; sucesso de 90,64% (155/171) e SLA de 59,65% (102/171). 78 registros na fila de triagem, dos quais 9 são cancelamentos informativos. Não inferir ganho causal ou precisão de previsão com três Sprints artificiais.

Os resultados são derivados em [metrics.json](../outputs/metrics.json). A definição de critérios é uma escolha analítica deste case, não norma Scrum ou política corporativa.
