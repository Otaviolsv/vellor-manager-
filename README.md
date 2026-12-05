# Vellor Manager — TP5

MVP local e publicação automatizada do projeto de Engenharia de Produto de Software e Inovação, baseado no TP3. Aplicação web monolítica com Python 3.10+ (biblioteca padrão), SQLite, HTML, CSS e JavaScript. O servidor foi destinado apenas a demonstração local, não à produção.

## Executar no Windows

1. Instale Python 3, extraia o ZIP e abra o terminal na pasta que contém `app.py`.
2. Execute `py app.py --demo` (ou `python app.py --demo`).
3. Acesse http://127.0.0.1:8000. Se a porta estiver ocupada: `py app.py --demo --port 8001`.

Contas **exclusivamente para demonstração**, criadas somente se o banco estiver vazio:

| Perfil | Usuário | Senha |
| --- | --- | --- |
| Administrador | admin | VellorAdmin123! |
| Funcionário | funcionario | VellorLoja123! |

O catálogo de demonstração possui uma camiseta preta M com uma unidade e uma branca G com cinco. Use a conta de funcionário para pesquisar a preta M, iniciar a venda, solicitar duas unidades, observar o bloqueio, corrigir para uma e confirmar. O saldo deve ficar zero. O administrador pode cadastrar e editar produtos e lançar entradas/ajustes. Para reiniciar os dados de demonstração use outro arquivo: `py app.py --demo --db exemplo2.db --backup-dir backups2`.

Para criar contas sem dados de demonstração: `py app.py --create-user admin --username gestor` (senha informada no terminal, mínimo 12 caracteres); crie o funcionário da mesma maneira com `employee`. Depois execute `py app.py`. Não exponha o servidor na internet; não há TLS, rate limiting ou endurecimento de produção.

## Testes

`py -m unittest discover -s tests -v`

Os testes criam bancos temporários, não alteram o banco de demonstração. `evidencias/testes.txt` contém o resultado efetivamente executado. O log de revisão registra a falha de busca Unicode antes e a aprovação depois. O teste de navegador opcional `tests/browser_check.py` usa Playwright e Chromium; instale Playwright, forneça a variável `CHROMIUM_PATH` com caminho do Chrome/Chromium e execute `py tests/browser_check.py`. O ambiente de entrega bloqueou a navegação em localhost (log em `evidencias/navegador.txt`); a aprovação visual e o teste humano de usabilidade ainda não foram realizados. JavaScript foi verificado com `node --check` e os testes HTTP foram executados em loopback.

## Backup

Ao iniciar o servidor, a rotina verifica uma vez por hora se existe cópia do dia; registra sucesso ou falha no terminal. O caminho padrão é `backups/`. Enquanto o servidor estiver desligado não há execução automática. Para executar manualmente ou agendar externamente: `py backup.py daily vellor.db backups`. Para recuperar sem sobrescrever o banco ativo: `py backup.py restore backups/vellor-AAAA-MM-DD.db restaurado.db`. A data deve corresponder a uma cópia existente. A cópia é local; proteção fora do dispositivo e monitoramento ficam para operação futura.

## Documentação acadêmica exigida

- [backlog/](backlog/README.md): backlog consolidado e priorizado, com [especificações estruturadas](backlog/especificacoes.md) e critérios de aceitação.
- [sprints/](sprints/README.md): cronograma inicial, critérios de priorização e situação do incremento.

## Artefatos

- `core.py`: banco e regras de B01 a B05; `app.py`: API HTTP, autenticação e autorização; `index.html`: navegação e interface; `backup.py`: B06.
- `ESPECIFICACAO.md`: critérios do TP3, prioridades e rastreabilidade.
- `tests/test_increment.py`: testes automatizados.
- `evidencias/`: logs reais de testes e revisão; `historico_git.txt`: histórico local.
- `../vellor_manager.bundle`, quando presente: repositório Git portátil. Para recuperar histórico, execute `git clone vellor_manager.bundle vellor_manager_git` no diretório que contém o bundle.

B07 (histórico visível) e B08 (alertas) não foram implementados. O workflow de CI/CD do TP5 está preparado; sua primeira execução remota ainda precisa ser confirmada. A consulta, as regras de negócio e a persistência foram testadas localmente; a aceitação por usuário real e implantação de produção não foram concluídas.


## TP5: integração e entrega contínua

- [Pipeline e publicação](docs/pipeline.md)
- [Relatório de acompanhamento, riscos e governança](docs/acompanhamento_tp5.md)
- [Log local do pipeline](evidencias/pipeline_local_tp5.txt)

Com Python 3.13 e Node.js 22 instalados, execute `python scripts/pipeline.py` (ou `py scripts/pipeline.py`). O pipeline compila os módulos, verifica a sintaxe JavaScript, roda os testes e gera `dist/vellor-manager.zip` e `dist/SHA256SUMS.txt`. O workflow publica esses arquivos no GitHub Actions em pushes bem-sucedidos na branch main ou master. Não há implantação pública do servidor.

B05 agora exige um identificador UUID por solicitação de venda na API. A mesma chave, para o mesmo usuário e os mesmos itens, devolve a venda original, sem repetir a baixa. A interface reutiliza a chave ao tentar novamente a mesma seleção na sessão atual. A recuperação após recarregar a página ou mudar os itens depois de uma resposta perdida ainda exige conferência manual. Faça backup do banco antes da atualização: a nova tabela é criada automaticamente sem apagar os registros existentes.
