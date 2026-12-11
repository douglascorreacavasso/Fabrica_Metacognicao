# MMC 31.3.1 — revisão direcionada do bootstrap

## Causa
O log de Windows enviado pelo desenvolvedor mostra Python 3.12 selecionado, dependências satisfeitas, `pip check` aprovado e falha posterior em `python -c`: as aspas internas da chamada `print` não foram preservadas pelo Windows PowerShell 5.1. Referência: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_parsing?view=powershell-5.1 . O diagnóstico é baseado no log e na linha efetivamente encontrada em `scripts/windows-common.ps1`.

## Correções
Preflight em arquivo Python, sem código inline em scripts PowerShell. Verificação de base e runtime por código de saída; caminho do interpretador obtido sem `-c`; reuso de venv válido; recuperação de diretório de venv incompleto por renomeação; execução/verificação do código da pasta; autoteste opcional do executor para CI. A CI passa a testar o fluxo completo de fonte no Windows PowerShell 5.1 (3.12 e 3.14), em caminho com espaços. Os motores e design foram preservados.

## Resultados obtidos localmente (Linux)
- 58 testes unitários e de integração aprovados, incluindo cinco novas regressões; importações reais verificadas em caminho com espaços.
- Autoteste gráfico Xvfb, nove cenários e 47 verificações, navegação e preservação de sessão: aprovado.
- 100.000 ciclos de políticas de distribuição: 400.100 verificações aprovadas, zero falhas.
- 100.000 ciclos de funções de download JavaScript: 300.000 verificações aprovadas, zero falhas.
- Compileall, análise YAML estrutural e sintaxe dos scripts POSIX aprovados.

## Limites
Os ciclos não são instalações nativas ou agentes LLM independentes. O Windows PowerShell 5.1 não está disponível neste ambiente Linux. A CI Windows foi configurada, mas não executada nesta sessão. Não há instalador Windows/macOS compilado ou homologado neste ZIP. As versões de bibliotecas usadas em Linux constam do relatório smoke; não são as mesmas do log Windows. Não houve publicação no GitHub.
