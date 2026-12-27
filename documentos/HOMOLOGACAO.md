# Janela desktop • 27/12/2026

Ajuste de infraestrutura por Codex para Douglas Corrêa Cavasso. Revisão de código 1583773f3218f97923fec14880fd26aecb4e705e. Somente na branch de avaliação. Sem alteração de memória, módulos cognitivos ou formato dos dados.

No Windows 10, a janela Tkinter abriu em perfil de teste. Captura por PrintWindow e consulta da região externa por GetWindowRgn confirmaram os dois cantos superiores recortados e os inferiores preservados. Um ensaio independente da moldura verificou os quatro cantos, arraste, minimizar, maximizar, restaurar e entrega do evento de fechamento ao aplicativo. Não houve validação de instalador, de todos os monitores ou de todas as funções da MMC. Sem CI confirmada. Para retornar, usar a versão da branch original.

## English

Windows desktop frame candidate. The main Tkinter window was captured in an isolated profile on Windows 10. The two upper corners were clipped and the lower corners preserved. Installer, cross-monitor behavior and full application testing remain pending. No release or changes to cognitive modules.
