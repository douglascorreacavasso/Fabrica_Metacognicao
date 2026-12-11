/* Desktop release selection: no silent architecture guesses for ambiguous Macs. */
(function(root){
'use strict';
const VERSION='31.3.3';
const files={win64:'MMC-Setup-x64.exe',linux64:'MMC-Linux-x64.deb',macarm:'MMC-macOS-arm64.pkg',macintel:'MMC-macOS-x64.pkg'};
const labels={win64:'Windows 10/11 · x64',linux64:'Ubuntu/Debian compatível · x64',macarm:'macOS · Apple Silicon',macintel:'macOS · Intel'};
function detect(ua='',platform='',hint={},touch=0){
 const u=String(ua),p=String(platform),h=String(hint.platform||''),a=String(hint.architecture||''),b=String(hint.bitness||'');
 if (/Android|iPhone|iPad|iPod|Mobile|CrOS/i.test(u)||(/Mac/i.test(p)&&touch>1))return null;
 if (/Windows/i.test(h+' '+p+' '+u)){
   if (/arm/i.test(a)||/ARM64|aarch64/i.test(u)||b==='32')return null;
   return (/x86|x64|amd64/i.test(a)&&b==='64')||/Win64|WOW64|x64|amd64/i.test(u)?'win64':null;
 }
 if (/macOS|Mac/i.test(h+' '+p+' '+u)){
   if (/arm|aarch/i.test(a))return 'macarm';
   if (/x86|x64|amd64/i.test(a)&&b==='64')return 'macintel';
   return null; // Safari and Chrome may report Intel even on Apple Silicon
 }
 if (/Linux/i.test(h+' '+p+' '+u)){
   if (/arm|aarch/i.test(a+' '+p+' '+u)||b==='32')return null;
   return (/x86|x64|amd64/i.test(a)&&b==='64')||/x86_64|amd64/i.test(p+' '+u)?'linux64':null;
 }
 return null;
}
function repoFor(host,path){
 const m=String(host).match(/^([a-z0-9-]+)\.github\.io$/i), project=String(path).split('/').filter(Boolean)[0];
 return m&&project&&/^[a-zA-Z0-9_.-]+$/.test(project)&&!project.endsWith('.html')?`${m[1]}/${project}`:'douglascorreacavasso/Fabrica_Metacognicao';
}
function validAssets(release,repo){
 const result={};if(!release||release.draft||release.prerelease||release.tag_name!==`v${VERSION}`||!Array.isArray(release.assets))return result;
 for(const [key,name] of Object.entries(files)){
   const expected=`https://github.com/${repo}/releases/download/v${VERSION}/${name}`;
   if(release.assets.some(a=>a.name===name&&a.state==='uploaded'&&a.size>0&&a.browser_download_url===expected))result[key]=expected;
 }return result;
}
if(typeof module!=='undefined'&&module.exports)module.exports={detect,repoFor,validAssets,VERSION,files};
if(!root.document)return;
(async()=>{
 const doc=root.document,repo=repoFor(root.location.hostname,root.location.pathname),base=`https://github.com/${repo}`,release=`${base}/releases`;
 for(const a of doc.querySelectorAll('[data-release]'))a.href=release;
 for(const a of doc.querySelectorAll('[data-repo]'))a.href=base;
 const main=doc.querySelector('[data-download-auto]'),status=doc.querySelector('[data-download-status]');
 const nav=root.navigator;let hint={};try{if(nav.userAgentData)hint=await nav.userAgentData.getHighEntropyValues(['platform','architecture','bitness']);}catch(_){ }
 const kind=detect(nav.userAgent,nav.platform,hint,nav.maxTouchPoints);
 if(main){main.href='install.html#downloads';main.textContent=kind?`Baixar para ${labels[kind]}`:'Escolher instalador do computador';}
 try{
  const response=await fetch(`https://api.github.com/repos/${repo}/releases/tags/v${VERSION}`,{signal:AbortSignal.timeout(8000)});if(!response.ok)throw Error('release indisponível');
  const assets=validAssets(await response.json(),repo);
  if(main&&kind&&assets[kind])main.href=assets[kind];
  for(const a of doc.querySelectorAll('[data-package]')){const k=a.dataset.package;if(assets[k]){a.href=assets[k];a.textContent='Baixar · '+labels[k];}else{a.href=release;a.textContent='Consultar release · '+labels[k];}}
  if(status)status.textContent=Object.keys(assets).length?'Selecione o pacote correspondente. Não é necessário instalar Python separadamente.':'Nenhum pacote validado nesta release.';
 }catch(_){if(status)status.textContent='Release ainda indisponível ou não foi possível verificá-la. Consulte Releases; não há download fictício.';for(const a of doc.querySelectorAll('[data-package]'))a.href=release;}
})();
})(typeof window!=='undefined'?window:globalThis);
