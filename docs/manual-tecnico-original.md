# Manual técnico histórico — MMC 29 a 31 (11/12/2026)

> Caminhos históricos: `PROGRAMA` agora é `app`; `BASE_ORIGINAL` está em `archives/`. Consulte INSTALACAO.md para a distribuição 31.0.1.

Versão incremental independente do Nerael. O pacote preserva o programa V28.1, os resultados históricos e a cópia original completa (RAR dentro de BASE_ORIGINAL, incluindo MATERIAL_BASE). Os motores corrigidos e os novos recursos estão em PROGRAMA. Não substitua a instalação anterior sem manter backup.

## Execução
- Windows: extrair ZIP; instalar Python 3.11 ou 3.12 com launcher py e Tk; abrir PROGRAMA/iniciar_windows.bat. Na primeira execução é necessário acesso à internet para baixar dependências, caso ainda não instaladas. Não há executável/instalador Windows homologado. O programa não envia fontes à internet.
- Linux/macOS: Python 3.11+ e Tk (em algumas distribuições instalar python3-tk), executar `sh iniciar_linux_mac.sh` na pasta PROGRAMA.
- Manual: `python -m pip install -r requirements.txt`; `python interface.py`.
- CLI: `python fabrica.py arquivo.txt imagem.png audio.wav video.avi grafo.json --db memoria.sqlite --saida relatorio.json`.
- Exportar: `python fabrica.py --db memoria.sqlite --exportar --saida exportacao.json`.
- Feedback: `python fabrica.py --db memoria.sqlite --feedback texto cobertura_textual 1 --nota "metodo util"`. A classificação dos métodos é persistente e usa uma estimativa suavizada de utilidade. Feedback não equivale à confirmação de verdade.
- Testes: `python -m unittest test_motores_v28_1 test_mmc29 -v`; `python bancada.py --ciclos 10000`.

## Formatos e escopo
Texto UTF-8: frequências e cobertura (amostra 2 MiB); imagem: dimensões, cor e contraste; áudio: duração e sinal de até 20 s; vídeo: amostra de até 12 quadros; grafo JSON: `{"nodes":[{"id":"a"},{"id":"b"}],"edges":[{"source":"a","target":"b"}]}` (até 64 MiB para parsing estrutural); SQLite em modo somente leitura, inventário de tabelas, adaptador explícito `nodes(id)` e `edges(source,target)` para métricas de grafo. Outros esquemas precisam de adaptador. Limites: 256 MiB por arquivo, 1000 arquivos por lote, 40 milhões de pixels por imagem. Codecs dependem do ambiente. Fontes não suportadas ou inválidas ficam sinalizadas. Não executa código presente nos arquivos de entrada.

Interface violeta/dourado com seleção de arquivos/pastas, análise em thread, fontes, diagnósticos, hipóteses observacionais e exportação JSON. A memória da GUI fica em ~/.mmc29/memoria.sqlite. O programa guarda nomes, hashes, perfis derivados e feedback localmente; não guarda as mídias originais. O CLI permite escolher outro banco.

## Integração futura com Nerael
O esquema mmc29.perfil.v1 exporta observações e feedback. Nenhum conhecimento semântico é promovido automaticamente. Não há integração direta com o grafo real do Nerael nem confirmação de compatibilidade com seu esquema. O adaptador de destino precisa mapear identificadores, tipos de nós/arestas, origem, confiança e estado, validar e importar em transação com rollback. A fonte original nunca é atualizada pelo analisador.

## O que não está concluído
A camada multimodal é estrutural/estatística e não possui OCR, ASR, interpretação semântica por modelos locais, detecção de objetos, entendimento de vídeo ou cruzamento semântico entre modalidades. A seleção de métodos com feedback é inicial; não cria algoritmos novos. Os motores existentes podem ser usados pela API Python; não há integração automática de toda mídia com descoberta simbólica. O MCR tem implementação de compatibilidade criada nesta revisão, não o pacote original ausente. A avaliação metacognitiva usa grupos por entrada e prova reservada, mas não demonstra generalização universal ou independência de domínios. A calibração histórica não foi revalidada integralmente. Não houve homologação Windows/macOS/CUDA, nem novo estresse completo de desempenho dos motores. Não há agentes LLM independentes. Não houve alteração no GitHub.

## Incremento MMC 30.0
A versão 30 mantém os motores da 29 e adiciona `evolucao.py`, integrado a `fabrica.run`, à exportação SQLite/JSON e à nova aba **Receitas e reflexão**. O esquema anterior de exportação é mantido com campos novos. A pasta ~/.mmc29 continua sendo usada para preservar a memória já existente. Faça backup antes da atualização.
- Seis variantes declarativas por modalidade: seleção por custo, catálogo fechado, pré-condições e objetivo; fontes limitadas ou com falha exigem variante com isolamento. Essas operações são descrições metodológicas, não execução de código nem garantia de sandbox.
- Episódios deduplicados por hash, falhas com contador e recomendações, biblioteca de receitas. Nenhum conhecimento semântico é promovido automaticamente.
- Memória temporal via API Python (`evolucao.assertion(db, sujeito, predicado, valor, inicio, fim, fonte)` e `evolucao.at(db, sujeito, predicado, instante)`). Intervalos [início,fim), fim None = aberto. Afirmações permanecem candidatas; conflitos são expostos, não resolvidos automaticamente.
- Testes: `python bancada30.py --ciclos 50000` e `python -m unittest test_motores_v28_1 test_mmc29 test_mmc30 -v`. A bancada encerra ao primeiro defeito; a semente permite reproduzir o caso.
- A pesquisa e seus limites estão em PESQUISA_MMC30.md. Os resultados anteriores são mantidos para comparação histórica.

## MMC 31.0 — memória indexada e síntese de receitas
- `cognicao31.py`: índice SQLite de evidências por hash de origem, modalidade, localizador, texto e entidade opcional. Texto: primeiras 100 linhas de uma amostra de 32 KiB (até 1000 caracteres por linha). Outras mídias: perfil estrutural serializado, não OCR/ASR. A nova versão armazena trechos textuais locais; trate a memória como sensível. A fonte não é alterada. Registros de API externos são declarações do chamador; não há autenticação da autoria.
- Busca lexical (não semântica), normalização Unicode e paginação. `python fabrica.py --db memoria.sqlite --buscar "memória" --saida busca.json`. `--pagina-evidencias --apos ID` percorre páginas de 100 itens; cursor `proximo`. Exportação geral inclui a primeira página nova e preserva exportações anteriores.
- Ligações por entidade declarada: API `cognicao31.record(db, hash, modalidade, localizador, texto, entidade)` e `links(db, entidade)`. Use hashes reais de fontes; o método valida formato, não confirma autoria ou verdade. `--entidade ID` recupera vínculos declarados. Não há ligação automática por equivalência semântica.
- `causal_graph(nodes,edges,exposure,outcome)` valida DAG, caminhos e ancestrais comuns; retorna hipótese não confirmada, não efeito causal. Ancestrais comuns não equivalem a conjunto de ajuste validado.
- `plan(goal='candidato',limited=False,budget=256)` sintetiza planos simbólicos de custo unitário pelo catálogo existente, sem executar comandos ou operações semânticas. Seleção MMC30 preservada em paralelo.
- Corrigida identidade de tipo das arestas JSON, desempate determinístico de graus, fechamento de SQLite de origem e limite de amostragem de áudio (2 milhões de valores). Nova aba de busca e síntese; botões em duas linhas.
- Testes: `python -m unittest discover -v`; `python bancada31.py --ciclos 100000`. Partições realizadas com --offset e --ciclos, resultados em PROGRAMA/RESULTADOS. O teste encerra na primeira falha por partição. Não há agentes LLM independentes nem reparo autônomo do código.
