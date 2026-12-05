# Cronograma inicial de sprints

Base: TP3, exercício 3, complementado pelos critérios de valor e custo de atraso do TP4, exercício 3. Planejamento de quatro sprints de duas semanas, totalizando oito semanas estimadas, ajustáveis ao calendário acadêmico.

| Sprint | Semanas | Backlog | Entrega esperada |
|---|---|---|---|
| 1 | 1 e 2 | B01, B02 | Estrutura inicial, banco de dados, controle de acesso e cadastro de peças com variações; repositório e primeira rotina de testes automatizados. |
| 2 | 3 e 4 | B03, B04 | Entradas, ajustes e consulta de estoque por cor e tamanho. O atalho para venda será integrado na próxima sprint. |
| 3 | 5 e 6 | B05, B06 e integração B04 | Venda, baixa automática, backup e recuperação; testes de estoque insuficiente, concorrência, permissões, desempenho, usabilidade e restauração; MVP funcional e pipeline documentado. |
| 4 | 7 e 8 | B07, B08 | Após validação do MVP, histórico de vendas e, se houver capacidade, alertas de estoque baixo. Correções essenciais têm prioridade. |

## Critérios de priorização

A ordem considera valor para o usuário, dependências técnicas, risco de erros, esforço necessário e custo de atraso. No TP4 foi utilizada uma escala de 1 a 5 para valor de negócio e custo de atraso, com 5 representando maior impacto. A soma é um indicador de prioridade, não substitui as dependências técnicas nem a avaliação de esforço.

| Item | Valor de negócio | Custo de atraso | Soma | Ordem de construção |
|---|---:|---:|---:|---|
| B01 | 4 | 5 | 9 | 1 |
| B02 | 4 | 4 | 8 | 2 |
| B03 | 5 | 5 | 10 | 3 |
| B04 | 5 | 4 | 9 | 4 |
| B05 | 5 | 5 | 10 | 5 |
| B06 | 4 | 5 | 9 | 6 |
| B07 | 3 | 2 | 5 | Futuro |
| B08 | 2 | 2 | 4 | Futuro |

As notas são estimativas de planejamento, não medições de usuários reais. B01 e B02 são necessários antes das operações de estoque e vendas. B03 e B04 permitem consultar a disponibilidade; B05 depende dessa estrutura e precisa manter a integridade dos dados. B06 é integrado após a persistência de vendas para testar a recuperação com dados do fluxo completo. B07 e B08 não são necessários para concluir uma venda.

## Fluxo e critérios de conclusão

Backlog, geração assistida por IA, revisão, testes e integração. Cada item é considerado concluído quando seus critérios de aceitação são atendidos, o código é revisado e integrado ao repositório. Segurança e qualidade são verificadas desde a primeira sprint.

## Situação na entrega do TP4

As três primeiras frentes de construção foram reunidas em um único incremento local, com B01 a B06 implementados e 13 testes automatizados aprovados. Não houve acompanhamento real de três sprints de duas semanas nem medição de velocidade. A validação visual, a experiência no celular, a meta de um minuto do RNF03, a operação diária contínua de backup, o retorno de usuários reais e o pipeline remoto continuam pendentes. B07 e B08 permanecem para uma entrega futura.

Referências internas: [backlog consolidado](../backlog/README.md), [especificações](../backlog/especificacoes.md), [evidências](../evidencias/) e [rastreabilidade técnica](../ESPECIFICACAO.md).

## Atualização TP5

Foi adicionada uma frente de finalização técnica: build, regressão, empacotamento, publicação via Actions e proteção contra reenvio de venda. Não corresponde a uma sprint de duração medida. O escopo essencial permanece B01 a B06; B07 e B08 não foram antecipados. As métricas e pendências estão no [relatório TP5](../docs/acompanhamento_tp5.md).
