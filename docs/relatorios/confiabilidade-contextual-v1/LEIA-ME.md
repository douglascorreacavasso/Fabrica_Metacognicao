# MMC/NOS: confiabilidade contextual e abstenção

O MMC já tinha bandido UCB1, confiança baseada em acerto e suporte,
biblioteca de estratégias, feedback de método e grafo de evidências.
O candidato não substitui nenhum deles. Acrescenta um laboratório
explícito ao `Memory` e ao CLI de `app/fabrica.py`. Uma revisão
com resultado útil/não útil liga a estratégia a um ID existente no
grafo `mmc31_evidence` e à modalidade esperada. A revisão é idempotente;
um parecer contraditório para a mesma evidência e estratégia é
rejeitado para não reescrever o histórico. Nenhum texto da fonte é
copiado para o novo histórico. Remover a evidência nativa continua possível:
novas calibrações ignoram a referência ausente e versões congeladas não mudam.

O modelo Beta binário agrupa por estratégia, suporte e conflitos. A
recomendação só aparece com pelo menos seis experiências em duas
famílias e limite inferior unilateral ≥0,65; conflitos ou suporte
baixo obrigam abstenção. A estimativa refere-se à utilidade histórica,
não à verdade ou causalidade. A opção de congelar gera uma versão
verificável por hash, com linhagem pai, contagens e exclusão explícita
de famílias reservadas. O catálogo de estratégias é fixo, experimental
e não despacha execução.

## Interface

```
python app/fabrica.py --db laboratorio.db --saida resultado.json --lab-confiabilidade pedido.json
```

Ações JSON, todas com `"laboratorio":true`:
- **registrar:** além de `"acao":"registrar"`, informe `estrategia`,
  `familia`, `evidencia` existente na memória, `amostras`, `conflitos`
  e `util` booleano de revisão explícita;
- **congelar:** `"acao":"congelar"`, com `reservadas` opcional e `pai`
  opcional apontando para versão existente;
- **consultar:** `"acao":"consultar"`, `versao` existente,
  `estrategia`, `familia`, `amostras` e `conflitos`.

Cada pedido tem limite de 32 KiB. O produto normal não cria as duas
tabelas auxiliares de laboratório. A tela, a versão oficial,
o empacotamento, o instalador e o motor de aprovação não mudam.

## Resultado independente por família

O gabarito vem de booleanos sintéticos sobre regras de dados
e da execução real de MRE pelas duas estratégias do MMC.
As previsões do candidato são feitas antes de executar o gabarito
de cada holdout.

- Experiências: 72 em seis famílias de treino e 32 em quatro famílias
  reservadas. Sem dados privados ou decisões de alto impacto.
- Regra de suporte/conflito: 16 sugestões, seis falhas aceitas.
  Candidato: oito sugestões, duas falhas aceitas.
- **À mesma cobertura de oito sugestões**, a confiança nativa do MMC
  teve zero falhas aceitas. Brier (menor é melhor): Beta sem contexto
  0,24750; candidato contextual 0,23964; confiança nativa 0,09353.
- Preservado como candidato consultivo, não promovido.

Reproduzir:
```
PYTHONPATH=app python -B app/test_confiabilidade_contextual.py
PYTHONPATH=app python -B -m unittest discover -s app -p 'test_confiabilidade_contextual.py'
PYTHONPATH=app python -B -m unittest discover -s app -p 'test_mmc*.py'
```
Use os requisitos da aplicação (incluindo OpenCV para a regressão de
imagens). Não é um teste de GUI ou Windows. Não é uma prova de
generalização fora das famílias controladas.
