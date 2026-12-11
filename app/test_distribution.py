"""Regression tests: fixtures only for release-gating, real paths for export."""
import importlib.util, json, tempfile, unittest, zipfile
from pathlib import Path
from runtime_policy import runtime_ok,smoke_valid,lab_controls,safe_export,atomic_json
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('release_gate',ROOT/'scripts'/'assemble-release.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
receipt_spec=importlib.util.spec_from_file_location('receipt',ROOT/'scripts'/'package-receipt.py');receipt_module=importlib.util.module_from_spec(receipt_spec);receipt_spec.loader.exec_module(receipt_module)
class DistributionTests(unittest.TestCase):
    def test_py314(self):
        self.assertTrue(runtime_ok(3,14,64,'AMD64'));self.assertFalse(runtime_ok(3,14,64,'AMD64',True));self.assertFalse(runtime_ok(3,14,32,'x86'))
        self.assertIn('pyinstaller==6.22.3',(ROOT/'packaging'/'requirements-build.txt').read_text())
    def test_gui_policy(self):
        self.assertFalse(lab_controls(False,['x'],None,3)['export']);self.assertFalse(any(lab_controls(True,['x'],{'ok':True},3).values()))
    def test_protect_exports(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);d=p/'m.sqlite';f=p/'a.txt';f.write_text('intact');d.write_text('memory')
            for candidate in (d,Path(str(d)+'-wal'),f,p/'foo'/'..'/'a.txt'): self.assertFalse(safe_export(candidate,d,[f]))
            safe=p/'relatorio.json';self.assertTrue(safe_export(safe,d,[f]));atomic_json(safe,{'x':'ação'});old=safe.read_bytes()
            with self.assertRaises(ValueError):atomic_json(safe,{'bad':float('inf')})
            self.assertEqual(old,safe.read_bytes());self.assertFalse(list(p.glob('.mmc-export-*')))
    def fixtures(self,p):
        # Artificial headers to test the release gate; not real native packages.
        items=[('MMC-Windows-x64','MMC-Setup-x64.exe','smoke-installed.json','win32','AMD64',b'MZ'),('MMC-Linux-x64','MMC-Linux-x64.deb','smoke-linux-installed.json','linux','x86_64',b'!<arch>\n'),('MMC-macOS-arm64','MMC-macOS-arm64.pkg','smoke-macarm-installed.json','darwin','arm64',b'xar!'),('MMC-macOS-x64','MMC-macOS-x64.pkg','smoke-macintel-installed.json','darwin','x86_64',b'xar!')]
        for folder,name,report,osname,arch,header in items:
            d=p/folder;d.mkdir(parents=True);(d/name).write_bytes(header+b'0'*2000)
            (d/report).write_text(json.dumps({'ok':True,'interface':True,'navegacao_e_preservacao':True,'cenarios':9,'verificacoes':47,'platform':osname,'machine':arch,'version':(ROOT/'VERSION').read_text().strip()}))
            receipt_module.receipt(d/name,d/report,osname,d/(name+'.receipt.json'),(ROOT/'VERSION').read_text().strip())
        w=p/'MMC-Windows-x64';(w/'build-status.json').write_text('{"exact_production_installer_tested":true}')
        with zipfile.ZipFile(w/'MMC-Portable-x64.zip','w') as z:z.writestr('fixture',b'x'*2000)
        (w/'smoke-portable.json').write_bytes((w/'smoke-installed.json').read_bytes())
        receipt_module.receipt(w/'MMC-Portable-x64.zip',w/'smoke-portable.json','win32',w/'MMC-Portable-x64.zip.receipt.json',(ROOT/'VERSION').read_text().strip())
    def test_tampered_package(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);self.fixtures(p);f=p/'MMC-Linux-x64'/'MMC-Linux-x64.deb';f.write_bytes(f.read_bytes()+b'change')
            with self.assertRaises(ValueError):module.assemble(p,p/'out','v'+(ROOT/'VERSION').read_text().strip(),ROOT)
    def test_release_missing(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);self.fixtures(p);(p/'MMC-Linux-x64'/'MMC-Linux-x64.deb').unlink()
            with self.assertRaises(ValueError):module.assemble(p,p/'out','v'+(ROOT/'VERSION').read_text().strip(),ROOT)
            self.assertFalse((p/'out').exists())
    def test_release_wrong_platform(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);self.fixtures(p);f=p/'MMC-macOS-arm64'/'smoke-macarm-installed.json';r=json.loads(f.read_text());r['machine']='x86_64';f.write_text(json.dumps(r))
            with self.assertRaises(ValueError):module.assemble(p,p/'out','v'+(ROOT/'VERSION').read_text().strip(),ROOT)
    def test_release_complete_fixture(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);self.fixtures(p);module.assemble(p,p/'out','v'+(ROOT/'VERSION').read_text().strip(),ROOT);self.assertEqual(5,len((p/'out'/'SHA256SUMS.txt').read_text().splitlines()))
    def test_release_wrong_version(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);self.fixtures(p)
            with self.assertRaises(ValueError):module.assemble(p,p/'out','v0',ROOT)
if __name__=='__main__':unittest.main()
