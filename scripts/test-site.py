"""Real Chromium rendering, with embedded local assets and a mocked release API. No network or actual downloads."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,json,re
ROOT=Path(__file__).resolve().parents[1];repo='douglascorreacavasso/Fabrica_Metacognicao';version=(ROOT/'VERSION').read_text().strip()
js=(ROOT/'index.js').read_text(encoding='utf-8');css=(ROOT/'assets/site.css').read_text(encoding='utf-8')
logo='data:image/svg+xml;base64,'+base64.b64encode((ROOT/'assets/logo.svg').read_bytes()).decode()
icon='data:image/x-icon;base64,'+base64.b64encode((ROOT/'assets/mmc.ico').read_bytes()).decode()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None,args=['--no-sandbox'])
    done=0
    for width,ua,platform,hasrelease in [(1440,'Mozilla Windows NT 10.0; Win64; x64','Win32',True),(1024,'Linux x86_64','Linux x86_64',True),(390,'iPhone','iPhone',True),(1280,'Macintosh; Intel Mac OS X','MacIntel',True),(1280,'Mozilla Windows NT 10.0; Win64; x64','Win32',False)]:
        ctx=browser.new_context(viewport={'width':width,'height':900},user_agent=ua,has_touch=width<500)
        names=['MMC-Setup-x64.exe','MMC-Linux-x64.deb','MMC-macOS-arm64.pkg','MMC-macOS-x64.pkg'];payload={'tag_name':'v'+version,'draft':False,'prerelease':False,'assets':[{'name':n,'state':'uploaded','size':23456,'browser_download_url':f'https://github.com/{repo}/releases/download/v{version}/{n}'} for n in names]}
        for f in ('index.html','install.html'):
            page=ctx.new_page();html=(ROOT/f).read_text(encoding='utf-8').replace('<script defer src="index.js"></script>','').replace('<link rel="stylesheet" href="assets/site.css">','<style>'+css+'</style>').replace('assets/logo.svg',logo).replace('assets/mmc.ico',icon)
            page.set_content(html)
            page.evaluate('([platform,hasrelease,payload])=>{Object.defineProperty(navigator,"platform",{get:()=>platform});Object.defineProperty(navigator,"userAgentData",{get:()=>undefined});window.fetch=async()=>({ok:hasrelease,json:async()=>payload});}',[platform,hasrelease,payload]);page.add_script_tag(content=js)
            page.wait_for_function("/Selecione o pacote|Release ainda indisponível/.test(document.querySelector('[data-download-status]').textContent)")
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),(width,f)
            if f=='index.html':
                href=page.locator('[data-download-auto]').get_attribute('href')
                if hasrelease and platform=='Win32':assert href.endswith('MMC-Setup-x64.exe'),href
                elif hasrelease and platform.startswith('Linux'):assert href.endswith('MMC-Linux-x64.deb'),href
                else:assert href=='install.html#downloads',href
            elif hasrelease:assert page.locator('[data-package=macarm]').get_attribute('href').endswith('MMC-macOS-arm64.pkg')
            else:assert page.locator('[data-package=macarm]').get_attribute('href').endswith('/releases')
            page.close()
        ctx.close();done+=1
    browser.close()
result={'cenarios_browser':done,'paginas':done*2,'mock_release':True,'downloads_reais':False,'responsividade':True,'assets':'local inline for isolated rendering'};out=ROOT/'docs/relatorios/mmc3133/site-browser.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2),encoding='utf-8');print(result)
