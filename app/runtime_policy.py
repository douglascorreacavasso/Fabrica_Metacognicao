"""Policies shared by launcher, Windows build and adversarial tests."""
from __future__ import annotations
import argparse, json, platform, struct, sys, os, tempfile
from pathlib import Path
SUPPORTED = {(3, 11), (3, 12), (3, 13), (3, 14)}

def runtime_ok(major, minor, bits, machine, free_threaded=False):
    return (major, minor) in SUPPORTED and bits == 64 and machine.lower() in ('amd64','x86_64','arm64','aarch64') and not free_threaded

def probe():
    import sysconfig
    return runtime_ok(*sys.version_info[:2], struct.calcsize('P')*8, platform.machine(), bool(sysconfig.get_config_var('Py_GIL_DISABLED'))) and (sys.platform!='win32' or platform.machine().lower() in ('amd64','x86_64'))

def smoke_valid(report, expected_platform=None):
    if not isinstance(report, dict): return False
    return (report.get('ok') is True and report.get('interface') is True
            and report.get('navegacao_e_preservacao') is True
            and type(report.get('cenarios')) is int and report['cenarios'] >= 9
            and type(report.get('verificacoes')) is int and report['verificacoes'] >= 47
            and (expected_platform is None or report.get('platform') == expected_platform))

def lab_controls(busy, files, report, progress):
    return {'prepare':not busy, 'run':not busy and bool(files), 'validate':not busy and bool(report), 'export':not busy and bool(report) and progress==3}

def safe_export(dest, db, sources=()):
    dest=Path(dest).resolve(); db=Path(db).resolve()
    if dest in (db,Path(str(db)+'-wal'),Path(str(db)+'-shm'),Path(str(db)+'-journal')):return False
    for source in sources:
        source=Path(source).resolve()
        if dest==source or (source.is_dir() and source in dest.parents):return False
    return True

def atomic_json(dest, data):
    dest=Path(dest); fd,tmp=tempfile.mkstemp(prefix='.mmc-export-',suffix='.tmp',dir=dest.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            json.dump(data,f,ensure_ascii=False,indent=2,allow_nan=False)
            f.flush(); os.fsync(f.fileno())
        os.replace(tmp,dest)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--probe',action='store_true');p.add_argument('--smoke');p.add_argument('--platform',default=sys.platform);a=p.parse_args()
    if a.probe: sys.exit(0 if probe() else 1)
    if a.smoke:
        try: sys.exit(0 if smoke_valid(json.loads(Path(a.smoke).read_text(encoding='utf-8-sig')),a.platform) else 1)
        except (OSError,ValueError):sys.exit(1)
