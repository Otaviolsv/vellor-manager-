# Backlog consolidado — Vellor Manager

Base: TP3, exercícios 1, 2 e 4. Status atualizado conforme a entrega local do TP4.

O objetivo do produto é centralizar o cadastro de roupas, o estoque por cor e tamanho e o registro de vendas em pequenas lojas de vestuário.

| Ordem | ID | Item | Prioridade MoSCoW | Origem | Situação no TP4 |
|---|---|---|---|---|---|
| 1 | B01 | Autenticação e permissões | Essencial (Must) | RF01, RNF02 | Implementado e testado localmente |
| 2 | B02 | Cadastro de produtos | Essencial (Must) | RF02 | Implementado e testado localmente |
| 3 | B03 | Movimentação de estoque | Essencial (Must) | RF03 | Implementado e testado localmente |
| 4 | B04 | Consulta de produtos | Essencial (Must) | RF04, RNF01, RNF03 | Implementado; validação visual pendente |
| 5 | B05 | Registro de vendas e baixa automática | Essencial (Must) | RF05, RF06, RNF03, RNF04 | Implementado; validação visual e de usabilidade pendentes |
| 6 | B06 | Backup e recuperação | Essencial (Must) | RNF05 | Implementado; cópia e restauração testadas; operação diária contínua pendente |
| 7 | B07 | Histórico de vendas | Importante (Should) | RF07 | Futuro |
| 8 | B08 | Alertas de estoque baixo | Desejável (Could) | RF08 | Futuro |

B01 a B06 compõem o MVP. B07 e B08 ficam para uma versão posterior. Emissão fiscal, integração bancária, pagamentos online e e-commerce estão fora do escopo inicial.

## Evidências e ajustes de descoberta

E1 representa o proprietário no workshop simulado do TP1; E2, o funcionário; E3, o cenário de atendimento e venda. J1 a J5 são as etapas da jornada original. Na consulta de disponibilidade (J2), a pesquisa por cor e tamanho reduz o risco de informação incorreta. No registro da venda e na baixa de estoque (J3 e J4), a atualização automática reduz divergências. O acompanhamento e a reposição (J5) justificam o histórico e os alertas, mas não são indispensáveis para concluir uma venda.

A revisão simulada do TP2 acrescentou a possibilidade de iniciar a venda pelo catálogo, conferir novamente o saldo antes de confirmar e corrigir quantidades sem perder a seleção. Esses ajustes foram incorporados a B04 e B05. E1 também fundamenta o controle de acesso e a proteção dos dados. As evidências são simulações documentadas, não entrevistas reais; falta confirmação com usuários reais.

## Documentos relacionados

- [Especificações estruturadas e critérios de aceitação](especificacoes.md)
- [Cronograma e priorização](../sprints/README.md)
- [Rastreabilidade entre especificação, código e testes do TP4](../ESPECIFICACAO.md)

## Atualização TP5

B01 a B06 mantidos no MVP, com regressão local e proteção adicional contra reenvio de vendas em B05. B07 e B08 continuam futuros. A entrega automatizada foi configurada como atividade transversal de qualidade, sem criar uma funcionalidade de negócio nova. Permanecem pendentes a primeira execução remota do workflow, a validação humana e visual e a operação diária de backup. Consulte [relatório TP5](../docs/acompanhamento_tp5.md).
