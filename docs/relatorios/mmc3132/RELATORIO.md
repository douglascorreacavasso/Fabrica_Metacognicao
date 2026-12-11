# Validação executada — MMC 31.3.2

- 66 testes unitários e de integração aprovados (`unit.log`).
- 100.000 cenários simulados de recuperação, 857.077 chamadas ao seletor: 37.893 rotas bem-sucedidas e 62.107 esgotamentos corretos; 0 divergências (`recovery.json`).
- 100.000 ciclos de detecção de download, 300.000 verificações, sem falhas (`downloads.json`).
- 100.000 ciclos de políticas de distribuição, 400.100 verificações, sem falhas (`distribution.json`).
- 1.000 ciclos de regressão dos motores, 21.000 verificações, sem falhas (`engines.json`).
- Autoteste real do aplicativo Linux x86_64, nove cenários, 47 verificações e preservação de sessão (`smoke-linux.json`).
- Interface real sob Xvfb: 400 alternâncias, 100 ciclos de navegação, três resoluções, reexecução da aula (`interface-dinamica.json`).
- Compilação Python e sintaxe shell aprovadas; YAML analisado estruturalmente.

Os testes de recuperação e seleção não equivalem a instalações nativas. Os testes reais do aplicativo utilizaram dependências já disponíveis em Linux. Windows PowerShell 5.1, WinGet, Inno Setup, instalador Windows, pacote macOS, assinatura e notarização e instalação limpa Linux não foram executados nesta revisão. A aprovação pública permanece negada. Não foi alterado o GitHub.
