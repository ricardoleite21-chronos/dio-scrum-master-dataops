# Sprint 1 — Base observável (simulação)

**Duração:** duas semanas / dias úteis relativos 1–10. **Sprint Goal:** disponibilizar dados validados e indicadores básicos de execução.

## Planning

- Por quê: criar referência confiável de observabilidade para o PO e operações.
- O quê: P01 (5), P02 (3), P03 (5), P04 (5), total inicial 18 pontos.
- Como: construir CSV determinístico, validar schema e calcular indicadores; explicitar dúvida sobre categorias.

## Daily Scrum (registros sintéticos; resumo do plano dos Developers)

| Dia | Inspeção e adaptação do plano |
|---:|---|
| 1 | Iniciar P01, definir campos mínimos e IDs de execução. |
| 2 | Verificar geração e independência de serviços externos. |
| 3 | Concluir P01; iniciar validações P02. |
| 4 | Verificar duplicidade, durações e tipos inválidos. |
| 5 | Concluir P02; iniciar agregação P03. |
| 6 | Inspecionar status e regras de denominador. |
| 7 | Revisar diferença entre falha técnica e atraso. |
| 8 | Concluir P03; iniciar P04. |
| 9 | Evidenciar dúvida sobre cancelamentos, impedimento IMP-01; facilitar conversa. |
| 10 | P04 permanece não Done; reordenar para refinamento com PO. |

## Review

Incremento inspecionado no cenário: gerador, dados validados e indicadores. P01–P03 Done (13 pontos); P04 não atende à qualidade. O objetivo básico foi atendido sem contar trabalho parcial. Feedback fictício: distinguir cancelamento administrativo de erro técnico antes de alertar.

## Retrospective

| Observação | Experimento | Critério para inspecionar na S2 |
|---|---|---|
| Regra de cancelamento ambígua | Facilitar acordo de definição e exemplo de aceite antes de finalizar P04 | Teste automatizado protege denominador |
| Trabalho iniciado tarde | Tornar WIP e carry-over visíveis | P04 revisado sem dupla contagem |

Resultado: 13/18 pontos do plano inicial (72,22%); objetivo simulado atingido; um item volta ao backlog.
