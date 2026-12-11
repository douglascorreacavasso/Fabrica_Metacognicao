# Instalação local — MMC 31.2.0

## Windows x64 (distribuição prevista)

Windows 10/11 x64 é o alvo de distribuição; a compilação automatizada utiliza Windows Server 2022. Ainda não houve homologação em máquina física com Windows 10/11.

A release deve conter `MMC-Setup-x64.exe`, `SHA256SUMS.txt` e relatórios de autoteste. Baixe apenas da seção Releases do repositório oficial. Compare o hash no PowerShell:

```powershell
Get-FileHash .\MMC-Setup-x64.exe -Algorithm SHA256
```

Abra o instalador, escolha o destino e opcionalmente o atalho de área de trabalho. A instalação padrão será em `%LOCALAPPDATA%\Programs\MMC`. O atalho executa `MMC.exe`. Não é necessária a instalação separada de Python quando o pacote congelado estiver publicado. A desinstalação é feita pelos aplicativos instalados do Windows e não deve excluir a memória em `%USERPROFILE%\.mmc29`.

Se ainda não houver release, use o código-fonte ou compile o instalador. Não existe download de binário válido antes da compilação. Assinatura digital não configurada.

## Código-fonte

Windows: instale Python 3.11/3.12 x64 com Tk e launcher `py`; extraia o ZIP e execute `app\iniciar_windows.bat`. Linux/macOS: instale Python e Tk, execute `sh app/iniciar_linux_mac.sh`. Internet pode ser necessária para dependências iniciais. Codecs variam por sistema.

## Compilar no Windows

Instale Python 3.12 x64 e Inno Setup 6.3.3. Na raiz, execute PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build-windows.ps1
```

O script instala dependências, executa testes, congela o aplicativo, executa um autoteste do EXE, compila o instalador, instala em diretório temporário, repete o autoteste e desinstala. O resultado final é `release/MMC-Setup-x64.exe`, acompanhado de checksums e relatórios. A política Bypass vale somente para o processo invocado; não modifique a política global.

## Atualização e recuperação

Faça backup privado de `~/.mmc29/memoria.sqlite` com o programa fechado. Mantenha o instalador anterior até verificar a nova versão. Não apague o banco para corrigir falhas de inicialização. Use uma cópia para investigação. Para suporte, envie versão, plataforma e mensagem de erro sanitizada.

## Revisão 31.2.0

A raiz oferece `GERAR_INSTALADOR_WINDOWS.bat`: no Windows com Python 3.12 x64 no PATH e Inno Setup 6 instalado, execute-o para compilar e validar a distribuição. A opção preferida para distribuição é a workflow Windows installer do GitHub, que realiza instalação silenciosa, autoteste e desinstalação. O beta tester usa somente o instalador publicado, não precisa executar scripts. O AppUserModelID do processo e dos atalhos é `Douglas.Cavasso.MMC.Desktop`. A configuração segue https://learn.microsoft.com/en-us/windows/win32/shell/appids e https://jrsoftware.org/inno-setup/documentation/topic_iconssection.htm; a aparência da barra de tarefas precisa de verificação visual no Windows. Leia também GUIA_BETA.md.
