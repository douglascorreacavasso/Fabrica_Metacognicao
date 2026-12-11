# Instalação e verificação — MMC 31.3.3

## Distribuição para o usuário final

O destino é um pacote nativo pré-compilado e autocontido, e não um script que exige que o usuário instale Python ou Inno Setup. Consulte `install.html` ou Releases. A versão 31.3.3 só ficará disponível depois da compilação e verificação nativa no GitHub Actions. O ZIP-fonte não contém binários e não promete que o fluxo remoto já passou.

1. Baixe o instalador correspondente ao sistema e arquitetura. Confirme sua origem e o SHA-256 de `SHA256SUMS.txt`.
2. Windows 10/11 x64: abra `MMC-Setup-x64.exe`. Por usuário, instalação padrão `%LOCALAPPDATA%\Programs\MMC`. Abra pelo menu Iniciar. O menu também contém **Verificar instalação MMC**. A pasta portátil ZIP deve ser extraída por inteiro; não copie apenas MMC.exe.
3. Ubuntu 22.04+ x64 / Debian compatível: `sudo apt install ./MMC-Linux-x64.deb`. O gerenciador de pacotes instala dependências de sistema; uma conexão pode ser necessária. Menu: Fábrica de Metacognição, ou `mmc`. Verifique pelo menu ou `mmc --verify-install`.
4. macOS 15+ (Intel ou Apple Silicon): selecione o `.pkg` correto (Sobre Este Mac). Abra o pacote pelo Installer, que pode solicitar autorização administrativa. A aplicação `MMC.app` ficará em Aplicativos. Verificação: `/Applications/MMC.app/Contents/MacOS/MMC --verify-install`. Não há assinatura de desenvolvedor Apple/notarização nesta entrega, portanto Gatekeeper pode impedir a instalação; não desative o Gatekeeper. A publicação pública depende também de revisão da assinatura e licenças.

Verifique o SHA-256 com `Get-FileHash .\MMC-Setup-x64.exe -Algorithm SHA256` no PowerShell, `sha256sum MMC-Linux-x64.deb` no Linux ou `shasum -a 256 MMC-macOS-arm64.pkg` no Mac. Compare com a linha correspondente do manifesto. A verificação interna executa os nove cenários reais, navegação e preservação de sessão, e grava `~/.mmc29/verificacao-instalacao.json` sem escrever no banco real. Um erro de inicialização gera `~/.mmc29/startup-error.log` quando possível.

## Desenvolvimento por código-fonte

Windows: extraia o ZIP em pasta gravável. Clique `INSTALAR_WINDOWS.bat` (ambiente virtual, resolução de dependências, testes de instalação) e `ABRIR_PROGRAMA_WINDOWS.bat` (abre a versão desta pasta). `VERIFICAR_WINDOWS.bat` verifica o aplicativo instalado ou o ambiente virtual existente. Não requer Inno Setup para executar código-fonte. Se não houver CPython padrão x64 3.11–3.14 com Tk, o script tenta instalar Python 3.12 por usuário via WinGet. Se WinGet ou rede não estiver disponível, há instrução de erro; não altera o Python global já instalado. O ambiente virtual usa wheels binários; falhas de disponibilidade interrompem o processo. O Python 3.14 relatado anteriormente não é compatível com o antigo PyInstaller 6.12; a versão 31.3 usa 6.22.3, que declara suporte a 3.14. O teste de resolução em Windows 3.14 foi incluído no CI, mas não rodado localmente.

Linux/macOS: CPython padrão 3.11–3.14 64 bits com Tk; `sh ABRIR_PROGRAMA_LINUX_MAC.sh`. Em Ubuntu, `sudo apt install python3 python3-venv python3-tk` pode ser necessário. Mac: Python oficial python.org ou equivalente com Tk. A execução por fonte não é o instalador nativo. A primeira instalação requer rede ou wheelhouse compatível previamente preparado.

## Compilar as distribuições

Use `GERAR_INSTALADOR_WINDOWS.bat` para criar o instalador em `release/`. O script usa Inno Setup 6 (busca em diretórios e registro; se ausente, tenta WinGet), venv isolada, testes unitários, PyInstaller, autoteste do executável, instalação e desinstalação temporárias com identidade distinta, e manifesto. Um build local testa instalador isolado; a CI limpa testa exatamente o binário de produção. Não publique se o processo falhar. A workflow `Desktop installers` realiza compilação Linux e macOS em suas plataformas respectivas, instalação e autoteste nativo, e bloqueia a publicação se alguma etapa falhar. `bash scripts/build-posix.sh` é a opção de desenvolvimento para compilar em Linux ou Mac, não instala pacotes automaticamente no sistema local; as verificações de instalação usam runners dedicados. Não existe compilação cruzada via PyInstaller.

## Atualização e desinstalação

Feche o programa e faça backup privado de `~/.mmc29` com a memória fechada. Desinstalação pelo Windows Apps, `sudo apt remove fabrica-metacognicao` no Linux, mover MMC.app para Lixeira no Mac. Não apague a memória. Arquivos de dados ficam fora da pasta de instalação. Em caso de falha, preserve relatórios e banco; envie mensagem de erro sanitizada ao desenvolvedor.

## Correção de instalação 31.3.1

Se a versão 31.3.0 exibir `SyntaxError: '(' was never closed` após `No broken requirements found`, atualize os arquivos do projeto para 31.3.1. O problema estava na passagem das aspas de `print("Runtime imports OK")` pelo Windows PowerShell 5.1, não nas dependências instaladas. Não é necessário reinstalar Python, Inno Setup ou apagar a memória para corrigir esse erro. É possível sobrepor o ZIP de atualização à raiz já extraída, preservando `.venv-runtime` e `.venv-build`. Execute `INSTALAR_WINDOWS.bat`, depois `ABRIR_PROGRAMA_WINDOWS.bat`. O novo preflight é um arquivo Python e retorna código de saída diferente de zero se uma biblioteca realmente falhar. Execute `VERIFICAR_WINDOWS.bat` para testar a versão da pasta atual. Os resultados da CI devem confirmar o comportamento em Windows antes de distribuir o instalador compilado.

## Recuperação 31.3.3
Consulte [PROTOCOLO_INSTALACAO.md](PROTOCOLO_INSTALACAO.md). Execute `INSTALAR_LINUX_MAC.sh` para instalação por fonte no Linux/Mac. Os scripts de recuperação não são instaladores nativos homologados.
