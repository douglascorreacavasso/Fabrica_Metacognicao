# R2 — CERTEZA e ORÁCULO: integração opcional no Nível 0

Fontes reais identificadas por catálogo federado e cópia preservada, motores **0.1.0**, origem edição MOTRIZ 0.5.0 teste-2. O número 0.5.0 corresponde à edição do pacote, não à semver individual destes motores. Licença declarada nos manifestos: própria do autor; dependências numpy, limites sem rede. Os seis módulos foram conferidos por SHA-256, auditados e executados em bancada isolada; não são distribuídos nesta publicação. O teste exige fornecer as fontes próprias verificadas pelo hash, sem pesquisar diretórios automaticamente.

## Contratos verificados de verdade
- CERTEZA: `executar({chances, certas, novas},{acerto:.9})`, saída conjuntos de classes. Prova numérica própria retornou classe positiva singleton para previsão alta e nenhum resultado para uma previsão intermediária na fixture. Não se infere cobertura populacional da amostra.
- ORÁCULO: `executar({exemplos,respostas,prever,em_ordem_no_tempo},{acerto:.9,semente:1})`. Prova numérica própria retornou duas respostas e recusou a consulta claramente fora da distribuição. O motor faz regressão (não classificação calibrada), compara rede, reta, e chute e reporta faixa; normaliza os dados históricos antes dos folds internos, portanto não é garantia de generalização. A prova corrente da Fábrica jamais entra nos exemplos.

## API real (opt-in)
O app/meta.py já executa a abstenção R1; o novo parâmetro opcional `motriz_confianca` recebe objeto `MotrizConfianca(certeza=executor_verificado,oraculo=executor_verificado)`. Sem parâmetro, R1 é idêntico. Cada executor é um callable explícito do hospedeiro, não um caminho ou pacote baixado. O adaptador não procura, importa ou inicia motores automaticamente. O exemplo de teste cria subprocessos apenas das seis fontes idênticas aos hashes conhecidos; usa entradas sintéticas e tempo máximo de 30s.

Apenas pares numéricos (probabilidade bruta pré-prova, resultado binário de prova anterior) são enviados. Nunca linhas/labels da prova atual, nomes, origens reais, regras ou biblioteca. Deduplicação por origem e dado, mesmo motor; exclui a própria origem e dados repetidos; até 300 grupos anteriores. CERTEZA exige mínimo nove grupos, conjunto singleton positivo para não vetar. ORÁCULO exige mínimo vinte grupos e ambas classes, `sei=true` e limite inferior da regressão >= 0,5. Erro, ausência, formato inválido, amostra insuficiente ou incerteza vetam a aceitação quando habilitados. Nenhum adaptador eleva confiança ou substitui a prova externa >=90%. Dados legados e comportamento padrão permanecem.

## Resultados reais
14 testes unitários/regressão: 9 de R1 + 5 da integração. Provas de contrato executadas pelos motores reais; não mocks (mocks são usados separadamente para testar erro/privacidade/veto).
Avaliação MRC real com 72 grupos sintéticos de treinamento (46 positivos/26 negativos) e 12 grupos inéditos de holdout, mesmos dados/seeds, estado congelado em cada condição, sem publicação de linhas.
- A R1 sem motores: 6/12 confirmadas, 6 abstenções, risco entre aceites observado 0%.
- B CERTEZA: 12 chamadas reais, 6/12 confirmadas, 6 abstenções; sem ganho ou perda de cobertura. O conjunto CERTEZA incluiu o rótulo observado em 12/12 casos (amostra pequena).
- C ORÁCULO: 12 chamadas reais; 0/12 confirmadas, 12 abstenções; cobertura zero, risco entre aceites indefinido. As faixas continham o rótulo observado em 12/12, mas eram insuficientes para permitir uma decisão.
- D ambos: 12 chamadas reais de cada; 0/12 aceites, excesso de abstenção.
Não recomendo ativar ORÁCULO por padrão: nesta rodada o filtro de regressão foi muito conservador. CERTEZA mostrou que funciona e não degradou a cobertura nesta amostra, não demonstrou ganho. Os dois permanecem experimentais e optativos. Ver evidence/motriz-real-holdout.jsonl para cobertura empírica dos conjuntos/faixas; amostra pequena, sem promessa de confiança universal.

## Reproduzir
```sh
python -m unittest discover -s tests -p 'test_*.py' -v
python tests/benchmark_motriz_confianca.py --motores DIRETORIO_DAS_FONTES_VERIFICADAS
```
O diretório deve conter certeza/0.1.0 e oraculo/0.1.0; hashes explícitos no reprodutor. Não há acesso a rede, Nerael, instalações ou alteração do catálogo produtivo nesta integração. Interface e integração global em MOTRIZ/Windows ainda pendentes.
