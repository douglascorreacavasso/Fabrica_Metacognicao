# Abstenção e calibração seletiva na Fábrica de Metacognição
Candidato isolado em cima de app/meta.py e motores MFO/MRE/MRC reais, preservando o contrato (hipótese, relatório) e a biblioteca legada. Não se integra ao Nerael nem executa programas externos. CERTEZA/ORÁCULO não estavam localizáveis no GitHub/MOTRIZ nem no pacote recebido; não se afirma integração desses motores.

## Política
A seleção e a prova externas usam entradas distintas; cada hipótese é selecionada sem consultar a prova. Probabilidade pré-prova da hipótese atingir 90% dos casos em prova: posterior preditiva beta-binomial com prior uniforme, usando o acerto observado na seleção. É estimativa de trabalho, não garantia, pois há viés de seleção e dependência entre casos. Quando houver pelo menos oito grupos anteriores exclusivos na mesma faixa e motor, usa calibração conservadora por grupos, com suavização de quatro pseudo-observações e teto na probabilidade bruta. Dados e origem são deduplicados por digest local; os digests nunca são publicados. Se os grupos não bastarem, a estimativa é explicitamente rotulada como não calibrada empiricamente.

Não se aceita hipótese com probabilidade abaixo de 0,50, seleção <90%, conflitos ou classe única nos dados de regras. A prova deve confirmar >=90%, ou há abstenção (não retorna hipótese candidata utilizável e não altera biblioteca). O resultado da prova é observado para avaliação mas não muda os critérios pré-prova. As abstenções de amostra pequena e ausência de candidato passam a incrementar contadores. Campos e conteúdo da experiência anterior permanecem; novo diário de calibração é aditivo. Não chamar 0,5 de certeza: são duas etapas e a prova continua indispensável.

## Medições reais
- 9 testes unitários passaram, incluindo migração, grupos duplicados e MRC real.
- 6 tarefas do pacote recebido: conjunto de desenvolvimento (limiar inicial .65 recusava tudo; .50 preservou os 4/6 confirmados). A mesma ordem de dados, seeds e motores na comparação A/B. A: 6 hipóteses retornadas e 0 abstenções contabilizadas, 4/6 confirmadas, Brier 0,29057. B: 4/6 confirmadas, 2 abstenções explícitas, Brier 0,15887. Não é estimativa independente de generalização após escolher limiar .50.
- 18 casos sintéticos separados (3 famílias de motores; exemplos fortes e negativos): A 9 validado_holdout, 8 nao_sei, 1 candidato, contador de 3; B 9 validados e 9 abstenções, Brier 0,04273→0,01076 nos 10 com prova; cobertura 50% em ambos. Exemplos pequenos/sem prova não entram no Brier.
- 20 grupos sintéticos de receitas para calibração, 10 grupos holdout inéditos com estado de treinamento congelado: uso de calibração empírica em 8/10. A/B cobertura 80%, acerto entre aceitos 100%; Brier 0,150022→0,147892. Amostra pequena; não demonstra ganho universal.
- Migração do arquivo real anterior em cópia temporária: quatro hipóteses, 18 registros e 18 previsões preservados; original byte a byte intacto. Nenhuma experiência bruta está nesta publicação.
- Não medimos desempenho/calibração em outros ambientes ou interface Windows.

## Reproduzir
Código base: app/meta.py no commit 48261bcbd8f00ad4f500304e235e4c2bb2090989. No diretório raiz, Python 3.10+ e numpy:
```sh
python -m unittest discover -s tests -p test_selective.py -v
python tests/benchmark_ab.py --synthetic
python tests/benchmark_calibration_groups.py
```
A avaliação privada é opcional: --bundle caminho-do-pacote. O resultado enviado ao GitHub contém somente métricas agregadas. O snapshot baseline está em tests/meta_baseline.py para comparação verificável. Nada exige dados do usuário para rodar a parte sintética.

Próximo passo: estabelecer fontes CERTEZA/ORÁCULO, validar sem fallback contra seu código real, medir calibração em mais grupos reais e variados, revisar impacto nos consumidores da UI e homologar antes da integração.
