/* GitHub Pages project path determines release target. Fallback is the proposed slug. */
(() => {
  let repo = 'douglascorreacavasso/fabrica-metacognicao';
  const match = location.hostname.match(/^([a-z0-9-]+)\.github\.io$/i);
  const project = location.pathname.split('/').filter(Boolean)[0];
  if (match && project && !project.endsWith('.html')) repo = `${match[1]}/${project}`;
  const base = `https://github.com/${repo}`;
  for (const a of document.querySelectorAll('[data-release]')) a.href = base + '/releases';
  for (const a of document.querySelectorAll('[data-installer]')) a.href = base + '/releases/latest/download/MMC-Setup-x64.exe';
  for (const a of document.querySelectorAll('[data-repo]')) a.href = base;
})();
