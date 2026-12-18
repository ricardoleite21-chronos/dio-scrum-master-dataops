# Templates

## Azure Boards (Scrum process)

O arquivo [azure-boards-import.csv](azure-boards-import.csv) é regenerado pelo módulo `src.report`. Contém PBIs com campos Work Item Type, Title, Description e Acceptance Criteria, sem IDs de work items e sem campos de projeto ou estado, seguindo a orientação geral para novos itens do [Microsoft Learn](https://learn.microsoft.com/en-us/azure/devops/boards/queries/import-work-items-from-csv?view=azure-devops).

1. Crie um projeto de laboratório com processo Scrum.
2. Exporte um PBI de amostra e confira nomes/campos; Acceptance Criteria pode variar conforme configuração.
3. Em Boards > Queries > Import Work Items, selecione o CSV e revise os itens antes de salvar.
4. Crie Sprints e associe os itens manualmente segundo o cenário, validando datas e permissões.
5. Não importe em projeto corporativo sem autorização. A exportação foi executada e testada localmente; importação real não foi executada.

## Miro

Use [miro-cards.csv](miro-cards.csv) como coleção de conteúdo para criar notas no seu próprio board. Não depende de formato proprietário ou de API e não declara um board Miro publicado.

## Modelos reutilizáveis de eventos

**Planning:** Sprint Goal, capacidade/disponibilidade, itens selecionados, riscos, plano inicial.

**Daily Scrum:** progresso em direção ao Sprint Goal, plano adaptado, obstáculos visíveis; sem roteiro obrigatório de três perguntas.

**Review:** incremento observado, feedback, alterações no contexto, próximos passos e backlog adaptado.

**Retrospective:** observação, hipótese de melhoria, experimento, responsável pela coordenação, critério de inspeção futura.

**Impedimento:** identificador, item relacionado, abertura, impacto, ação, encerramento ou dependência aberta. Impedimentos não são substitutos dos eventos.
