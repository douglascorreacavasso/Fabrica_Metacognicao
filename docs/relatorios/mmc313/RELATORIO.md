# Revisão MMC 31.3.0 — relatório verificável

## Causa do incidente relatado

O build 31.2 usava PyInstaller 6.12.0, que rejeita Python 3.14. O script antigo também exigia Inno Setup antes de oferecer um caminho de execução por código-fonte e misturava a compilação de desenvolvimento com o uso final. Revisão: PyInstaller 6.22.3 (suporte declarado a 3.14), seleção de Python compatível, venv, wheels, pip check, imports de runtime, instalação/execução/verificação separadas e WinGet para falta de Python/Inno quando disponível. O compilador não é requisito do beta tester quando houver pacote nativo. A validação real do resolvedor Windows 3.14 foi adicionada à CI e permanece pendente neste ambiente.

## Correções adicionais

- Raiz plana no ZIP; index.html, index.js, install.html e arquivos GitHub no primeiro nível. Downloads específicos da release, escolha manual quando arquitetura ambígua, rejeição de ativos ausentes, rascunhos e URLs divergentes. Matriz de builds Windows x64 / Linux x64 / macOS Intel e ARM, assinatura/verificação futura, publicação só após quatro verificações de instalação.
- Teste local Windows usa identificador distinto e diretório temporário, sem atalhos da instalação real. A CI limpa verifica instalador de produção. A execução do projeto extraído não abre silenciosamente uma versão anterior instalada. Verificar não instala dependências.
- Proteção de exportações contra sobrescrita do SQLite, arquivos analisados e fontes em pastas; JSON escrito atomicamente, sem NaN; estado de reexecução da aula corrigido; navegação opcional preservada; logs de inicialização e verificação; comandos em duas linhas para telas menores.
- Durante a revisão, foi detectada e corrigida falha de sintaxe YAML de um comando contendo `:`, antes do empacotamento. A primeira asserção da dinâmica falhou por comparação de tipo Tcl/string; o teste foi ajustado para comparar o estado efetivo. A dinâmica depois passou.

## Resultados efetivamente executados

| Bancada | Ciclos | Execuções de perfis | Falhas finais |
|---|---:|---:|---:|
| Motores (21 perfis, 4 faixas disjuntas de 25 mil) | 100.000 | 2.100.000 | 0 |
| Políticas de distribuição, interface, exportação | 100.000 | 400.100 | 0 |
| JavaScript: plataforma, release, repositório | 100.000 | 300.000 | 0 |
| Total das três bancadas | 300.000 | 2.800.100 | 0 |

Cada bancada percorre 100 mil iterações; os perfis são funções de testes determinísticas, não LLMs independentes. Os 100 testes de atomicidade são incluídos nos 400.100. Não foram executadas 100 mil instalações nativas. Relatórios JSON com contagens por perfil e falhas estão nesta pasta.

- 53 testes unitários/integração (46 anteriores + 7 de distribuição) passaram.
- Autoteste real Linux/Xvfb: nove cenários, 47 verificações, análise e navegação com preservação de sessão.
- 100 ciclos reais de redimensionamento e navegação na janela Linux (400 alternâncias), reexecução de cenário e preservação de sessão; captura `interface-linux.png`.
- Validação estática: YAML carregado, sintaxe JS e shell, compilação Python, links locais HTML. Testes JS de seleção de release usam respostas artificiais, não downloads reais. Playwright/Chromium bloqueado por política (`ERR_BLOCKED_BY_ADMINISTRATOR`), portanto responsividade em navegador ainda não homologada.
- Núcleos simbólicos e arquivos históricos preservados; não foram publicados no GitHub.

## Limites da entrega

Ambiente Linux, Python 3.13.5, sem PowerShell/Windows, macOS ou Inno Setup. Tentativa de instalar PyInstaller 6.22.3 aqui falhou: repositório local de pacotes não disponibilizou o wheel. Portanto nenhum `.exe`, `.deb` ou `.pkg` de produção foi compilado, instalado ou assinado. Não há binários fictícios. A automação nativa está preparada, não executada. Instalação em computadores reais, disponibilidade de codecs, aparência do ícone na barra de tarefas Windows, notarização e dependências completas dos pacotes ainda precisam passar em cada plataforma. Alvos inicialmente limitados a Windows x64, Linux Debian/Ubuntu x64 e macOS 15+ Intel/ARM; não há garantia de todas as distribuições/arquiteturas. A execução pelo código-fonte depende de Python/Tk e rede para dependências, enquanto a distribuição futura será congelada. Não houve nova auditoria científica de desempenho semântico nem integração com Nerael.

## Referências técnicas consultadas

- https://pypi.org/project/pyinstaller/6.22.3/ — suporte de Python, inclusive 3.14.
- https://www.pyinstaller.org/en/stable/ — compilação nativa por plataforma.
- https://www.pyinstaller.org/en/stable/usage.html — limitações de bibliotecas de sistema Linux e empacotamento macOS.
- https://jrsoftware.org/inno-setup/downloads — WinGet para Inno 6.
- https://jrsoftware.org/inno-setup/documentation/topic_iconssection.htm — ícones e AppUserModelID.
- https://docs.github.com/en/actions/reference/runners/github-hosted-runners — runners de build.
