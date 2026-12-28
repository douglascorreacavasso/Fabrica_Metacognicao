"""Bounded, internally generated software-method evaluation. No external agents or execution."""
import json,hashlib,sqlite3,subprocess,random
from contextlib import closing
from pathlib import Path
import cognicao_dados as native
ROOT=Path(__file__).resolve().parent;ENGINE=ROOT/'cain24'
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':')).encode())
def plans():
    for f,h in json.loads((ENGINE/'MANIFEST.json').read_text('utf8')).items():
        if sha((ENGINE/f).read_bytes())!=h:raise ValueError('CAIN integrity')
    if sha((ROOT/'receiver-neural.cjs').read_bytes())!='f164cc3c313c01825edbb300bd6d32657405b5c4c8b35492b36f89fe2b8b9d00':raise ValueError('adapter integrity')
    actions=[dict(id=n,role=n,requires=[[0,0,0]],delta=[],assign=[[0,i]]) for i,n in enumerate(('method_a','method_b'),1)]
    actions.extend(dict(id=n,role=n,requires=[[0,3-i,3-i],[1,0,0]],delta=[],assign=[[1,i]]) for i,n in enumerate(('then_a','then_b'),1))
    q=dict(version=3,goal='plan',id='mmc-methods',context=dict(domain='mmc-synthetic-software-checks',initial=[0,0],limits=[2,2],target=[[0,1,2],[1,1,2]],actions=actions,horizon=2),constraints=dict(budget=60,alternatives=2))
    p=subprocess.run(['node',str(ENGINE/'bridge-r24.cjs')],input=json.dumps(dict(action='request',request=q,memory={})),encoding='utf8',capture_output=True,timeout=10,check=True)
    r=json.loads(p.stdout)
    if not r.get('ok') or r['result']['id']!=q['id'] or r['result']['used']>60:raise ValueError('CAIN receipt')
    out=[a['path'] for a in r['result']['alternatives']]
    if any(p not in [['method_a','then_b'],['method_b','then_a']] for p in out):raise ValueError('invalid plan')
    return out
def fixture(seed,mode):
    if type(seed)is not int or not 0<=seed<=100000 or mode not in ('normal','complement','overlap'):raise ValueError('internal fixtures only')
    rng=random.Random(seed);target=list(range(6));rng.shuffle(target)
    # Disjoint holdout synthetic checks, no labels used for selecting CAIN order.
    a=set(target[:3]);b=set(target[3:]) if mode=='complement' else set(target[1:4])
    if mode=='normal':a=set(target)
    return a,b
def benchmark(seed=17,mode='complement',memory=None):
    a,b=fixture(seed,mode);methods=native.METHODS['grafo'];target=set(range(6))
    with closing(sqlite3.connect(':memory:')) as db:
        native.setup(db)
        for method,n in zip(methods,(3,2)):
            for i in range(4):native.feedback(db,'grafo',method,i<n,'synthetic declared training observations')
        normal=native.recommend(db,'grafo')
    coverage=[len(a),len(b)];baseline=max(coverage)
    r=dict(seed=seed,mode=mode,scope='internal synthetic software checks, no external execution',normal=normal,baseline=coverage,baseline_best=baseline,target=6,alternatives=[],status='normal_sufficient' if baseline==6 else 'abstention',automatic_promotion=False)
    if baseline==6:return r
    try:
        # CAIN plans based only on catalog and sequence compatibility; actual validation is independent.
        for p in plans():
            covered=set()
            for action in p:covered.update(a if action in ('method_a','then_a') else b)
            score=len(covered&target);ok=score==6 and score>baseline
            e=dict(path=p,covered=score,required=6,baseline=baseline,y=int(ok),x=[len(a)/6,len(b)/6,float(p[0]=='method_a'),normal[0]['estimativa_utilidade'],normal[1]['estimativa_utilidade'],normal[0]['feedbacks']/8,normal[1]['feedbacks']/8,1.])
            e['receipt']=digest(dict(seed=seed,mode=mode,entry=e));r['alternatives'].append(e)
        r['status']='structural_candidate' if any(e['y'] for e in r['alternatives']) else 'abstention'
        if memory and r['alternatives']:r['profile']=record(memory,r['alternatives'])
    except (ValueError,KeyError,TypeError,OSError,sqlite3.Error,subprocess.SubprocessError):r['status']='engine_unavailable';r['alternatives']=[]
    return r
def record(path,rows):
    p=Path(path)
    if p.name!='cain-r24-methods.sqlite' or p.is_symlink():raise ValueError('dedicated profile')
    if p.exists():
        with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)) as c:
            if c.execute('select name from profile').fetchone()!=('mmc-software-method-lab',):raise ValueError('foreign profile')
    with closing(sqlite3.connect(p,timeout=5)) as c,c:
        c.execute('create table if not exists profile(name text primary key)');c.execute("insert or ignore into profile values ('mmc-software-method-lab')")
        c.execute('create table if not exists observations(id text primary key, cycle int, row text)');c.execute('create table if not exists state(name text primary key, value text)')
        cycle=c.execute('select coalesce(max(cycle),-1)+1 from observations').fetchone()[0]
        for e in rows:c.execute('insert or ignore into observations values (?,?,?)',(e['receipt'],cycle,json.dumps(e)))
        allrows=[dict(json.loads(s),cycle=i) for i,s in c.execute('select cycle,row from observations order by cycle,id')]
        p=subprocess.run(['node',str(ROOT/'cain_method_profile.cjs')],input=json.dumps(allrows),encoding='utf8',capture_output=True,timeout=15,check=True)
        state=json.loads(p.stdout)
        if state['neural']['receiver']!='mmc-software-method-lab' or state['graph']['projeto']!='mmc-software-method-lab':raise ValueError('foreign state')
        for k in ('graph','neural'):c.execute('insert into state values (?,?) on conflict(name) do update set value=excluded.value',(k,json.dumps(state[k])))
        return state['summary']