"""100k deterministic policy attacks. Does not simulate actual operating systems."""
import argparse,json,random,tempfile,time
from pathlib import Path
from collections import Counter
from runtime_policy import runtime_ok,smoke_valid,lab_controls,safe_export,atomic_json

def main():
    p=argparse.ArgumentParser();p.add_argument('--ciclos',type=int,default=100000);p.add_argument('--saida',required=True);a=p.parse_args()
    r=random.Random(3131211);counts=Counter();failures=[];start=time.perf_counter();done=0
    with tempfile.TemporaryDirectory(prefix='mmc bancada ') as td:
        base=Path(td);db=base/'memória.sqlite';source=base/'fontes';source.mkdir();doc=source/'entrada.txt';doc.write_text('original');outside=base/'relatório.json';db.write_text('original')
        for i in range(a.ciclos):
            try:
                # Model compatibility independently from tested decision.
                v=r.choice([(2,7),(3,10),(3,11),(3,12),(3,13),(3,14),(3,15),(4,0)]);bits=r.choice([32,64,128]);arch=r.choice(['AMD64','x86_64','arm64','AARCH64','i386','ppc64','']);free=r.choice([True,False]);expected=v[0]==3 and 11<=v[1]<=14 and bits==64 and arch in ('AMD64','x86_64','arm64','AARCH64') and not free
                assert runtime_ok(*v,bits,arch,free)==expected;counts['runtime']+=1
                # A single invalid field must block package approval.
                osname=r.choice(['linux','win32','darwin']);report={'ok':True,'interface':True,'navegacao_e_preservacao':True,'cenarios':9+r.randrange(10),'verificacoes':47+r.randrange(10),'platform':osname};assert smoke_valid(report,osname)
                k=r.choice(list(report));bad={'ok':1,'interface':'true','navegacao_e_preservacao':False,'cenarios':True,'verificacoes':46,'platform':'other'};report[k]=bad[k];assert not smoke_valid(report,osname);counts['release_gate']+=1
                # Cross-state transitions in the optional lesson, including reruns and disabled commands.
                busy=bool(r.getrandbits(1));files=r.choice([[],['fixture']]);result=r.choice([None,{'ok':True}]);progress=r.randrange(4);controls=lab_controls(busy,files,result,progress)
                if busy: assert not any(controls.values())
                else: assert controls['prepare'] and controls['run']==bool(files) and controls['validate']==bool(result) and controls['export']==(bool(result) and progress==3)
                counts['lesson_state']+=1
                # Real paths: exact source, alias via '..', db journal, nested source, safe report.
                case=r.randrange(7);candidate=[db,Path(str(db)+'-wal'),Path(str(db)+'-shm'),doc,source/'..'/'fontes'/'extra.json',outside,Path(str(db)+'-journal')][case];assert safe_export(candidate,db,[source])==(case==5);counts['export_paths']+=1
                # Check atomicity with real filesystem periodically (100 writes+100 rejected writes).
                if i%1000==0:
                    atomic_json(outside,{'i':i,'text':'ação'});before=outside.read_bytes()
                    try:atomic_json(outside,{'bad':float('nan')})
                    except ValueError:pass
                    else:raise AssertionError('NaN accepted')
                    assert outside.read_bytes()==before and not list(base.glob('.mmc-export-*'));counts['atomic_filesystem']+=1
                done+=1
            except Exception as ex:failures.append({'cycle':i,'error':repr(ex)});break
    out={'ciclos_solicitados':a.ciclos,'ciclos_concluidos':done,'execucoes_aprovadas':sum(counts.values()),'por_perfil':dict(counts),'falhas':failures,'segundos':round(time.perf_counter()-start,3),'metodo':'políticas em código e caminhos reais, não instalações nativas'}
    Path(a.saida).write_text(json.dumps(out,indent=2),encoding='utf-8');print(out);raise SystemExit(bool(failures))
if __name__=='__main__':main()
