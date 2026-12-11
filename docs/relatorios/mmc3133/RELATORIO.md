# MMC 31.3.3 — relatório de instalação e recuperação

**Status: versão de laboratório, não liberada para distribuição pública.** A versão 31.3.3 corrige mecanismos de instalação, execução e validação de pacotes. Não contém instaladores nativos compilados. O objetivo de homologação Windows/Linux/macOS integral não foi atingido.

## Testes efetivamente executados nesta revisão

Ambiente: Debian 13 x86_64, CPython 3.13.5, interface real Tk em Xvfb e Chromium. Testes locais sem Windows/macOS. Nenhum workflow remoto executado.

| Teste | Resultado | Evidência |
|---|---|---|
| Instalação limpa por fonte, diretório com acentos e espaços, venv inicialmente inexistente | Aprovada; primeira rota sem OpenCV headless falhou e fallback offline com OpenCV completo passou | linux-final-source.log, recovery-556154b8f1704b0e90fd250df132f77e.json |
| Executor público por fonte (ABRIR_PROGRAMA_LINUX_MAC.sh --self-test) | Aprovado; nove cenários e 47 verificações | linux-final-executor.json, linux-final-executor.log |
| Processo interrompido após mover venv real, parcial criada, recuperação da venv e preservação de arquivo sentinela em memória externa | Aprovado; journal removido, parcial removida, ambiente anterior revalidado | linux-interrupted-recovery.log, recovery-eb7f46cdf6264c908904b8b81faefe80.json |
| Testes unitários/de integração | 68/68 | unit.log |
| Ciclos de recuperação com falhas simuladas no seletor real | 100.000; 1.145.606 tentativas, 44.875 rotas viáveis recuperadas e 55.125 casos sem rota válida encerrados corretamente | recovery-bench.json |
| Seleção de downloads | 100.000 ciclos; 300.000 verificações, nenhuma divergência | download-bench.json |
| Políticas de distribuição, interface, exportação | 100.000 ciclos; 400.100 verificações, nenhuma divergência | distribuicao-bench.json |
| Regressão dos motores | 1.000 ciclos x 21 perfis; 21.000 verificações, nenhuma divergência | motores-regressao.json |
| Interface Tk real | 400 alternâncias, redimensionamento, preservação da sessão e reexecução da aula | interface-dinamica.json, interface-linux.png |
| Chromium: duas páginas, cinco configurações de navegador, dados de release simulados | 10 renderizações, responsividade e links aprovados | site-browser.json |

Os wheels do ensaio de instalação foram reconstruídos exclusivamente para teste local a partir dos arquivos instalados cujos hashes RECORD correspondiam; não são os arquivos originais obtidos de um índice de pacotes. O ensaio instalou dependências de verdade via pip em um novo ambiente isolado sem acesso à rede. A primeira rota usou manifesto headless sem wheel correspondente; a segunda usou o manifesto alternativo OpenCV completo. Esses fixtures não são redistribuídos e não demonstram a disponibilidade dos wheels oficiais em todos os alvos. O navegador inicialmente bloqueou a navegação HTTP local por política do ambiente; o teste final usa os documentos e recursos reais incorporados no Chromium e simula a API de release. Não realizou downloads reais.

## Correções

- Duas variantes OpenCV separadas, sem combinar distribuições que sobrescrevem o mesmo módulo. Se headless não estiver disponível, há rotas com OpenCV completo.
- Lock de sistema operacional recuperável após morte de processo e journal atômico de instalação. A venv original é preservada até a verificação da nova; dados da aplicação ficam fora da venv.
- Executor POSIX permite autoteste via argumentos e tenta candidato seguinte em caso de falha do controlador. Windows amplia caminhos/registro de Python, codificação explícita UTF-8 e encaminhamento de argumentos; essas mudanças em PowerShell não foram executadas em Windows nesta revisão.
- Repositório padrão da página corrigido para `douglascorreacavasso/Fabrica_Metacognicao`.
- A montagem da release passa a exigir comprovante do SHA-256 do pacote exato, do relatório de execução instalado e de remoção. O portátil Windows deve ser extraído e testado, não apenas compactado. O teste unitário usa fixtures artificiais; não equivale a homologação de binários reais. A workflow de build gera os comprovantes apenas depois das etapas nativas, mas não foi executada nesta revisão.

## Impedimentos concretos

O ambiente não contém PyInstaller, PowerShell, Wine, Inno Setup nem macOS; a tentativa de acessar pypi.org para obter o empacotador falhou por resolução de rede. O repositório GitHub identificado está vazio no momento da consulta; não foi feita publicação nem execução de CI remota. Não há certificados de assinatura/notarização fornecidos. A instalação por fonte em Linux passou, mas não há teste de instalação do .deb nativo em uma máquina limpa. Windows 10/11 e macOS Intel/ARM precisam de ambiente nativo, e a homologação de todas as versões/arquiteturas e situações de sistema não pode ser substituída por 100 mil simulações. O bloqueio de publicação permanece ativo.
