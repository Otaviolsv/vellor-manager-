# Pipeline de entrega contínua — TP5

O workflow `.github/workflows/ci-cd.yml` é acionado automaticamente em pushes e pull requests para main ou master; também pode ser iniciado manualmente. O runner Ubuntu prepara Python 3.13 e Node.js 22. O script `scripts/pipeline.py` executa, nesta ordem:

1. Build: compila módulos Python e verifica a sintaxe do JavaScript da interface com `node --check`.
2. Testes: executa `unittest discover`, incluindo regressão do TP4, permissões, saldo insuficiente, concorrência, idempotência, desempenho e recuperação. Erro interrompe o pipeline.
3. Empacotamento: gera ZIP com lista explícita de arquivos de execução e documentação, sem banco, backups ou arquivos de ambiente. Verifica integridade do ZIP e executa smoke test do código extraído (HTTP 200 na página inicial; HTTP 401 na API sem login). Gera SHA256SUMS.txt.
4. Publicação: em push ou execução manual na branch main/master, envia os arquivos de `dist/` a Actions > execução > Artifacts, associados ao SHA do commit e retidos por 30 dias. Pull requests executam a validação, sem publicar o pacote. Não há deploy de servidor em produção, opção de publicação permitida pelo enunciado.

O script foi executado localmente com sucesso; a publicação remota depende do primeiro commit no GitHub e da habilitação do Actions. Não existe evidência remota ainda. O log local está em `evidencias/pipeline_local_tp5.txt`.

## Como atualizar o repositório

Copie os arquivos deste projeto para o repositório já existente, preservando a pasta oculta `.github/workflows/`. Se usar o site, crie o arquivo `.github/workflows/ci-cd.yml` diretamente em Add file > Create new file caso o upload da pasta oculta não funcione. Use a branch principal e faça commit. Em Actions, abra Vellor Manager CI-CD, confira os passos aprovados e baixe o artifact. O ZIP dentro do artifact contém a aplicação, executada com `py app.py --demo`.

Para verificar o SHA-256 no Windows: `Get-FileHash .\vellor-manager.zip -Algorithm SHA256` no PowerShell; compare com SHA256SUMS.txt. Para reverter uma versão, faça revert do commit problemático via PR e publique novamente. Preserve o banco e faça backup antes de atualizar ou reverter; a nova tabela de idempotência é criada automaticamente. Não publique dados reais.

O workflow usa permissões somente de leitura para o conteúdo e não mantém as credenciais do checkout. As ações estão fixadas por versão principal; recomenda-se fixar SHAs completos revisados antes de produção. Configure proteção de branch e revisão humana no GitHub. Os artefatos expiram; arquive a versão aprovada em armazenamento autorizado ou release formal se necessário.

Referências técnicas: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax ; https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts ; https://github.com/actions/upload-artifact .
