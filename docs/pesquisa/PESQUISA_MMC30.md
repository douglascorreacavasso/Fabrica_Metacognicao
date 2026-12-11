# Pesquisa integrada — 11/12/2026
Implementação própria, sem cópia de código nem instalação dos projetos externos. Referências consultadas:
- Reflexion, NeurIPS 2023: https://proceedings.neurips.cc/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html — persistência de experiências e reflexão; `reflect` registra falhas e ações sugeridas, não executa reflexão por LLM.
- Self-Refine: https://arxiv.org/abs/2303.17651 — crítica e revisão iterativa; variantes declarativas e rejeição por pré-condições.
- Graphiti: https://github.com/getzep/graphiti — episódios, proveniência e intervalos; tabelas locais de episódios e afirmações candidatas, sem extração semântica automática.
- Mem0: https://github.com/mem0ai/mem0 — memória persistente; exportação de registros e deduplicação por hash.
- Voyager: https://github.com/MineDojo/Voyager — biblioteca de habilidades e verificação; biblioteca de receitas declarativas validadas estruturalmente, não executadas como código.
- DSPy: https://github.com/stanfordnlp/dspy/blob/main/docs/docs/learn/optimization/optimizers.md — comparação por métricas; seleção de variantes por custo com restrição obrigatória.
- Unified Planning: https://unified-planning.readthedocs.io/en/stable/notebooks/tutorial/modeling.html — pré-condições e efeitos; catálogo fechado de ações.
- Hypothesis: https://github.com/HypothesisWorks/hypothesis — testes por propriedades; geradores próprios, sem importar Hypothesis nem implementar shrinking geral.

## Limites
O material online serviu de referência arquitetural. Não é um benchmark comparativo com os projetos citados. As seis variantes são templates predefinidos; não são algoritmos inventados autonomamente. A validação é simbólica, não confirma execução de mídia ou verdade semântica. A memória temporal usa afirmações inseridas explicitamente via API local; não extrai automaticamente fatos de mídia. Não há sincronização com Nerael nem uso de LLMs independentes.
