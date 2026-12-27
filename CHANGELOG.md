# 27/12/2026 • Candidato Windows / Windows candidate

- Cantos superiores arredondados na janela principal. [Verificação e limites](documentos/HOMOLOGACAO.md).
- Rounded upper corners on the main window. [Test scope](documentos/HOMOLOGACAO.md).

# MMC 31.3.3 — recuperação transacional e verificação de distribuição

- Fallback OpenCV completo em ambiente isolado; journal e lock do sistema operacional.
- Instalação limpa por fonte e executor testados em Linux; recuperação após interrupção real.
- Comprovantes de hash do pacote e teste do portátil na automação nativa.
- Repositório e scripts de seleção atualizados; teste de renderização Chromium com API simulada.
- Status: revisão de laboratório; não contém instaladores nativos homologados.

# MMC 31.3.2 — recuperação e bloqueio de publicação

- Recuperação por candidatos e perfis de dependências, verificação de versões, rollback e logs.
- UTF-8 explícito; correção da versão antiga no index.js.
- Verificação de execução e interface após atualização; instalação por fonte Linux/macOS.
- Publicação automática por tag desativada. Homologação nativa pendente.

# Revisão 31.2.0 — uso direto e modos opcionais

- Inicialização na área real de análise, sem tela inicial de aula.
- Dois botões no topo: Como funciona e Modo aula; retorno explícito sem reconstruir a área de trabalho.
- Indicadores reais, controles agrupados e acabamento visual.
- Cenários e motores anteriores preservados.
- Instalador Windows ainda depende de compilação e homologação.

# Revisão 31.1.0 — experiência para iniciantes

- Nova central desktop violeta/dourado, navegação e área avançada preservada.
- Guia dentro do aplicativo e nove cenários executáveis com memória isolada, critérios e relatório beta.
- Novo ícone em SVG, PNG e ICO; AppUserModelID consistente entre processo e atalhos Windows.
- Autoteste de instalação ampliado para cenários e fluxo guiado.
- Instalação Windows permanece pendente de compilação e homologação real.

# Histórico de versões

## 31.0.1 — Preparação para publicação
- Raiz organizada; documentação, páginas estáticas e identidade visual.
- Entrada desktop com autoteste, ícone multi-resolução e configuração de instalação Windows x64.
- CI de testes e fluxo de compilação, instalação silenciosa, autoteste, desinstalação e publicação de releases.
- Motores da 31 preservados. Nenhum novo benchmark de inteligência nesta revisão.

## 31.0 — Memória e síntese
- Índice lexical, evidências, vínculos declarados, paginação, DAG causal e síntese de receitas.
- Relatório original: 100 mil ciclos, 21 perfis, 2,1 milhões de execuções aprovadas.

## 30.0 — Receitas e reflexão
- Memória episódica, temporal, de falhas e variantes metodológicas.

## 29.0 — Dados multimodais
- Análise estrutural de mídias, grafos, SQLite, memória e interface local.

## 31.3.0 — distribuição, correção Python 3.14 e dinâmica
- PyInstaller 6.22.3; seleção de Python compatível, venv separada e resolução por wheels, WinGet quando necessário; separação de abrir, instalar, verificar e compilar.
- Página raiz index.html/index.js, seleção por sistema/arquitetura e verificação dos assets da release; matriz Windows/Linux/Mac com publicação bloqueada até teste dos pacotes nativos.
- Exportação JSON atômica protegendo fontes e memória; correção do estado de reexecução da aula, barra de comandos e navegação opcional.
- Novos ataques sobre políticas de distribuição, recuperação de dependências, estado de aula e detecção de downloads. Os binários nativos não foram compilados neste ambiente.

## 31.3.1 — correção do bootstrap no Windows PowerShell 5.1

- Substitui todas as sondagens Python `-c` dos scripts PowerShell por `app/runtime_check.py`, eliminando a passagem de aspas internas que causava `SyntaxError` após `pip check`.
- Preserva os ambientes virtuais existentes quando utilizáveis; verifica módulos de execução antes de gravar a marca de dependências.
- Verifica primeiro a versão por fonte da pasta atual; não usa inadvertidamente um executável instalado antigo.
- Adiciona regressões do preflight e CI com o PowerShell 5.1 real para instalação, executor e verificação, em caminho com espaços e com Python 3.12/3.14.
- Validação local Linux; execução dos scripts no Windows e geração dos instaladores nativos ainda não homologadas.
