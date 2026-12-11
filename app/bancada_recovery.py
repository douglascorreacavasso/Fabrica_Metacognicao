"""100k deterministic simulated routes, using the actual recovery selector."""
import argparse,random,json
from pathlib import Path
from install_recovery import recover,PROFILES

def run(n):
    rng=random.Random(3132);calls=0;success=0;exhausted=0;failures=[];counts={}
    for i in range(n):
        candidates=rng.choices(['3.11','3.12','3.13','3.14','missing','unsupported'],k=rng.randrange(0,10))
        ordered=list(dict.fromkeys((c,p) for c in candidates for p in PROFILES))
        mode=rng.choice(['network','wheel','permission','corrupt','timeout','no_python','offline','valid','conflict','all_fail'])
        counts[mode]=counts.get(mode,0)+1
        viable={k for k in ordered if k[0] not in ('missing','unsupported') and rng.randrange(5)==0 and mode not in ('all_fail','permission','no_python') and (mode!='offline' or k[1].startswith('offline')) and (mode!='network' or k[1].startswith('offline')) and (mode!='conflict' or k[1]=='compat')}
        expected=next((x for x in ordered if x in viable),None);seen=[]
        def attempt(c,p):seen.append((c,p));return (c,p) in viable
        actual=recover(candidates,attempt);calls+=len(seen)
        if actual!=expected or seen!=ordered[:len(seen)] or len(seen)!=len(set(seen)) or len(seen)!=(ordered.index(expected)+1 if expected else len(ordered)):
            failures.append({'cycle':i,'mode':mode});break
        if actual:success+=1
        else:exhausted+=1
    return {'cycles':success+exhausted,'attempts':calls,'successful_routes':success,'correctly_exhausted':exhausted,'scenarios':counts,'failures':failures,'method':'simulated outcomes; actual selector, no OS installation'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cycles',type=int,default=100000);p.add_argument('--output',required=True);a=p.parse_args();r=run(a.cycles);Path(a.output).write_text(json.dumps(r,indent=2),encoding='utf-8');print(r);raise SystemExit(bool(r['failures']))
