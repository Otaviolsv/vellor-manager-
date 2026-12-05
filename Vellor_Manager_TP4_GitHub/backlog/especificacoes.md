# Especificações estruturadas

Base: TP3, exercício 2. Os critérios abaixo representam o comportamento esperado, não uma declaração de aprovação integral. Os resultados do TP4 estão em [ESPECIFICACAO.md](../ESPECIFICACAO.md) e na pasta [evidencias](../evidencias/).

## B01 — Autenticação e permissões

**História:** Como usuário da loja, quero acessar o sistema de acordo com meu perfil para utilizar somente as funções que tenho autorização.

**Critérios de aceitação:**
1. Credenciais válidas liberam a página inicial; credenciais inválidas geram mensagem de erro.
2. O administrador pode cadastrar produtos e realizar operações administrativas; o funcionário pode consultar produtos e registrar vendas. Movimentações de estoque exigem autorização.
3. O servidor bloqueia acessos indevidos mesmo por URL direta, armazena senhas com hash seguro e invalida a sessão após logout.

**Fonte:** RF01, RNF02, E1 e divisão de perfis do TP2.

## B02 — Cadastro de produtos

**História:** Como administrador, quero cadastrar e editar as peças da loja para manter o catálogo organizado.

**Critérios de aceitação:**
1. O cadastro aceita nome, categoria, preço, cores e tamanhos.
2. Campos obrigatórios vazios e preços negativos são rejeitados.
3. Após salvar ou editar um produto válido, os dados aparecem corretamente no catálogo, com suas variações.

**Fonte:** RF02, E2, J1 e área de produtos do TP2.

## B03 — Movimentação de estoque

**História:** Como usuário autorizado, quero registrar entradas e ajustes para manter a quantidade de cada variação atualizada.

**Critérios de aceitação:**
1. A entrada de três unidades em uma variação com saldo de duas resulta em cinco.
2. Um ajuste válido altera somente a variação selecionada.
3. Operações que resultem em saldo negativo ou sejam realizadas sem autorização são bloqueadas.

**Fonte:** RF03, E1, E2, J2, RNF04 e área de estoque do TP2.

## B04 — Consulta de produtos

**História:** Como funcionário, quero pesquisar uma peça e verificar sua disponibilidade para atender o cliente sem precisar consultar outras ferramentas.

**Critérios de aceitação:**
1. A pesquisa permite filtros por nome, cor e tamanho, apresentando a quantidade de cada variação.
2. A opção de iniciar uma venda pelos detalhes leva a variação escolhida à tela de venda.
3. A consulta responde em até 2 segundos em ambiente de teste com até 1.000 variações e 5 usuários simultâneos.

**Fonte:** RF04, RNF01, RNF03, E2, E3, J1, J2 e atalho identificado no TP2.

## B05 — Registro de vendas e baixa automática

**História:** Como funcionário, quero registrar uma venda e atualizar o estoque automaticamente para evitar retrabalho e divergências nas quantidades.

**Critérios de aceitação:**
1. O sistema aceita itens com quantidade positiva, calcula o total e registra quantidade, preço e data.
2. Antes de confirmar, verifica novamente o saldo. Com uma unidade disponível e solicitação de duas, bloqueia a venda sem alterar o estoque ou apagar os itens selecionados.
3. Ao corrigir para uma unidade e confirmar, registra a venda e deixa o saldo zerado.
4. O registro da venda e a baixa ocorrem na mesma transação. Se uma operação falhar, nenhuma alteração permanece. Em duas vendas simultâneas da última unidade, somente uma pode ser confirmada.
5. A interface apresenta mensagens de erro ou sucesso, funciona em computador e celular e permite consultar uma peça e concluir uma venda simples em até 1 minuto após orientação inicial (RNF03).

**Fonte:** RF05, RF06, RNF03, RNF04, E2, E3, J3, J4 e revisão simulada do TP2, exercício 4B.

## B06 — Backup e recuperação

**História:** Como proprietário, quero que os dados sejam protegidos contra perdas para não comprometer as operações da loja.

**Critérios de aceitação:**
1. A rotina gera um backup a cada dia e permite verificar se a execução foi concluída.
2. Antes da entrega do MVP, uma cópia é restaurada em ambiente de teste, com conferência dos registros de produtos, estoques e vendas.

**Fonte:** RNF05, E1 e decisão de manutenção interna do TP2.

## B07 — Histórico de vendas (futuro)

**História:** Como proprietário, quero consultar as vendas realizadas em determinado período para acompanhar o desempenho da loja.

**Critérios de aceitação:**
1. O administrador seleciona um período e visualiza as vendas confirmadas, as datas e o total correspondente.
2. O valor apresentado corresponde à soma das vendas do intervalo selecionado.
3. Quando não há registros, o sistema informa que nenhuma venda foi encontrada.

**Fonte:** RF07, E1, J5 e histórico previsto no menu de vendas do TP2.

## B08 — Alertas de estoque baixo (futuro)

**História:** Como proprietário, quero identificar as variações com poucas unidades disponíveis para planejar a reposição de mercadorias.

**Critérios de aceitação:**
1. A área de estoque destaca as variações com saldo igual ou inferior ao limite definido.
2. Para o primeiro teste, o limite proposto é de três unidades, sujeito à confirmação do proprietário. Com esse limite, um saldo de três gera alerta e uma entrada que eleve o saldo para quatro elimina o alerta.

**Fonte:** RF08, E1, J5 e alertas previstos na área de estoque do TP2.

## Requisitos não funcionais

RNF01: B04; RNF02: B01; RNF03: B04 e B05; RNF04: B03 e B05; RNF05: B06. Segurança e usabilidade também devem ser consideradas nos módulos complementares.
