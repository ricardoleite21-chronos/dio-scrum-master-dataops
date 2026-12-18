# Módulo 02 — Framework Scrum

Referência normativa: [Guia Scrum 2020](https://scrumguides.org/download.html). Este resumo usa terminologia atual; design de métricas e ferramentas são escolhas do projeto, não regras Scrum.

## Desafio aplicado — completando o framework

```mermaid
flowchart LR
    PO["Product Owner"] --> PB["Product Backlog<br/>Product Goal"]
    PB --> PL["Sprint Planning"]
    PL --> SB["Sprint Backlog<br/>Sprint Goal"]
    subgraph S["Sprint — duração fixa"]
        SB --> DV["Developers<br/>Trabalho + Daily Scrum"]
        DV --> IN["Incremento<br/>Definition of Done"]
        IN --> SR["Sprint Review"]
        SR --> RT["Sprint Retrospective"]
        RT --> DV
    end
    SR --> PB
    SM["Scrum Master<br/>Efetividade, facilitação e coaching"] -.-> S
```

O fluxo é esquemático, não um pipeline de aprovações. O Sprint Review não constitui um gate para liberar incrementos.

## Responsabilidades no cenário

| Responsabilidade | Atuação simulada |
|---|---|
| Product Owner | Maximizar valor e ordenar backlog; alinhar objetivos com operação e stakeholders |
| Scrum Master | Facilitar aprendizagem, remoção de impedimentos e efetividade; não distribuir tarefas nem ser chefe |
| Developers | Planejar trabalho, manter qualidade, adaptar diariamente e entregar Incremento |
| Stakeholders | Feedback sobre alertas, SLA e decisões; não integram formalmente as três responsabilidades Scrum |

O time fictício contém PO, Scrum Master e Developers multidisciplinares (engenharia de dados, BI e qualidade). Não há subordinações formais entre responsabilidades Scrum.

## Eventos

| Evento | Propósito | Duração no cenário |
|---|---|---|
| Sprint | Container dos demais eventos | Duas semanas; 10 dias úteis |
| Sprint Planning | Definir por que, o que e como | 2h (escolha simulada) |
| Daily Scrum | Inspecionar progresso rumo ao Sprint Goal e adaptar plano | 15 min |
| Sprint Review | Inspecionar resultado com stakeholders e discutir próximos passos | 1h |
| Sprint Retrospective | Melhorar efetividade e qualidade do time | 1h |

No Guia, eventos da Sprint têm limites máximos proporcionais à cadência e a Daily é de 15 minutos. Refinamento é atividade contínua, não evento formal adicional.

## Artefatos e compromissos

| Artefato | Compromisso | Evidência |
|---|---|---|
| Product Backlog | Product Goal | [backlog.csv](../data/backlog.csv) e [visão do produto](../03-hands-on-dataops/product-vision.md) |
| Sprint Backlog | Sprint Goal | [alocações](../data/allocations.csv), três registros de Sprint |
| Incremento | Definition of Done | [DoD](../03-hands-on-dataops/definition-of-done.md) e implementação local |

## Board para Miro

O diagrama Mermaid é a versão portátil do desafio. [Cartões para montar o board](../templates/miro-cards.csv) disponibilizam conteúdos autorais para copiar em notas/quadros. Crie um board com três áreas (responsabilidades, eventos, artefatos), faça os vínculos dos compromissos e conecte inspeção/adaptação. O projeto não cria nem afirma ter publicado um board no Miro.
