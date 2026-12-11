# Manual de uso e arquitetura

## Fluxo de trabalho

1. Abra a aplicação local e adicione arquivos ou uma pasta. Limpe a seleção se precisar reiniciar o lote.
2. Clique em **Analisar**. O processamento ocorre em uma thread e a interface apresenta estado e quantidade de fontes.
3. Confira **Fontes** e **Diagnóstico** para saber quais entradas foram reconhecidas ou rejeitadas.
4. Em **Evidências / estratégias**, confira observações e limitações. Em **Receitas e reflexão**, examine o método escolhido e os apontamentos. Em **Memória e síntese**, consulte evidências por termos e planos simbólicos.
5. Exporte o relatório ou memória em JSON. Valide o conteúdo e preserve a origem antes de utilizar em outro sistema.

## Componentes

`fabrica.py` coordena identificação, análise e SQLite; `cognicao_dados.py` produz diagnósticos e recomendações; `evolucao.py` armazena episódios, falhas, receitas e afirmações temporais; `cognicao31.py` indexa evidências, busca, paginação, grafos causais declarados e planos; `meta.py`, `mfo.py`, `mre.py`, `mrc.py` e `mcr_melhorias.py` são os motores simbólicos; `interface.py` fornece a GUI Tk; `launcher.py` é o ponto de entrada de distribuição.

## CLI (a partir da raiz)

```sh
python app/fabrica.py arquivo.txt imagem.png grafo.json --db memoria.sqlite --saida relatorio.json
python app/fabrica.py --db memoria.sqlite --buscar memoria --saida busca.json
python app/fabrica.py --db memoria.sqlite --exportar --saida exportacao.json
python app/fabrica.py --db memoria.sqlite --pagina-evidencias --apos ID --saida pagina.json
```

O argumento `--apos` recebe o cursor da página anterior. Use `--help` para detalhes. Consulte o [manual técnico original](manual-tecnico-original.md) para APIs de afirmações temporais, feedback e links de entidades.

## Limites e integração

Máximo padrão: 256 MiB por arquivo, 1000 arquivos por lote, amostragem textual de até 2 MiB e imagens de até 40 milhões de pixels. O índice textual armazena uma amostra menor (até 100 linhas de 32 KiB de origem); não é um índice integral do corpus. Áudio e vídeo são amostrados. Grafos JSON requerem estrutura nodes/edges; SQLite usa adaptador nodes(id) e edges(source,target). Outros esquemas precisam de adaptação.

As receitas são planos declarativos, não rotinas arbitrárias executadas. Causalidade é hipótese a partir de DAG declarado, sem estimativa de efeito. Evidência associada por entidade depende de declaração, não de resolução semântica automática. Não há OCR, ASR, embeddings ou interpretação completa de mídia.

Para Nerael, trate toda exportação como candidata. Mapear IDs e tipos, verificar hashes e proveniência, resolver conflitos temporais, validar em banco de teste e importar somente por transação autorizada com rollback. Nenhuma integração real com Nerael é comprovada nesta entrega.
