"""Fail closed: no release with missing native packages or invalid installed smoke reports."""
import hashlib, json, shutil, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from runtime_policy import smoke_valid

def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def require_receipt(p,r,version,platform):
    f=p.with_name(p.name+'.receipt.json')
    d=json.loads(f.read_text(encoding='utf-8-sig'))
    data=json.loads(r.read_text(encoding='utf-8-sig'))
    expected={'schema':1,'package':p.name,'sha256':digest(p),'smoke_report':r.name,'smoke_sha256':digest(r),'platform':platform,'machine':data['machine'],'version':version,'installed':True,'executed':True,'removed':True}
    if d != expected or any(d[k] is not True for k in ('installed','executed','removed')):raise ValueError(f'Invalid exact-package receipt {f}')
    return f

def assemble(incoming, output, tag, root):
    if tag != 'v'+(root/'VERSION').read_text().strip(): raise ValueError('tag != VERSION')
    expected={'MMC-Windows-x64':('MMC-Setup-x64.exe','smoke-installed.json','win32'),
      'MMC-Linux-x64':('MMC-Linux-x64.deb','smoke-linux-installed.json','linux'),
      'MMC-macOS-arm64':('MMC-macOS-arm64.pkg','smoke-macarm-installed.json','darwin'),
      'MMC-macOS-x64':('MMC-macOS-x64.pkg','smoke-macintel-installed.json','darwin')}
    assets=[]
    for folder,(package,report,osname) in expected.items():
        d=incoming/folder;p=d/package;r=d/report
        if not p.is_file() or p.stat().st_size<1024:raise ValueError(f'missing package: {package}')
        report_data=json.loads(r.read_text(encoding='utf-8-sig'))
        archs=('arm64','aarch64') if folder.endswith('arm64') else ('amd64','x86_64')
        if not smoke_valid(report_data,osname) or report_data.get('version')!=tag[1:] or str(report_data.get('machine','')).lower() not in archs:raise ValueError(f'invalid {report}')
        with p.open('rb') as binary:
            magic=binary.read(8)
        expected_magic={'.exe':b'MZ','.deb':b'!<arch>\n','.pkg':b'xar!'}[p.suffix]
        if not magic.startswith(expected_magic):raise ValueError(f'invalid package header {package}')
        if osname=='win32':
            status=json.loads((d/'build-status.json').read_text(encoding='utf-8-sig'))
            if status.get('exact_production_installer_tested') is not True:raise ValueError('Production Windows installer not tested')
        assets.extend([p,r,require_receipt(p,r,tag[1:],osname)])
    portable=incoming/'MMC-Windows-x64'/'MMC-Portable-x64.zip'
    if not portable.is_file() or portable.stat().st_size<1024:raise ValueError('missing portable Windows')
    import zipfile
    if not zipfile.is_zipfile(portable):raise ValueError('invalid Windows portable ZIP')
    portable_report=portable.with_name('smoke-portable.json')
    data=json.loads(portable_report.read_text(encoding='utf-8-sig'))
    if not smoke_valid(data,'win32') or data.get('version')!=tag[1:] or data.get('machine','').lower() not in ('amd64','x86_64'):raise ValueError('Invalid portable report')
    assets.extend([portable,portable_report,require_receipt(portable,portable_report,tag[1:],'win32')])
    for d in expected:
        assets.extend((incoming/d).glob('dependencies*.txt'))
    if output.exists():raise ValueError('output already exists')
    output.mkdir(parents=True)
    for p in assets:shutil.copy2(p,output/p.name)
    with (output/'SHA256SUMS.txt').open('w',encoding='ascii') as f:
        for p in sorted(output.iterdir()):
            if p.suffix not in ('.exe','.zip','.deb','.pkg'):continue
            h=hashlib.sha256()
            with p.open('rb') as src:
                for chunk in iter(lambda:src.read(1024*1024),b''):h.update(chunk)
            f.write(f'{h.hexdigest()}  {p.name}\n')
if __name__=='__main__':assemble(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],Path(__file__).resolve().parents[1])
