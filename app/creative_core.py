"""Typed CAIN R19 adapter; local-only, candidate outputs, no automatic publication."""
import ast, collections, hashlib, json, os, re, shutil, subprocess, tempfile, threading, time
from pathlib import Path
from fractions import Fraction
ROOT=Path(__file__).resolve().parent
LOCK=threading.Lock()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def scope(base,factory,project):
    if not isinstance(project,str) or not 1<=len(project.strip())<=100:raise ValueError('Informe o projeto (1 a 100 caracteres).')
    return Path(base)/'cain_r19'/factory/digest(project.strip())
def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='tmp-')
    try:
        with os.fdopen(fd,'w',encoding='utf8') as f: json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
class Cain:
    def __init__(self,mem):
        node=shutil.which('node')
        if not node:raise RuntimeError('Node.js local necessário para o CAIN R19; nenhuma execução simulada.')
        self.p=subprocess.Popen([node,str(ROOT/'bridge.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf8',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        self.call({'action':'init','memory':mem})
    def call(self,x):
        self.p.stdin.write(json.dumps(x,ensure_ascii=False)+'\n');self.p.stdin.flush()
        import queue
        q=queue.Queue()
        def read():q.put(self.p.stdout.readline())
        threading.Thread(target=read,daemon=True).start()
        try:line=q.get(timeout=35)
        except queue.Empty:raise RuntimeError('CAIN excedeu 35 segundos.')
        if not line:raise RuntimeError('CAIN encerrou sem resposta.')
        r=json.loads(line)
        if not r.get('ok'):raise ValueError(r.get('error','CAIN recusou'))
        return r
    def close(self):
        self.p.stdin.close()
        try:self.p.wait(timeout=3)
        except subprocess.TimeoutExpired:self.p.kill();self.p.wait(timeout=3)
    def request(self,q):return self.call({'action':'request','q':q})['result']
    def feedback(self,ticket,items):return self.call({'action':'feedback','ticket':ticket,'items':items})['memory']
def verified_rows(rows,n):
    if not isinstance(rows,list) or not 1<=len(rows)<=1<<n:raise ValueError('Linhas explícitas exigidas (até 8).')
    result={}
    for item in rows:
        r,v=item['row'],item['value']
        if type(r) is not int or not 0<=r<1<<n or type(v) is not int or v not in (0,1) or r in result:raise ValueError('Linha inválida, repetida ou ambígua.')
        result[r]=v
    return result
def ev(node,row,n,depth=0):
    if depth>32 or not isinstance(node,dict):raise ValueError('AST inválida')
    op=node.get('op')
    if op=='var' and type(node.get('i')) is int and 0<=node['i']<n:return (row>>node['i'])&1
    if op=='const' and type(node.get('v')) is int and node['v'] in (0,1):return node['v']
    if op=='nand':return 1-(ev(node['a'],row,n,depth+1)&ev(node['b'],row,n,depth+1))
    raise ValueError('Operador fora da lista')
def dnf_receiver(name,ast_,row,n,keys):
    # Actual MRE receiver independently evaluates DNF made from the candidate.
    from mre import MotorRegras,Regra,Observacao,Verdade
    terms=tuple(tuple((key,bool((i>>k)&1)) for k,key in enumerate(keys)) for i in range(1<<n) if ev(ast_,i,n))
    rule=Regra('CAIN-R19',terms,'resultado',estado='candidato')
    obs=[Observacao(key,bool((row>>i)&1),'fixture') for i,key in enumerate(keys)]
    result=MotorRegras().avaliar(rule,obs)
    return int(result==Verdade.VERDADEIRO)
def recipes_labels(rows,n):
    from desktop_core import processar
    if not isinstance(rows,list) or not 1<=len(rows)<=1<<n:raise ValueError('Cenários explícitos exigidos.')
    labels=[]; proofs=[]
    for x in rows:
        r=x['row'];opts=x['options']
        if not isinstance(opts,list) or len(opts)!=2:raise ValueError('Duas alternativas de receita exigidas por cenário.')
        results=[processar('planejar',opt,False) for opt in opts]
        costs=[v.get('custo_total') if v.get('estado_publicacao')=='candidato' else None for v in results]
        if all(v is None for v in costs):raise ValueError('Nenhuma receita viável neste cenário.')
        selected=min(range(2),key=lambda i: (float('inf') if costs[i] is None else costs[i],i))
        labels.append({'row':r,'value':selected})
        proofs.append({'row':r,'costs':costs,'chosen':selected,'receipts':[digest(v) for v in results]})
    return verified_rows(labels,n),proofs
def meta_labels(rows,n):
    # Actual metacognitive recommendation from declared bounded observations, temporary DB.
    import sqlite3,cognicao_dados as cog
    if not isinstance(rows,list) or not 1<=len(rows)<=1<<n:raise ValueError('Cenários explícitos exigidos.')
    labels=[];proofs=[]
    for x in rows:
        r=x['row'];mod=x['modality'];evidence=x['observations']
        methods=cog.METHODS.get(mod,())
        if len(methods)!=2 or not isinstance(evidence,list) or len(evidence)!=2 or any(not isinstance(a,list) or not 1<=len(a)<=32 or any(type(z) is not bool for z in a) for a in evidence):raise ValueError('Duas estratégias conhecidas e feedback booleano explícito por estratégia requeridos.')
        with sqlite3.connect(':memory:') as db:
            cog.setup(db)
            for m,observed in zip(methods,evidence):
                for z in observed:cog.feedback(db,mod,m,z,'observação declarada para avaliação CAIN')
            rec=cog.recommend(db,mod)
        selected=methods.index(rec[0]['metodo'])
        labels.append({'row':r,'value':selected})
        proofs.append({'row':r,'chosen':selected,'receiver':rec,'scope':'dados de utilidade declarados, não treinamento neural'})
    return verified_rows(labels,n),proofs
def parse_arith(text,values):
    tree=ast.parse(text.replace('×','*').replace('÷','/').replace('−','-'),mode='eval');used=[]
    def calc(x):
        if isinstance(x,ast.Constant) and type(x.value) is int and 1<=x.value<=99:
            used.append(x.value);return Fraction(x.value)
        if isinstance(x,ast.BinOp):
            a,b=calc(x.left),calc(x.right)
            if isinstance(x.op,ast.Add):return a+b
            if isinstance(x.op,ast.Sub):return a-b
            if isinstance(x.op,ast.Mult):return a*b
            if isinstance(x.op,ast.Div):return a/b
        raise ValueError('Expressão fora do contrato')
    result=calc(tree.body)
    if sorted(used)!=sorted(values):raise ValueError('Não usou exatamente as quatro entradas')
    return result,ast.unparse(tree.body)
def boolean_baseline(train,valid,n,budget=100000):
    # Independent exhaustive truth-table baseline, ranks by essential inputs
    # then number of true rows; no validation labels until candidate selected.
    count=1<<n;used=0;best=None
    for bits in range(1<<count):
        if used>=budget:break
        used+=1
        if any(((bits>>i)&1)!=v for i,v in train.items()):continue
        essential=sum(any(((bits>>i)&1)!=((bits>>(i^(1<<k)))&1) for i in range(count)) for k in range(n))
        rank=(essential,bits.bit_count(),bits)
        if best is None or rank<best:best=rank
    return {"budget":budget,"candidate_tables":used,"correct":sum(((best[2]>>i)&1)==v for i,v in valid.items()) if best else 0,"validation_rows":len(valid),"selected":best[2] if best else None}
def arithmetic_baseline(values,target):
    work=0;solutions=[]
    def visit(xs):
        nonlocal work
        if len(xs)==1:
            if xs[0]==target:solutions.append(True)
            return
        for i,a in enumerate(xs):
            for j,b in enumerate(xs):
                if i==j:continue
                others=[x for k,x in enumerate(xs) if k not in (i,j)]
                for op in ['+','-','*','/']:
                    if op=='/' and not b:continue
                    if work>=10000:return
                    work+=1
                    c=a+b if op=='+' else a-b if op=='-' else a*b if op=='*' else a/b
                    visit(others+[c])
    visit(list(map(Fraction,values)))
    return {'solvable':bool(solutions),'operations':work,'budget':10000}
def execute(factory,project,data,base):
    if factory not in ('regras','receitas','formulas','metacognicao'):raise ValueError('Fábrica desconhecida')
    if not isinstance(data,dict) or len(json.dumps(data,allow_nan=False).encode())>300000:raise ValueError('Dados inválidos ou acima do limite.')
    if factory=='metacognicao' and 'method_plan_lab' in data:
        if set(data)!={'method_plan_lab'} or not isinstance(data['method_plan_lab'],dict) or set(data['method_plan_lab'])!={'seed','mode'}:raise ValueError('Synthetic method lab requires only seed and mode')
        if not isinstance(project,str) or not 1<=len(project.strip())<=100:raise ValueError('Project required')
        if not LOCK.acquire(blocking=False):raise RuntimeError('Exploration already running')
        try:
            from cain_method_lab import benchmark
            folder=Path(base)/'cain_r24_method_lab'/digest(project.strip());folder.mkdir(parents=True,exist_ok=True)
            return benchmark(data['method_plan_lab']['seed'],data['method_plan_lab']['mode'],folder/'cain-r24-methods.sqlite')
        finally:LOCK.release()
    if not LOCK.acquire(blocking=False):raise RuntimeError('Uma exploração já está em andamento.')
    client=None;started=time.monotonic()
    try:
        p=scope(base,factory,project);m=p/'memory.json'
        memory=json.loads(m.read_text(encoding='utf8')) if m.exists() else {}
        before=digest(memory);client=Cain(memory);id_='f-'+digest([factory,project,data])[:32]
        report={'factory':factory,'project_sha256':digest(project),'input_sha256':digest(data),'engine':'CAIN R19 simbólico, memória separada','automatic_promotion':False,'native_graph_changed':False,'status':'abstencao','memory_before':before}
        if factory=='formulas':
            vals=data.get('values');target=data.get('target')
            if not isinstance(vals,list) or len(vals)!=4 or any(type(x) is not int or not 1<=x<=99 for x in vals) or type(target) is not int or abs(target)>100000:raise ValueError('Quatro inteiros 1–99 e alvo inteiro (até 100000).')
            q={'version':1,'id':id_,'goal':'soma','context':{'values':vals,'target':target},'constraints':{'budget':10000}}
            r=client.request(q);candidates=[];items=[]
            from .engine import evaluate
            for a in r.get('alternatives',[]):
                try:
                    value,expr=parse_arith(a['text'],vals)
                    native=float(evaluate(expr,['x'],[[0]])[0])
                    ok=value==target and abs(native-target)<1e-8
                except Exception:ok=False;expr=a.get('text');native=None;value=None
                candidates.append({'expression':expr,'exact':str(value),'native':native,'verified':ok})
                items.append({'method':a['method']['id'],'ok':bool(ok)})
            if items and r.get('ticket'):memory=client.feedback(r['ticket'],items);write(m,memory)
            report.update(candidates=candidates,status='candidato_verificado' if any(a['verified'] for a in candidates) else 'abstencao',baseline=arithmetic_baseline(vals,target),used=r.get('used'),scope='Identidade aritmética exata; não descoberta de lei geral.')
        else:
            n=data.get('n')
            if type(n) is not int or not 1<=n<=3:raise ValueError('1 a 3 entradas binárias.')
            if factory=='regras':
                keys=data.get('names')
                if not isinstance(keys,list) or len(keys)!=n or len(set(keys))!=n or any(not isinstance(k,str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,31}',k) for k in keys):raise ValueError('Nomes das variáveis binárias.')
                train=verified_rows(data.get('train'),n);valid=verified_rows(data.get('validation'),n);train_proof=[];valid_proof=[]
            else:
                fn=recipes_labels if factory=='receitas' else meta_labels
                train,train_proof=fn(data.get('train'),n);valid,valid_proof=fn(data.get('validation'),n)
            if any(k in train and train[k]!=v for k,v in valid.items()):raise ValueError('Contraexemplo contraditório: contexto binário insuficiente.')
            def rows(d):return [{'row':k,'value':v} for k,v in sorted(d.items())]
            q={'version':2,'id':id_,'goal':'metacriar','context':{'n':n,'examples':rows(train)},'constraints':{'budget':100000,'maxNodes':31}}
            out=client.request(q);candidates=[];merged=train|valid
            # Preselect once by CAIN rank, before validation. No choosing using holdout labels.
            a=next((a for a in out.get('alternatives',[]) if a.get('ast')),None)
            if a:
                ast_=a['ast'];pred=lambda i:dnf_receiver(factory,ast_,i,n,keys) if factory=='regras' else ev(ast_,i,n)
                checks=[{'row':i,'expected':v,'actual':pred(i)} for i,v in sorted(valid.items())]
                ok=all(x['expected']==x['actual'] for x in checks) and all(pred(i)==v for i,v in train.items())
                full=ok and len(merged)==1<<n
                receipt=digest({'input':report['input_sha256'],'ast':ast_,'rows':rows(merged),'verified':full})
                if out.get('ticket'):
                    item={'id':a['id'],'ok':bool(full),'receipt':receipt}
                    if full:item['proof']={'domain':'finite_boolean','rows':rows(merged)}
                    memory=client.feedback(out['ticket'],[item]);write(m,memory)
                candidates=[{'ast':ast_,'validation':checks,'verified':bool(ok),'complete_table':full,'receipt':receipt}]
            # same-information lookup baseline with abstention on unseen rows.
            baseline={'validation_rows':len(valid),'correct':sum(train.get(i)==v for i,v in valid.items()),'abstained':sum(i not in train for i in valid)}
            report.update(candidates=candidates,status='candidato_verificado' if candidates and candidates[0]['complete_table'] else 'abstencao',used=out.get('used'),strategy=out.get('strategy'),method=out.get('method_program'),baseline_lookup=baseline,baseline_search=boolean_baseline(train,valid,n),train_native=train_proof,validation_native=valid_proof,scope='Validação de tabela finita; não prova generalização nem pesos neurais.')
        report['memory_after']=digest(memory);report['elapsed_s']=round(time.monotonic()-started,4)
        write(p/'receipts'/(digest(report)+'.json'),report)
        return report
    finally:
        try:
            if client:client.close()
        finally:LOCK.release()
def example(factory):
    if factory=='formulas':return {'values':[3,8,3,8],'target':24}
    n=3
    t=lambda r:int(((r&1)>0)^((r&2)>0)) # synthetic target
    if factory=='regras':
        return {'n':n,'names':['validade','revisao','prioridade'],'train':[{'row':r,'value':t(r)} for r in range(8)],'validation':[{'row':r,'value':t(r)} for r in range(8)]}
    if factory=='receitas':
        def plan(r,i,tag):
            # Two real symbolic alternatives, costs independent by fixture; native engine solves each.
            cost=1 if i==t(r) else 4
            return {'inicio':['pronto'],'objetivo':['feito'],'acoes':[{'nome':tag+'-preparar','requer':['pronto'],'acrescenta':['verificado'],'custo':cost},{'nome':tag+'-concluir','requer':['verificado'],'acrescenta':['feito'],'custo':1}]}
        def row(r,tag):return {'row':r,'options':[plan(r,0,tag+'a'),plan(r,1,tag+'b')]}
        return {'n':n,'train':[row(r,'treino') for r in range(8)],'validation':[row(r,'teste') for r in range(8)]}
    def row(r,tag):
        return {'row':r,'modality':'texto','observations':[[i==t(r),i==t(r),i!=t(r)] for i in range(2)]}
    return {'n':n,'train':[row(r,'treino') for r in range(8)],'validation':[row(r,'teste') for r in range(8)]}
