# Product Vision — Agile DataOps Command Center

## Contexto

Empresa fictícia com seis pipelines analíticos. As áreas de produto, engenharia e operações precisam distinguir problemas de execução de demandas de melhoria e visualizar entrega incremental.

**Product Goal:** disponibilizar um centro de controle local que permita inspecionar entrega e riscos de execução com dados confiáveis e fila de triagem segura.

**Usuários e necessidades:** analistas de operações (priorizar ocorrências), engenheiros (diagnosticar e validar), gestores (entender SLA e entrega), stakeholders (feedback). Todos os registros são simulados. Nenhuma empresa, cliente ou pessoa é identificada nos dados.

**Critérios de valor do laboratório:** reproduzir métricas a partir do CSV; revisar o objetivo de cada Sprint; detectar alterações de escopo; permitir triagem sem execução remota; ter evidências de qualidade. Não medir produtividade individual ou prometer redução real de incidentes.

## Roadmap de incrementos

| Sprint | Objetivo | Incremento demonstrável no produto final |
|---|---|---|
| S1 | Base observável | Gerador de dados, validações, KPIs básicos |
| S2 | Triagem acionável | Classificação, recomendações dry-run e métricas de fluxo |
| S3 | Visibilidade gerencial | Streamlit, exportação de backlog, testes e documentação |

O cenário representa três Sprints hipotéticas; não há histórico de commits de cada Sprint nem reuniões de time real. O código final integra os incrementos descritos.

## Riscos e decisões

| Risco | Tratamento |
|---|---|
| Dados ambíguos de cancelamento | Cancelamentos classificados separadamente e excluídos dos denominadores |
| Falhas mascaradas pelo SLA | Falhas elegíveis contam como SLA não atendido |
| Scope creep | Expor mudanças no burnup e proteger Sprint Goal |
| Métricas usadas como cobrança | Inspeção de equipe; não comparar pessoas ou equipes |
| Ação indevida em produção | Dry-run, nenhum acesso externo, nenhum segredo |
| Integrações não autorizadas | P13/P14 não concluídos; Azure/Miro documentados |

Evidências: [backlog](../data/backlog.csv), [resultados](../outputs/metrics.json), [dashboard](../dashboard/app.py).
