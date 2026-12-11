# 7 – fabrica de metacognição

*Pasta criada pelo Claude em 13/11/2026. Texto do Douglas copiado do documento "LISTA DESENVOLVER DOMINGO" (v5) sem mudar palavras; o resto é organização e sugestão.*

**Estado:** já existe (desenho atual abaixo)

## Regras
- Vale o processo geral: ver `00 - LEIA-ME.md` na pasta de cima.

## Desenho atual (o que existe hoje)

### Local: `C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\FORJA\FABRICA_REGRAS_V1\MOTORES_MCR_V28\motores_v28_1`
(não foi movido; só inventariado)

- Total (sem .venv, node_modules, backups): 25 arquivos, 2.0 MB
- Tipos: .py 10, .json 9, .txt 6

| Item | Tipo | O que diz o próprio arquivo |
| --- | --- | --- |
| `RESULTADOS/` | pasta (15 arq.) |  |
| `estresse_10mil.py` | arquivo | 10 mil casos inéditos por programa, com oráculo (Claude, 11/11/2026). |
| `estresse_governanca.py` | arquivo | 10 mil ataques de governança (famílias da auditoria V28.1 da outra IA) contra os motores V28.2 do Claude. |
| `estresse_meta.py` | arquivo | 10 mil tarefas em sequência para o motor de metacognição (Claude, 11/11/2026). |
| `mcr_melhorias.py` | arquivo | MCR-META 3.1 — melhorias sobre o MCR-META V3 de outra IA (Claude, 11/11/2026). O original fica intocado em original_mcr. |
| `meta.py` | arquivo | MMC-28.1 — Motor de Metacognição (Claude, 11/11/2026). O 4º motor: aprende COMO os outros três devem aprender. |
| `mfo.py` | arquivo | MFO-28.1 — Motor de Fórmulas (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `mrc.py` | arquivo | MRC-28.1 — Motor de Receitas (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `mre.py` | arquivo | MRE-28.1 — Motor de Regras (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `test_motores_v28_1.py` | arquivo | Os 16 testes do protótipo V28 portados para a V28.1 (mesmo comportamento) + testes das partes novas. |
| `teste_cuda.py` | arquivo | Versão CUDA: 10 mil comparações GPU (float32) x CPU (float64) da correlação por janela do MCR, e medida de velocidade. |

## Fábrica: MMC-28.1 — Motor de Metacognição
Arquivo principal: `meta.py` (cópia em `COPIA_13NOV2026\motores_v28_1`).

![fluxo atual](fluxo_atual.png)

### Como funciona hoje
1. Tarefa chega para um dos 3 motores
2. Biblioteca: testa primeiro o que já foi validado
3. Bandido UCB1 escolhe a variação de método
4. Roda o motor; recompensa = acerto no holdout
5. Prevê se vai confirmar (confiança) e mede o próprio erro (Brier)
6. Confiança baixa sai como "não sei"
7. Guarda experiência por modelo e habilidade (JSON para o Nerael)

### Pesquisa de melhorias (13/11/2026)
- **[MAPIE (predição conforme)](https://github.com/scikit-learn-contrib/MAPIE)** — dá intervalos de confiança com garantia estatística; troca o "não sei" por limiar calibrado. (Conhecido; conferir versão.)
- **Ideia de melhoria:** medido em 11/11: 90% quando afirma, mas caiu de 840 para 758 em mil; calibrar por tipo de habilidade e por modelo-fonte, não um limiar só.
- **Ideia de melhoria 2:** virar programa de tela: painel com cada motor, estratégia escolhida, curva de calibração e biblioteca; dá para ver e corrigir.

## Descrição do Douglas

*[+] Ainda sem descrição. Espaço para você acrescentar o contexto.*

## Próximos passos (processo geral)
1. Pesquisa completa (net + GitHub) e mimetismo das ferramentas.
2. Desenho da arquitetura detalhada nesta pasta.
3. Bancadas de ataque (50 mil/15 agentes; 1 milhão de cenários; 100 mil/30 agentes) ou as do projeto.
4. Revisão final e entrega para teste do Douglas.