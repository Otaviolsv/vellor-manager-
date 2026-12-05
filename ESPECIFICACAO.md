# Especificação e rastreabilidade — TP4

Base: TP3, exercício 2, e fontes do TP1/TP2. E1: proprietário simulado; E2: funcionário simulado; E3: cenário simulado de atendimento. J1–J5 são etapas da jornada. Não são entrevistas reais.

| Item | Fonte | Critérios e componente | Testes |
|---|---|---|---|
| B01 | RF01, RNF02, E1 | Login válido/inválido, autorização no servidor, senha com hash, logout. `core.Store.login/admin`, `app.Handler` e tela de login. | test_B01_login_logout_permissions |
| B02 | RF02, E2, J1 | Nome, categoria, preço, cores e tamanhos; rejeição de campos vazios/preço negativo; edição no catálogo. `Store.product`, `/api/products`, área Produtos. | test_B02_save_edit, test_B02_validation |
| B03 | RF03, E1, E2, J2, RNF04 | Entrada de 3 em saldo 2 = 5; ajuste por variação; sem saldo negativo ou acesso indevido. `Store.movement`, `/api/stock`, área Estoque. | test_B03_stock, test_B01_login_logout_permissions |
| B04 | RF04, RNF01, RNF03, E2, E3, J1, J2 | Filtros por nome, cor e tamanho, saldo, atalho Vender, até 2 s para 1.000 variações e cinco usuários. `Store.catalog`, `/api/catalog`, botão Vender. | test_B04_filter, test_B04_unicode_literal, test_B04_performance; atalho implementado, teste de browser pendente |
| B05 | RF05, RF06, RNF03, RNF04, E2, E3, J3, J4 | Quantidades positivas, total, data, revalidação de saldo, transação e concorrência, permitir corrigir seleção. `Store.sale`, `/api/sales`, área Vendas. | test_B05_insufficient_then_correct, test_B05_multi_item_total, test_B05_positive_and_duplicates, test_B05_atomic_rollback, test_B05_concurrency; interface pendente de teste |
| B06 | RNF05, E1 | Cópia diária verificável e recuperação separada. `backup.daily/copy/check`, rotina de verificação no servidor. | test_B06_backup_restore |

B07 (RF07, E1, J5) e B08 (RF08, E1, J5) permanecem no backlog futuro. RNF03: interface responsiva implementada em CSS e fluxo de correção preservado em JavaScript; teste humano de conclusão em 1 minuto e validação visual pendentes. RNF05: execução diária depende de servidor ligado ou agendamento externo; cópia e recuperação foram testadas, não uma execução contínua de 24 h.

## Fluxo e priorização

Escala de 1 a 5 para valor de negócio e custo de atraso (estimativas de planejamento, não dados medidos); soma como indicador simples, com dependências como restrições. B01 4+5=9; B02 4+4=8; B03 5+5=10; B04 5+4=9; B05 5+5=10; B06 4+5=9; B07 3+2=5; B08 2+2=4. Dependências impõem a ordem B01, B02, B03, B04, B05 e B06. B06 fica após a persistência de vendas para validar recuperação com dados completos. Mantém-se o planejamento por sprints do TP3, mas a entrega reúne as três primeiras frentes em um único incremento local; não há evidência de oito semanas transcorridas.

Fluxo: backlog → geração → revisão → testes → integrado localmente. B01–B05: geração inicial e 11 testes; revisão de B04/B05; B06: geração e teste de recuperação; revisão final e 13 testes aprovados. A entrega não foi publicada remotamente e não há medição real de velocidade por sprint. B01–B06 têm código integrado localmente; validações de interface, operação diária e usuário real permanecem abertas.


## Ajuste técnico TP5 — B05 / RF05, RF06, RNF04

A API exige UUID por confirmação. A chave é vinculada ao usuário e aos itens e gravada na mesma transação da venda. Repetir a chave com os mesmos itens retorna a venda original; reutilizar com itens diferentes ou sem chave válida gera erro. Os testes `test_B05_idempotent_http_retry` e `test_B05_invalid_request_id` verificam o comportamento. A especificação original permanece preservada; esta proteção complementa o critério de integridade.
