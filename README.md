# Fábrica de Metacognição — MMC 31.3.4 (candidata)

![Identidade MMC](assets/logo.png)

**Autor e idealizador:** Douglas Corrêa Cavasso.  
**Contato:** [douglas.cavasso@gmail.com](mailto:douglas.cavasso@gmail.com).  
**Finalidade:** laboratório desktop independente para pesquisa de metacognição de dados, aprendizagem e memória de IA, preparando integração futura ao Nerael.

## Começar

Acesse a [página do projeto](index.html) ou [instalação](install.html). O botão de download identifica o sistema/arquitetura quando o navegador os informa; se forem ambíguos, oferece escolha explícita. O site não executa a fábrica. Os downloads só apontam para arquivos realmente presentes na release pública correspondente.

| Sistema alvo | Pacote da release |
|---|---|
| Windows 10/11 x64 | `MMC-Setup-x64.exe` (instalador); `MMC-Portable-x64.zip` (pasta executável inteira) |
| Ubuntu 22.04+ x64 / Debian compatível | `MMC-Linux-x64.deb` |
| macOS 15+ Apple Silicon | `MMC-macOS-arm64.pkg` |
| macOS 15+ Intel | `MMC-macOS-x64.pkg` |

**Estado desta entrega: NÃO HOMOLOGADA PARA DISTRIBUIÇÃO PÚBLICA.** código-fonte, scripts e automação preparados. Os binários nativos não estão presentes neste ZIP: a execução disponível foi Linux com Python 3.13, sem PyInstaller instalável, Windows, macOS ou Inno Setup. A workflow `Desktop installers` compila e verifica em cada plataforma e só permite publicação manual autorizada depois de todas as etapas passarem. A distribuição não está assinada/notarizada. Não trate a preparação como homologação. A instalação por release inclui Python, Tk, NumPy, Pillow, SoundFile, OpenCV e demais componentes coletados pelo empacotador; o gerenciador Linux resolve bibliotecas do sistema. Não precisa instalar Java, C#, compiladores ou JSON separadamente.

### Uso imediato pelo código-fonte (desenvolvimento)

No Windows, extraia o projeto e execute `INSTALAR_WINDOWS.bat` e depois `ABRIR_PROGRAMA_WINDOWS.bat`. O script usa um Python compatível (3.11–3.14 padrão x64) e ambiente virtual isolado; se necessário, tenta versões 3.12, 3.13, 3.14 e 3.11 com WinGet. Internet e permissões podem ser necessárias. `VERIFICAR_WINDOWS.bat` verifica e, se necessário, tenta recuperar o ambiente de desenvolvimento. `GERAR_INSTALADOR_WINDOWS.bat` é somente para quem compila a distribuição; tenta instalar Inno Setup 6 via WinGet, caso necessário. Não confundir com o instalador do usuário final.

Linux/macOS: `sh INSTALAR_LINUX_MAC.sh` e `sh ABRIR_PROGRAMA_LINUX_MAC.sh` com Python 3.11–3.14 e Tk instalados. Para validar: `sh VERIFICAR_LINUX_MAC.sh`. A versão por código-fonte não substitui o pacote nativo. Veja [instalação e verificação](docs/INSTALACAO.md).

## O que faz

A fábrica recebe dados e observa a própria forma de analisá-los: identifica as modalidades, extrai características e evidências, aponta problemas, sintetiza planos de investigação e registra memória local. A meta futura é compreender, questionar, corrigir e consolidar conhecimentos sem alterar silenciosamente a memória original do Nerael.

| Frente | Capacidade atual |
|---|---|
| Texto | Métricas, trechos, recuperação lexical |
| Imagem | Dimensões, cores, contraste |
| Áudio e vídeo | Propriedades do sinal, quadros amostrados |
| Grafos / SQLite | Integridade referencial, componentes e inventário em leitura |
| Memória | Episódios, falhas, evidências e afirmações temporais |
| Receitas | Planos simbólicos por busca, pré-condições e limites |
| Motores | MFO, MRE, MRC, MCR e MMC preservados |

A análise de mídias ainda é estrutural/estatística, não interpretação semântica integral. Não há integração direta com Nerael, OCR/transcrição geral, nem execução autônoma de todas as receitas. A fonte de origem não é modificada pelo fluxo normal.

## Aprender é opcional

A tela inicial abre diretamente no programa normal, com análise, fontes, diagnóstico, evidências, receitas e memória. No topo: **Como funciona** e **Modo aula**. O modo aula inclui nove cenários de dados fictícios, execução real, critérios de validação e relatório para beta testers. A aula utiliza memória separada, preservando a sessão de trabalho. Veja [guia beta](docs/GUIA_BETA.md).

## Estrutura do repositório

```text
index.html / index.js / install.html  apresentação e downloads
README.md / AUTHORS.md / SECURITY.md / CHANGELOG.md / VERSION
INSTALAR_WINDOWS.bat / ABRIR_PROGRAMA_WINDOWS.bat / VERIFICAR_WINDOWS.bat
GERAR_INSTALADOR_WINDOWS.bat          compilação (desenvolvedor)
INSTALAR_LINUX_MAC.sh / ABRIR_PROGRAMA_LINUX_MAC.sh / VERIFICAR_LINUX_MAC.sh
app/                                  código e testes dos motores
assets/                               identidade e ícones ICO/ICNS/PNG
scripts/                              automação e bancadas
packaging/                            Inno, metadados, requisitos de build
.github/workflows/                    CI e releases multiplataforma
docs/                                 manuais, pesquisas e evidências
archives/                             base histórica (excluída do Git por padrão)
```

## Validação e publicação

Leia [relatório MMC 31.3](docs/relatorios/mmc313/RELATORIO.md) e [publicação no GitHub](docs/PUBLICACAO_GITHUB.md). Os ciclos executados são perfis de testes em código, não agentes LLM independentes. A homologação física em Windows/macOS e a assinatura dos instaladores estão pendentes. O repositório não contém licença aberta escolhida pelo autor; confirme direitos de redistribuição e licenças de dependências e materiais históricos antes de publicação. Não inclua bancos de usuários nem dados pessoais de teste.

### Protocolo de recuperação

[Protocolo completo](docs/PROTOCOLO_INSTALACAO.md) · [Relatório 31.3.3](docs/relatorios/mmc3133/RELATORIO.md). A publicação permanece bloqueada por padrão.


[Bancada CAIN R24 e evidencias](documentos/CAIN-R24-METHODS.md). A versao 31.3.4 foi instalada neste PC com prova de QA; a 31.3.3 permanece em backup tecnico. A distribuicao publica continua candidata.
