# Fábrica de Metacognição — MMC 29.0 (11/12/2026)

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
