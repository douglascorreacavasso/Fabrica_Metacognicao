# Pesquisa técnica MMC31 — 11/12/2026
Implementações próprias, inspiradas nos conceitos abaixo; não são reproduções completas dos projetos nem alegações de equivalência.

| Fonte | Conceito | Uso na MMC31 / limite |
|---|---|---|
| A-MEM (NeurIPS 2025) https://proceedings.nips.cc/paper_files/paper/2025/hash/19909c36f51abc4856b4560aff3d36d6-Abstract-Conference.html | indexação e ligações dinâmicas | índice lexical e ligações por entidade explicitamente declarada; sem inferência semântica automática |
| GraphRAG https://microsoft.github.io/graphrag/query/local_search/ | recuperar trechos e entidades | busca de trechos com origem e consulta de entidade; não implementa resumos comunitários |
| W3C PROV-O https://www.w3.org/TR/prov-o/ | entidades, atividades, agentes e derivação | hash e localizador de evidências; não é exportador RDF PROV-O completo |
| DoWhy https://www.pywhy.org/dowhy/v0.11/user_guide/causal_tasks/estimating_causal_effects/index.html | modelar, identificar, estimar, refutar | validação de DAG declarado, caminho e ancestrais comuns; não estima efeitos nem prova causalidade |
| Fast Downward https://www.fast-downward.org/latest/documentation/planner-usage/ | busca em espaço de estados | busca de custo uniforme sobre operações declarativas com pré-condições e limite global; não implementa PDDL completo |
| VAL https://github.com/KCL-Planning/VAL/blob/master/applications/README.md | validação de planos | testes cruzados com validador MMC30; não executa VAL |
| MemGPT https://arxiv.org/abs/2310.08560 | níveis de memória | índice persistente e exportação paginada; não controla contexto de LLM |
| LongMemEval (ICLR 2025) https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html | recuperação, atualização, tempo e abstenção | inspiração para testes locais; benchmark oficial não executado |
| MemLens (preprint 2026) https://arxiv.org/abs/2605.14906 | memória multimodal em múltiplas sessões | referência para futura avaliação; não executado |
| ImageBind https://arxiv.org/abs/2305.05665 | representações entre modalidades | referência futura; pesos não instalados; não equiparar perfis estruturais de mídia |
| Sentence Transformers https://sbert.net/docs/sentence_transformer/usage/usage.html | embeddings e recuperação semântica | referência futura; índice atual é lexical, não vetorial |
| Whisper https://github.com/openai/whisper | reconhecimento de fala | referência futura; não integrado nem baixado |
| IEEE Oracle Problem https://ieeexplore.ieee.org/document/6963470 | oráculos e testes metamórficos | permutação de grafos, idempotência, limites, invariância e testes negativos |

Sem downloads de código externo, modelos ou dependências novas. Não se mediu ganho de inteligência dos motores nem generalização semântica.
