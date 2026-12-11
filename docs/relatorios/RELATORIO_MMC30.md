# Relatório de revisão MMC 30.0
## Rodada final
50.000 ciclos concluídos, 15 perfis por ciclo (9 anteriores + 6 novos), 750.000 execuções aprovadas, zero falhas na rodada final, semente 301211, 75,506 s. Evidência: PROGRAMA/RESULTADOS/bancada_mmc30.json. A rodada preliminar de até 100 ciclos parou no primeiro ciclo, perfil batch; a primeira fonte do lote decidia se a modalidade exigia tratamento limitado. Correção: determinar a restrição a partir de todo o lote, antes da seleção. A rodada final recomeçou do zero. Registro da falha em ataque_pre_correcao.json.
## Revisões adicionais
- Identificadores de grafo ambíguos (inteiro e texto com mesma representação) ou inválidos passam a ser rejeitados; vídeo sem quadros passa a falha de extração. Não significa auditoria completa de codecs ou grafos.
- 35 testes unitários e de integração aprovados, incluindo os 30 anteriores. Compilação Python aprovada. Interface Tk aberta em Linux virtual, análise de texto e atualização da nova aba verificadas.
- A banca usa geradores determinísticos em código, não agentes LLM independentes. Não houve 50 mil modificações de código. As variantes de receita são predefinidas, e a validação é estrutural. Não foi realizada homologação Windows/CUDA, benchmark histórico completo nem integração com o grafo real do Nerael. Não houve atualização GitHub.
