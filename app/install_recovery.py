"""Bounded, auditable source-install recovery. Never modify global Python packages."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid
from contextlib import contextmanager
from runtime_policy import atomic_json


def linked(path):
    return path.is_symlink() or getattr(path,"is_junction",lambda:False)()

@contextmanager
def installation_lock(path):
    # Persistent lock file: kernel releases lock on process death. Never unlink while another process may hold it.
    if linked(path): raise RuntimeError("Refusing linked lock")
    fd=os.open(path, os.O_CREAT|os.O_RDWR|getattr(os,"O_NOFOLLOW",0),0o600)
    locked=False
    try:
        if os.fstat(fd).st_size==0: os.write(fd,b"0")
        os.lseek(fd,0,os.SEEK_SET)
        try:
            if os.name=="nt":
                import msvcrt
                msvcrt.locking(fd,msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
            locked=True
        except OSError as exc: raise RuntimeError("Installation already running") from exc
        yield
    finally:
        if locked:
            try:
                if os.name=="nt":
                    os.lseek(fd,0,os.SEEK_SET);msvcrt.locking(fd,msvcrt.LK_UNLCK,1)
                else: fcntl.flock(fd,fcntl.LOCK_UN)
            finally: os.close(fd)
        else: os.close(fd)

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'app'
PROFILES = ('offline', 'offline-full', 'standard', 'fresh', 'compat', 'full')


def recover(candidates, attempt, profiles=PROFILES):
    """First verified candidate wins; each pair is tried at most once."""
    seen = set()
    for candidate in candidates:
        for profile in profiles:
            key = (candidate, profile)
            if key in seen:
                continue
            seen.add(key)
            if attempt(candidate, profile):
                return key
    return None


def discover():
    explicit = os.environ.get('MMC_PYTHON')
    if explicit:
        return [explicit]
    values = []
    versions = ('3.12', '3.13', '3.14', '3.11')
    if os.name == 'nt':
        local = Path(os.environ.get('LOCALAPPDATA', str(Path.home())))
        for v in versions:
            for directory in (local/'Programs'/'Python', Path('C:/'), Path(os.environ.get('ProgramFiles', 'C:/Program Files'))):
                values.append(str(directory/('Python'+v.replace('.', ''))/'python.exe'))
            if shutil.which('py'):
                try:
                    p = subprocess.run(['py', '-'+v, str(APP/'runtime_check.py'), 'executable'], capture_output=True, timeout=15, text=True, errors='replace', env={k:x for k,x in os.environ.items() if k not in ('PYLAUNCHER_ALLOW_INSTALL','PYLAUNCHER_ALWAYS_INSTALL')})
                    if p.returncode == 0 and p.stdout.strip(): values.append(p.stdout.strip().splitlines()[-1])
                except (OSError, subprocess.TimeoutExpired): pass
        try:
            import winreg
            for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
                for v in versions:
                    try:
                        with winreg.OpenKey(hive, 'SOFTWARE\\Python\\PythonCore\\'+v+r'\InstallPath') as k:
                            values.append(winreg.QueryValueEx(k,'ExecutablePath')[0])
                    except OSError: pass
        except ImportError: pass
    else:
        for v in versions:
            for name in (f'python{v}', f'/opt/homebrew/bin/python{v}', f'/usr/local/bin/python{v}'):
                p = shutil.which(name)
                if p: values.append(p)
    values += [getattr(sys, '_base_executable', sys.executable), sys.executable]
    for name in ('python3','python'):
        p = shutil.which(name)
        if p: values.append(p)
    result = []
    for value in values:
        p = Path(value)
        if p.is_file() and 'windowsapps' not in str(p).lower():
            path = os.path.abspath(value)
            if not any(part.startswith((".venv-runtime", ".venv-build")) for part in Path(path).parts) and os.path.normcase(path) not in [os.path.normcase(x) for x in result]: result.append(path)
    return result


class Installer:
    def __init__(self, target, build=False, smoke=False):
        self.target = Path(target).absolute()
        self.build = build
        self.smoke = smoke
        self.events = []
        self.reqs = ['-r', str(APP/'requirements.txt')]
        if build: self.reqs += ['-r', str(ROOT/'packaging'/'requirements-build.txt')]
        self.log = ROOT/'logs'/f'recovery-{uuid.uuid4().hex}.json'
        self.log.parent.mkdir(exist_ok=True)
        self.probed = {}
        self.backup = None
    @property
    def exe(self): return self.target/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    def run(self, cmd, stage, timeout=120):
        cmd = [str(x) for x in cmd]
        print('MMC: '+stage, file=sys.stderr, flush=True)
        event = {'stage':stage,'executable':cmd[0]}
        try:
            # No shell, no inline source, no dependence on the console encoding.
            env = dict(os.environ, PYTHONUTF8='1', PIP_DISABLE_PIP_VERSION_CHECK='1', PIP_NO_INPUT='1')
            env.pop('PYTHONPATH', None); env.pop('PYTHONHOME', None)
            p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout, env=env)
            event.update(code=p.returncode, output=p.stdout.decode('utf-8',errors='replace')[-16000:]); ok=p.returncode==0
        except (OSError, subprocess.TimeoutExpired) as exc:
            event.update(code=None, error=type(exc).__name__, output=str(exc)[-2000:]); ok=False
        self.events.append(event)
        if not ok: print(f'MMC: {stage} failed; trying next permitted route. See {self.log}',file=sys.stderr,flush=True)
        return ok
    def fingerprint(self):
        h=hashlib.sha256()
        files=list(APP.glob('*.py'))+list((APP/'mcrmeta').glob('*.py'))+[APP/'requirements.txt',APP/'requirements-full.txt',ROOT/'VERSION']
        for f in sorted(files):
            h.update(str(f.relative_to(ROOT)).encode()); h.update(f.read_bytes())
        return h.hexdigest()
    def verify(self, exe, fresh=False):
        if not Path(exe).is_file(): return False
        if not all((self.run([exe,APP/'runtime_check.py','base'],'base preflight'), self.run([exe,'-m','pip','check'],'pip check'), self.run([exe,APP/'runtime_check.py','runtime'],'runtime imports'))): return False
        if self.build and not self.run([exe,APP/'runtime_check.py','build'],'builder dependency versions'): return False
        if self.build and not self.run([exe,'-m','PyInstaller','--version'],'builder preflight'): return False
        stamp=self.target/'mmc-smoke.sha256'
        fingerprint=self.fingerprint()
        try: valid_stamp=stamp.read_text(encoding='ascii').strip()==fingerprint
        except OSError: valid_stamp=False
        if self.smoke or (not self.build and (fresh or not valid_stamp)):
            with tempfile.TemporaryDirectory(prefix='MMC smoke ') as td:
                report=Path(td)/'report.json'
                if not self.run([exe,APP/'launcher.py','--self-test',report],'application smoke',180): return False
                try:
                    from runtime_policy import smoke_valid
                    data=json.loads(report.read_text(encoding='utf-8'))
                    if not smoke_valid(data,sys.platform) or data.get('version') != (ROOT/'VERSION').read_text(encoding='utf-8').strip(): return False
                except (OSError, ValueError): return False
            stamp.write_text(fingerprint,encoding='ascii')
        return True
    def attempt(self, candidate, profile):
        wheelhouse=ROOT/'wheelhouse'
        if profile.startswith('offline') and not wheelhouse.is_dir(): return False
        if candidate not in self.probed:
            self.probed[candidate]=self.run([candidate,APP/'runtime_check.py','base'],'candidate preflight')
        if not self.probed[candidate]: return False
        # No reuse of partially installed dependencies between different plans.
        self.remove_target()
        if not self.run([candidate,'-m','venv',self.target],'create environment',180): return False
        options=['--only-binary=:all:','--retries','2','--timeout','30']
        if profile.startswith('offline'): options+=['--no-index','--find-links',str(wheelhouse)]
        if profile in ('fresh','compat'): options+=['--no-cache-dir']
        if profile=='compat': options+=['-c',str(ROOT/'packaging'/'constraints-compat.txt')]
        reqs = self.reqs.copy()
        if profile in ('offline-full','full'):
            reqs[1] = str(APP/'requirements-full.txt')
        if not self.run([self.exe,'-m','pip','install',*options,*reqs],f'dependencies {profile}',600): return False
        return self.verify(self.exe, fresh=True)
    @property
    def journal(self): return self.target.with_name(self.target.name+'.install-journal.json')
    def remove_target(self):
        if linked(self.target): raise RuntimeError('Refusing linked environment')
        if self.target.exists(): shutil.rmtree(self.target)
    def recover_interrupted(self):
        if linked(self.journal): raise RuntimeError('Refusing linked journal')
        if not self.journal.exists(): return
        data=json.loads(self.journal.read_text(encoding='utf-8'))
        backup=data.get('backup')
        if backup is not None:
            prefix=self.target.name+'.old-'
            if not isinstance(backup,str) or not backup.startswith(prefix) or len(backup)!=len(prefix)+32 or any(c not in '0123456789abcdef' for c in backup[len(prefix):]):
                raise RuntimeError('Invalid backup identity in journal')
            old=self.target.with_name(backup)
            if linked(old): raise RuntimeError('Refusing linked backup')
            if old.exists():
                self.remove_target();old.rename(self.target)
            elif not self.target.exists(): raise RuntimeError('Previous runtime not found; preserving evidence')
        else: self.remove_target()
        self.journal.unlink()
        self.events.append({'interrupted_install_recovered':True})
    def execute(self):
        if linked(self.target): raise RuntimeError('Refusing linked environment directory')
        lock=self.target.with_name(self.target.name+'.install-lock')
        success=False
        with installation_lock(lock):
            try:
                self.recover_interrupted()
                if self.verify(self.exe): success=True; return self.exe
                if self.target.exists(): self.backup=self.target.with_name(self.target.name+'.old-'+uuid.uuid4().hex)
                # Persist journal before any destructive operation. User memory is outside this environment.
                atomic_json(self.journal,{'backup':self.backup.name if self.backup else None})
                if self.backup is not None: self.target.rename(self.backup)
                winner=recover(discover(),self.attempt)
                if winner is None: raise RuntimeError('All allowed Python/dependency routes failed. See '+str(self.log))
                self.events.append({'selected':winner})
                self.journal.unlink()
                success=True
                if self.backup is not None and self.backup.exists():
                    try: shutil.rmtree(self.backup)
                    except OSError as exc: self.events.append({'backup_retained':str(self.backup),'error':str(exc)})
                return self.exe
            finally:
                try:
                    if not success and self.journal.exists(): self.recover_interrupted()
                finally:
                    self.log.write_text(json.dumps({'success':success,'platform':sys.platform,'events':self.events},ensure_ascii=False,indent=2),encoding='utf-8')


def main():
    p=argparse.ArgumentParser();p.add_argument('--target',choices=('.venv-runtime','.venv-build'),required=True);p.add_argument('--build',action='store_true');p.add_argument('--smoke',action='store_true');a=p.parse_args()
    try:
        result=Installer(ROOT/a.target,a.build,a.smoke).execute()
        print(result); return 0
    except Exception as exc: print(f'MMC: {exc}',file=sys.stderr);return 1

if __name__=='__main__': sys.exit(main())
