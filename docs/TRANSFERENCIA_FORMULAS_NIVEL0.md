# Transferência controlada Fábrica de Fórmulas → Metacognição · Nível 0

23/12/2026. Base Meta R1: `ce541563d27448c753708b17f0fa889d07ae490e` (abstenção/calibração). Fábrica doadora candidata verificada em [4f2e3ee](https://github.com/douglascorreacavasso/FABRICA_DE_FORMULAS/commit/4f2e3ee768d7a4a01d87fa3456dcbf25fafff5f1), blob motor `2e489d39592aa8963d2493abc5d04e5d4c0c9892`. Nenhuma alteração em app/meta.py, biblioteca ativa, Nerael ou camada superior.

## Protocolo da transferência

**Quarentena**, não biblioteca ativa: a API legada Meta consome diretamente `exp['biblioteca']['mfo']` e pode promover resultados conforme sua própria lógica; por isso o adaptador grava somente uma chave independente `transferencias_formulas_v1` no objeto Metacognicao real. A importação valida a estrutura, pin da origem auditada, hash de integridade do envelope, expressão polinomial univariada (grau 0–3), domínio, unidades explícitas, contexto físico, tolerâncias e métricas de treino/seleção/prova distintas. A fórmula passa para a AST MFO nativa, em precisão de coeficientes; nenhum eval ou código arbitrário. O hash e a declaração de pin não são assinatura nem autenticação de uma origem externa: o chamador deve verificar o resultado do doador e sua referência antes da importação. O pin atual é o commit auditado; outros exigem revisão.

Apenas fingerprints numéricos locais verificam que novas entradas não repetem as do doador ou as anteriores. Esses hashes não são anonimização; não devem ser publicados. A prova receptora requer ao menos seis entradas únicas, novas e dentro do domínio, cobertura de pelo menos 25% do intervalo, tolerância discriminante e >=95% de acerto. Dados não finitos, unidade ou contexto divergente, prova reaproveitada, falta de evidência ou contraprova produzem **nao_sei**. A expressão é congelada e não ajustada à prova. Mesmo com êxito o candidato permanece **candidata**; o resultado `apta_para_revisao` e o rascunho só informam a avaliação: não promovem automaticamente, e nenhum método grava na biblioteca ativa. Não há função de promoção nesta rodada.

## Demonstração auditada

Doador Fábrica de Fórmulas: lei cúbica empírica da deflexão simulada, `0,008614885892195423 + 1,3367320164834707e-05 * x³`. Treino 7, seleção 3, holdout 3, holdout 3/3 e MAE 0,0002574047 mm. Domínio medido 24–72 mm; unidade entrada/saída mm. Contexto restrito: modelo ESFORCO de viga engastada, carga 10 N na face livre, seção 6×6 mm, rigidez 2300 MPa, Poisson 0,35 e discretização 1 mm. O intercepto é um ajuste empírico local da simulação, não lei estrutural universal.

Prova receptora: 12 novas medições simuladas produzidas pelo ESFORCO auditado, distintas das entradas do doador, no intervalo 26–70 mm.

| Teste | Resultado |
|---|---|
| Meta R1 sem doador nos mesmos 12 dados | nao_sei; seleção/prova 0%; confiança 0,029 |
| Candidato congelado em quarentena | 12/12 concordâncias, MAE 0,00030381697 mm; apta_para_revisao |
| Valores incompatíveis (duas vezes a resposta) | 0/12, MAE 1,85418663; nao_sei |
| Repetir as mesmas entradas | nao_sei (entradas_ja_utilizadas) |
| Biblioteca ativa | preservada, candidata não promovida |

Essa é transferência real entre objetos Python das duas fábricas, com cálculo simulado, não experimento físico. Os resultados agregados são publicados como aprendizado técnico; nenhum CSV, pacote original, caminho privado, fingerprint local ou banco pessoal foi publicado.

## Reprodução e uso

No checkout Meta R1 com NumPy disponível, `python -m unittest discover -s app -p test_transferencia_formulas.py -v`: 20 testes de contrato, AST, rejeições, cópia preservada e persistência de QA. O motor usa a API nativa de `mfo.Expr` e o objeto `Metacognicao` real do R1. As entradas da Fábrica são fornecidas explicitamente, não baixadas nem executadas.

1. Obtenha `resultado = fabrica.engine.discover(...)` do doador auditado e a lista local de entradas usadas. 
2. `packet = preparar_candidato(resultado, entradas, unidades=unidades, contexto=contexto)` com unidade e contexto declarados.
3. `ident = importar_candidato(meta, packet)` (não salva nem promove; chamada idempotente).
4. `avaliacao = avaliar_candidato(meta, ident, dados_novos, unidades=unidades, contexto=contexto)`.
5. Se apta_para_revisao, `rascunho_para_revisao(meta, ident)` fornece cópia candidata para revisão. O salvamento opcional da quarentena usa `meta.salvar()` por decisão explícita do operador.

Não há botão na interface nesta rodada; não foi alterado app/meta.py nem o fluxo de autoaprendizado. O candidato é um adaptador invocável e isolado, pronto para integrar a uma porta de revisão em rodada posterior. Não constitui homologação nativa, CI multiplataforma, aprovação de engenharia física ou avanço para outra camada.
