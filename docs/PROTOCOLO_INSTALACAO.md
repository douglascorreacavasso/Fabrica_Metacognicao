# Protocolo de instalação resiliente — MMC 31.3.3

**Estado: REPROVADO PARA DISTRIBUIÇÃO PÚBLICA até homologação nativa.** Este protocolo também pode orientar as outras fábricas, mas cada uma precisa de seus próprios testes, manifesto de dependências e instalador. Não é uma certificação de produtos não auditados.

## 1. Rotas de instalação

Preferência: pacote nativo da release exata, com runtime e dependências incorporados; conferir SHA-256 e procedência. O usuário final não precisa instalar Python/Inno/C#/Java. O código-fonte é uma alternativa de desenvolvimento. Plataformas alvo: Windows 10/11 x64, Ubuntu 22.04+ / Debian compatível x64, macOS 15+ ARM64 e Intel. Outros sistemas/arquiteturas não são homologados; não escolher pacote por aproximação.

### Recuperação implementada no código-fonte

1. Verificar se o ambiente isolado existente importa as bibliotecas, satisfaz os requisitos e passa `pip check`. Para execução, exigir autoteste do aplicativo quando o código muda; para instalação, executar novamente os nove cenários e a navegação. Nunca confiar apenas no fato de `pip install` retornar zero.
2. Procurar Python padrão de 64 bits, sem free-threading, versões 3.12, 3.13, 3.14 e 3.11. Validar Tk, venv e ensurepip. No Windows, procurar diretórios conhecidos, launcher `py`, PATH e registro (na camada Python). `MMC_PYTHON` permite selecionar explicitamente um intérprete, sem troca silenciosa.
3. Por candidato, tentar as seguintes rotas, sem repetição de pares candidato/perfil numa chamada: (a) wheelhouse local com OpenCV headless; (b) wheelhouse local com OpenCV completo; (c) resolução normal; (d) resolução sem cache; (e) restrições alternativas para Python anterior a 3.13; (f) OpenCV completo, sem misturar as duas variantes. Todas dentro dos respectivos manifestos. O pip consulta a origem configurada para encontrar versões compatíveis e resolve as dependências em conjunto. Não desabilitar TLS, não usar `--no-deps`, não compilar bibliotecas C a partir do código-fonte, não fazer downgrade fora da faixa permitida.
4. Se a preparação falhar, criar um ambiente limpo para a rota seguinte. Isolar tentativas, usar limite de tempo por subprocesso e registrar o motivo. Ao esgotar as rotas, restaurar o ambiente anterior quando existente e retornar erro. Um lock do sistema operacional impede duas preparações concorrentes e é liberado ao morrer o processo. Um journal atômico permite restaurar a venv anterior após interrupção; o arquivo de lock persistente não deve ser apagado durante a execução. Não apagar a memória da aplicação.
5. No Windows, se as rotas disponíveis falharem, o script pode tentar os quatro pacotes Python oficiais do WinGet por usuário e verificar a instalação mesmo após retorno não zero. A ausência de WinGet é um bloqueio explícito. A instalação por fonte não precisa de Inno Setup. O build pode procurar Inno e recorrer ao WinGet e Chocolatey quando presentes. Os scripts não baixam executáveis de sites desconhecidos.
6. Linux Debian/Ubuntu e macOS: `INSTALAR_LINUX_MAC.sh` tenta a instalação e oferece o gerenciador apt ou Homebrew já disponível, mediante confirmação. Não instala Homebrew automaticamente e não assume que todas as distribuições Linux usam apt. O pacote nativo é preferível.
7. Somente depois de validar versão, importações, dependências, interface, modos de trabalho e aula, declarar o ambiente verificado. Falha de inicialização gera log; não abrir uma versão antiga sem aviso.

## 2. Matriz de contornos

| Falha | Contorno | Limite |
|---|---|---|
| Python ausente / 32 bits / free-threaded / Tk ausente | Outro candidato; WinGet ou gerenciador existente | Sem gerenciador nem runtime, bloquear |
| PyInstaller incompatível | Manifesto de build atualizado e candidato seguinte | Compilação nativa necessária |
| Wheel indisponível / conflito NumPy-OpenCV | Resolução conjunta, cache limpo, restrição compatível, outro Python | Sem resolver não abrir |
| Rede interrompida | Reutilizar ambiente válido ou wheelhouse; tentativas limitadas | Offline sem dependências não é recuperável |
| Cache corrompido | Nova resolução sem cache | Nunca ignorar TLS |
| Venv corrompida | Ambiente limpo, backup/rollback | Não apagar arquivos pessoais |
| Aspas / caminhos com espaços e acentos | Argumentos estruturados via subprocess; sem `python -c` em PowerShell | Validar no Windows real |
| Processo não iniciou / timeout / código nulo | Falha explícita, registrar, tentar outra rota quando aplicável | Não transformar código desconhecido em sucesso |
| HTML com texto corrompido | UTF-8 explícito, meta charset, teste de versões e caracteres | Revisar cada projeto; não substituir bytes indiscriminadamente |
| Instalação anterior / memória real | Separação de ambientes e teste com identidade isolada | Homologar atualização nativa e preservação |
| Pacote de outra arquitetura | Não escolher automaticamente se ambíguo | Exigir opção correta |
| Gatekeeper / SmartScreen / assinatura | Assinatura e notarização na distribuição final | Não orientar desativação de proteções |
| Falta de espaço / permissão / política corporativa | Log e diagnóstico; usuário/administrador resolve | Não contornar restrições de segurança |

## 3. Critérios de liberação obrigatórios

- Windows: máquinas limpas Windows 10 e 11, sem Python, com Python 3.12 e 3.14 preexistente, PATH alterado, usuário sem administrador, caminhos Unicode e espaços, atualização, instalação portátil, interrupção de rede, disco cheio e desinstalação. Testar o instalador real e o EXE instalado, ícones e barra de tarefas.
- Linux: Ubuntu 22.04 e sistemas declarados compatíveis, dependências ausentes, apt com e sem rede, execução gráfica, instalação/desinstalação e atualização. Outras distribuições exigem pacote/teste próprios.
- macOS: Intel e Apple Silicon, instalações limpas, Gatekeeper ativo, assinatura/notarização válida, abertura do app e atualização. O pacote não assinado não é distribuição final.
- Todos: nove cenários, navegação opcional, verificação de versão, preservação da memória, SHA-256 e documentação.
- O GitHub Actions compila e testa os quatro alvos; publicação automática por tag está desativada. Somente após homologação, revisão de licenças, assinatura e autorização do autor, executar fluxo manual na tag com `publish_release=true`. A aprovação manual não substitui os testes físicos.

## 4. Evidências da revisão

`docs/relatorios/mmc3132/`: resultados do seletor de recuperação, regressões, autoteste Linux, interface, seleção de downloads e testes unitários. Os 100 mil ciclos de recuperação injetam resultados simulados no seletor real. Casos sem rota válida são encerramentos corretos, não instalações bem-sucedidas. Não foram executadas 100 mil instalações físicas. Nenhum instalador Windows/macOS foi compilado ou executado nesta revisão. Na revisão 31.3.3 houve instalação limpa por código-fonte em Linux Debian 13 x64, usando wheels de teste reconstruídos de arquivos locais verificados, sem rede. Isso não equivale a homologação do .deb oficial. Ver relatório 31.3.3.

## 5. Referências

- pip, resolução de dependências e constraints: https://pip.pypa.io/en/stable/cli/pip_install/
- pip, formatos binários: https://pip.pypa.io/en/stable/cli/pip_download/
- WinGet, instalação: https://learn.microsoft.com/pt-br/windows/package-manager/winget/install
- WinGet, diagnóstico: https://learn.microsoft.com/windows/package-manager/winget/troubleshooting
- Python no Windows: https://docs.python.org/3.11/using/windows.html

## 6. Diagnóstico para suporte

Enviar a versão, sistema e arquitetura, etapa que falhou, código de saída e trecho relevante de `logs/recovery-*.json` (remover dados pessoais, credenciais e URLs privadas). Não enviar banco de memória, senhas ou o conteúdo das fontes analisadas. Logs locais não são enviados automaticamente.
