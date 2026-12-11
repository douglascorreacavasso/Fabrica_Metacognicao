"""Bind native build evidence to exact package bytes, only after install/run/uninstall passes."""
import argparse, hashlib, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from runtime_policy import smoke_valid, atomic_json

def digest(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def receipt(package, report, target, output, version):
    p,r=Path(package),Path(report)
    d=json.loads(r.read_text(encoding='utf-8-sig'))
    if not smoke_valid(d,target) or d.get('version')!=version: raise ValueError('Invalid smoke report')
    atomic_json(output,{'schema':1,'package':p.name,'sha256':digest(p),'smoke_report':r.name,'smoke_sha256':digest(r),'platform':target,'machine':d['machine'],'version':version,'installed':True,'executed':True,'removed':True})

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('package');a.add_argument('report');a.add_argument('target');a.add_argument('output');a.add_argument('version');v=a.parse_args();receipt(v.package,v.report,v.target,v.output,v.version)
