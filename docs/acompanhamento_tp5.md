# Relatório de acompanhamento — TP1 a TP5

## Métricas de engenharia e gestão

| Indicador | Evidência | Resultado |
|---|---|---|
| Backlog consolidado | TP3 | 8 itens, 6 essenciais |
| Implementação do MVP | TP4/TP5 | 6/6 (100% implementado, não 100% aceito) |
| Escopo total | TP5 | 6/8 (75%); B07 e B08 futuros |
| Burndown por marco | TP3 → TP4 → TP5 | 6 → 0 → 0 itens essenciais ainda não implementados; não representa aceitação |
| Throughput por entrega | TP4/TP5 | 6 itens de negócio implementados no TP4; 0 novos no TP5 (hardening e CI/CD) |
| Testes | TP4 → TP5 | 13/13 → 15/15; +2 testes (+15,4%) |
| Consulta RNF01 | TP4 → TP5 | 0,1646 s → 0,1041 s, máximo local em 5 consultas e 1.000 variações; meta 2 s |
| Pipeline | TP5 | Build, testes, pacote e smoke test aprovados localmente; publicação remota pendente |
| Validação de pessoas | TP1/TP2 | 2 atividades simuladas; 0 retornos externos confirmados |
| Usabilidade e backup | TP4/TP5 | RNF03 não medido com pessoas; recuperação aprovada, rotina de 24h não observada |

As quatro sprints de duas semanas são estimativas. Não existem registros completos de início/fim de cada item, nem pontos entregues por sprint real; cycle time e velocity não podem ser calculados com rigor. O burndown é por marco acadêmico, não diário. Para próximos ciclos, registrar início, revisão, testes e aceite de cada tarefa, medir tempo de ciclo em dias, throughput semanal e percentual de falhas de build. Não comparar as latências locais como prova de melhora de produção.

## Registro de riscos

Escala qualitativa de probabilidade e impacto: alta, média, baixa. Classificação estimada, não auditoria.

| Risco | P/I | Controle ou ação | Responsável proposto / estado |
|---|---|---|---|
| Venda duplicada por reenvio | Alta/Alta | UUID vinculado à transação e teste concorrente; interface mantém chave na sessão para a mesma seleção | Dev / mitigado parcialmente, reabertura da página ainda requer conferência |
| Acesso indevido e tentativas de login | Alta/Alta | Hash PBKDF2, permissões no servidor e sessão; antes de produção: TLS, rate limiting, revisão de contas, cookies Secure | Dev/administrador / produção pendente |
| Perda/exposição de dados | Média/Alta | Backup SQLite, teste de restauração; cópia criptografada externa, acesso restrito, agendamento e alertas de falha | Administrador / pendente operacional |
| Falhas da IA e regressões | Alta/Alta | Revisão de diff, testes, bloqueio de publicação em falha; teste visual e validação humana obrigatórios antes de operação | Dev/revisor / parcial |
| Dependências/automação comprometidas | Média/Alta | Permissão contents: read, lista explícita de arquivos; fixar SHAs de ações revisadas, proteger branch, verificar checksum | Mantenedor / parcial |
| Interface e desempenho real | Média/Média | Teste local de carga passou; executar roteiro visual e cronometrar venda em computador e celular | Usuário representativo / pendente |
| Valores extremos e indisponibilidade | Média/Média | Validação de entradas existente; impor limites de quantidade e tamanho, testar abuso, monitorar exceções | Dev / pendente |

## Governança e histórico

TP1: domínio de lojas de roupas, stakeholders, workshop simulado E1–E3, jornada J1–J5 e requisitos RF01–RF08/RNF01–RNF05. TP2: arquitetura monolítica, módulos, catálogo com atalho para venda, revalidação do saldo e transação atômica; revisão de cenário simulada. TP3: MoSCoW, critérios rastreáveis, B01–B06 MVP e B07–B08 futuros, quatro sprints planejadas. TP4: Python/SQLite/HTML/CSS/JS, valor e custo de atraso, 13 testes locais, revisão de busca Unicode, duplo clique e backup; histórico em evidencias/historico_git.txt. TP5: idempotência no servidor (B05), 15 testes, pacote reproduzível pelo script, workflow GitHub Actions e registro consolidado de riscos.

Políticas propostas: IA auxilia na geração e revisão, mas não autoriza merge nem publicação de código crítico sem revisão humana. O mantenedor deve exigir PR e build verde; alterações de acesso, estoque, vendas, banco, backup e workflow precisam de revisão específica, testes e plano de recuperação. Sem aprovação de usuários e verificações de segurança, não colocar em produção. Não enviar senhas ou dados reais a modelos nem ao Git; separar demonstração de produção. O proprietário valida mudanças no escopo e prioriza riscos. Monitorar execução do Actions, falhas de backup e registros de incidentes. A cada nova entrega, registrar decisão, motivação, requisito, responsável, evidência e estado. Em incidentes, interromper distribuição, preservar dados, reverter código com backup e retestar.
