"""MMC31: indexed evidence, explicit causal hypotheses and bounded procedure synthesis.
No model downloads, execution of source content or automatic truth promotion.
"""
import hashlib, json, re, math, heapq, unicodedata
from collections import defaultdict
from evolucao import canonical, fingerprint, CATALOG

def tokens(text):
    return sorted(set(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',text).casefold())) )[:256]

def setup(db):
    db.executescript('''CREATE TABLE IF NOT EXISTS mmc31_evidence(id TEXT PRIMARY KEY, source TEXT NOT NULL, modality TEXT NOT NULL, locator TEXT NOT NULL, text TEXT NOT NULL, entity TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS mmc31_terms(term TEXT NOT NULL, evidence TEXT NOT NULL REFERENCES mmc31_evidence(id) ON DELETE CASCADE, PRIMARY KEY(term,evidence));
    CREATE INDEX IF NOT EXISTS mmc31_entity ON mmc31_evidence(entity,id);
    CREATE INDEX IF NOT EXISTS mmc31_source ON mmc31_evidence(source,id);''')

def record(db,source,modality,locator,text,entity=''):
    if not isinstance(source,str) or not re.fullmatch('[0-9a-f]{64}',source):raise ValueError('hash de origem inválido')
    if modality not in ('texto','imagem','audio','video','grafo','sqlite'):raise ValueError('modalidade inválida')
    if not all(isinstance(v,str) for v in (locator,text,entity)) or not locator.strip() or not text.strip() or len(text)>4096 or len(locator)>512 or len(entity)>256:raise ValueError('evidência inválida')
    k=fingerprint([source,modality,locator,text,entity]);db.execute('INSERT OR IGNORE INTO mmc31_evidence VALUES (?,?,?,?,?,?)',(k,source,modality,locator,text,entity));db.executemany('INSERT OR IGNORE INTO mmc31_terms VALUES (?,?)',((t,k) for t in tokens(text)));return k

def retrieve(db,query,limit=10):
    if type(limit) is not int or not 1<=limit<=100 or not isinstance(query,str) or len(query)>4096:raise ValueError('consulta inválida')
    ts=tokens(query)
    if not ts:return []
    q=','.join('?' for _ in ts)
    rows=db.execute(f'''SELECT e.id,e.source,e.modality,e.locator,e.text,e.entity,COUNT(*) AS hits FROM mmc31_terms t JOIN mmc31_evidence e ON e.id=t.evidence WHERE t.term IN ({q}) GROUP BY e.id ORDER BY hits DESC,e.id LIMIT ?''',(*ts,limit))
    return [dict(zip(('id','fonte','modalidade','localizador','texto','entidade','termos_coincidentes'),r)) for r in rows]

def links(db,entity,limit=50):
    if not isinstance(entity,str) or not entity.strip() or len(entity)>256 or type(limit) is not int or not 1<=limit<=100:raise ValueError('entidade/limite inválido')
    rs=db.execute('SELECT id,source,modality,locator FROM mmc31_evidence WHERE entity=? ORDER BY id LIMIT ?',(entity,limit+1)).fetchall()
    return {'entidade':entity,'evidencias':[dict(zip(('id','fonte','modalidade','localizador'),r)) for r in rs[:limit]],'truncado':len(rs)>limit,'estado':'vinculo declarado; não prova equivalência semântica'}

def causal_graph(nodes,edges,exposure,outcome):
    if not isinstance(nodes,list) or not 2<=len(nodes)<=1000 or any(not isinstance(n,str) or not n.strip() for n in nodes) or len(set(nodes))!=len(nodes):raise ValueError('nós inválidos')
    known=set(nodes)
    if exposure not in known or outcome not in known or exposure==outcome or not isinstance(edges,list) or len(edges)>10000:raise ValueError('hipótese inválida')
    adj={n:set() for n in known};parents={n:set() for n in known}
    for e in edges:
        if not isinstance(e,(list,tuple)) or len(e)!=2 or any(not isinstance(v,str) or v not in known for v in e) or e[0]==e[1]:raise ValueError('aresta inválida')
        a,b=e;adj[a].add(b);parents[b].add(a)
    deg={n:len(parents[n]) for n in known};stack=[n for n in known if deg[n]==0];visited=0
    while stack:
        a=stack.pop();visited+=1
        for b in adj[a]:
            deg[b]-=1
            if deg[b]==0:stack.append(b)
    if visited!=len(nodes):raise ValueError('ciclo causal')
    def walk(n,g):
        seen=set();todo=list(g[n])
        while todo:
            a=todo.pop()
            if a not in seen:seen.add(a);todo.extend(g[a]-seen)
        return seen
    common=(walk(exposure,parents)&walk(outcome,parents))-{exposure,outcome}
    return {'exposicao':exposure,'desfecho':outcome,'caminho_dirigido':outcome in walk(exposure,adj),'ancestrais_comuns':sorted(common),'estado':'hipotese_nao_confirmada','efeito_estimado':None,'limite':'DAG declarado; ancestrais comuns não constituem conjunto de ajuste validado.'}

def plan(goal='candidato',limited=False,budget=256):
    if type(budget) is not int or not 1<=budget<=10000 or type(limited) is not bool or not isinstance(goal,str):raise ValueError('orçamento/objetivo inválido')
    actions={k:v for k,v in CATALOG.items() if not(limited and k=='extrair')}; frontier=[(0,(),frozenset())]; best={frozenset():0};expanded=0
    while frontier and expanded<budget:
        cost,path,state=heapq.heappop(frontier)
        if cost!=best[state]:continue
        expanded+=1
        if goal in state:return {'estado':'plano_simbolico','passos':list(path),'estados':expanded,'custo':cost}
        for name,(req,eff) in sorted(actions.items()):
            if set(req)<=state:
                nxt=state|set(eff)
                if nxt!=state and cost+1<best.get(nxt,math.inf):best[nxt]=cost+1;heapq.heappush(frontier,(cost+1,path+(name,),nxt))
    return {'estado':'limite' if frontier else 'sem_plano','passos':[],'estados':expanded,'custo':None}

def process(db,rows):
    count=0
    with db:
        for r in rows:
            if r['estado']!='observado' or r['modalidade']=='desconhecido':continue
            for j,ev in enumerate(r.get('evidencias_textuais',[])):
                record(db,r['sha256'],r['modalidade'],ev['localizador'],ev['texto'],ev.get('entidade',''));count+=1
    kinds=sorted({r['modalidade'] for r in rows});return {'evidencias_indexadas_no_lote':count,'receitas_sintetizadas':{k:plan(limited=k!='texto' or any(r['estado']!='observado' for r in rows if r['modalidade']==k)) for k in kinds},'conhecimentos_promovidos':[],'limite':'busca lexical indexada e vínculo explícito; sem equivalência ou causalidade automática'}

def export(db,limit=100,after=''):
    if type(limit) is not int or not 1<=limit<=1000:raise ValueError('limite inválido')
    rs=db.execute('SELECT * FROM mmc31_evidence WHERE id>? ORDER BY id LIMIT ?',(after,limit+1)).fetchall();return {'evidencias':[dict(zip(('id','fonte','modalidade','localizador','texto','entidade'),r)) for r in rs[:limit]],'proximo':rs[limit-1][0] if len(rs)>limit else None}
