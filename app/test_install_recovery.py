import unittest, tempfile, os, json, sys, subprocess
from pathlib import Path
from unittest.mock import patch
from install_recovery import recover, Installer, PROFILES, ROOT, installation_lock

class RecoveryTests(unittest.TestCase):
    def test_fallback_and_dedup(self):
        seen=[]
        def attempt(c,p):
            seen.append((c,p)); return (c,p)==('b','fresh')
        self.assertEqual(recover(['a','a','b','c'],attempt),('b','fresh'))
        self.assertEqual(len(seen),len(PROFILES)+PROFILES.index('fresh')+1)
        self.assertEqual(len(set(seen)),len(seen))
    def test_exhaustion(self):
        self.assertIsNone(recover(['a','b'],lambda *_:False))
        self.assertIsNone(recover([],lambda *_:True))
    def test_rollback_existing(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'.venv-runtime';p.mkdir();(p/'sentinel').write_text('original',encoding='utf-8')
            i=Installer(p);i.log=Path(td)/'log.json'
            def fail(c,profile):
                p.mkdir(exist_ok=True);(p/'partial').touch();return False
            with patch.object(i,'verify',return_value=False),patch.object(i,'attempt',side_effect=fail),patch('install_recovery.discover',return_value=['x']):
                with self.assertRaises(RuntimeError):i.execute()
            self.assertEqual((p/'sentinel').read_text(encoding='utf-8'),'original');self.assertFalse((p/'partial').exists());self.assertFalse(json.loads(i.log.read_text(encoding='utf-8'))['success'])
    def test_cleanup_new(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'.venv-runtime';i=Installer(p);i.log=Path(td)/'log.json'
            def fail(c,profile):p.mkdir(exist_ok=True);return False
            with patch.object(i,'verify',return_value=False),patch.object(i,'attempt',side_effect=fail),patch('install_recovery.discover',return_value=['x']):
                with self.assertRaises(RuntimeError):i.execute()
            self.assertFalse(p.exists());self.assertFalse(i.journal.exists())
    def test_lock(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'.venv-runtime';lock=p.with_name(p.name+'.install-lock');lock.touch();i=Installer(p)
            with installation_lock(lock):
                with self.assertRaises(RuntimeError):i.execute()
            with installation_lock(lock): pass
            self.assertTrue(lock.exists())
    def test_interrupted_process_recovers_old(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'.venv-runtime';p.mkdir();(p/'sentinel').write_text('original',encoding='utf-8')
            # Real process dies holding the lock after moving the old environment and creating a partial one.
            code="""import sys,os,uuid
from pathlib import Path
sys.path.insert(0,sys.argv[1]);from install_recovery import installation_lock
from runtime_policy import atomic_json
p=Path(sys.argv[2]);old=p.with_name(p.name+'.old-'+uuid.uuid4().hex)
with installation_lock(p.with_name(p.name+'.install-lock')):
 atomic_json(p.with_name(p.name+'.install-journal.json'),{'backup':old.name})
 p.rename(old);p.mkdir();(p/'partial').touch();os._exit(77)
"""
            proc=subprocess.run([sys.executable,'-c',code,str(ROOT/'app'),str(p)],timeout=30)
            self.assertEqual(proc.returncode,77)
            i=Installer(p);i.log=Path(td)/'log.json'
            with patch.object(i,'verify',side_effect=lambda _: (p/'sentinel').exists()):self.assertEqual(i.execute(),i.exe)
            self.assertEqual((p/'sentinel').read_text(encoding='utf-8'),'original');self.assertFalse((p/'partial').exists());self.assertFalse(i.journal.exists())
    def test_timeout_and_missing(self):
        with tempfile.TemporaryDirectory() as td:
            i=Installer(Path(td)/'venv');i.log=Path(td)/'log.json'
            self.assertFalse(i.run([sys.executable,'-c','import time; time.sleep(3)'],'timeout',.05))
            self.assertFalse(i.run([Path(td)/'missing'],'missing'))
            self.assertEqual([e['error'] for e in i.events],['TimeoutExpired','FileNotFoundError'])
    def test_utf8_and_versions(self):
        v=(ROOT/'VERSION').read_text(encoding='utf-8').strip()
        for name in ('index.html','install.html','index.js','README.md','app/launcher.py','packaging/installer.iss','packaging/windows-version.txt'):
            content=(ROOT/name).read_text(encoding='utf-8');self.assertIn(v,content,name)
            for marker in ('Ã§','Ã£','Ãª','Â·','\ufffd'):self.assertNotIn(marker,content,name)
        for name in ('index.html','install.html'):
            self.assertIn('charset="utf-8"',(ROOT/name).read_text(encoding='utf-8').lower())
    def test_existing_verified_reused(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'.venv-runtime';p.mkdir();i=Installer(p);i.log=Path(td)/'log.json'
            with patch.object(i,'verify',return_value=True),patch('install_recovery.discover') as d:
                self.assertEqual(i.execute(),i.exe);d.assert_not_called()
if __name__=='__main__':unittest.main()
