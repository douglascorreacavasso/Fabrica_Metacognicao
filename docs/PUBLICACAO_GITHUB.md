# Publicação no GitHub

## Preparação

O nome sugerido é `fabrica-metacognicao`, no perfil `douglascorreacavasso`. Confirme o endereço de contato e escolha a licença antes da publicação. O ZIP inclui material histórico em `archives/` para preservar a origem, mas essa pasta está no `.gitignore` porque inclui referências externas e requer avaliação de licenças. Revise também os relatórios históricos antes de publicação. Não force a inclusão de bases privadas, dados de usuários ou mídias sensíveis.

1. Extraia o ZIP e copie o conteúdo da pasta do projeto, incluindo `.github` e `.gitignore`, para o repositório local.
2. Faça commit e push. No GitHub Desktop, confira os arquivos antes de confirmar o commit. Não adicione a pasta `archives/` sem revisão.
3. Na aba **Actions**, execute manualmente **Windows installer**. O fluxo executará testes, compilação, teste do EXE, instalação/desinstalação e gerará o artefato `MMC-Windows-x64` se todas as etapas passarem.
4. Para publicar a release, crie e envie a tag `v31.2.0`. O fluxo publica automaticamente `MMC-Setup-x64.exe`, relatórios e SHA-256 após sucesso. Se a organização restringir escrita do token, ajuste permissões ou publique manualmente os artefatos verificados.
5. Em Settings → Pages, selecione Deploy from a branch, `main` e `/ (root)`. O `index.html` será a página inicial. A página `install.html` contém o passo a passo. Em hospedagem GitHub Pages de projeto, o link é ajustado automaticamente conforme proprietário e repositório; em outro domínio revise `assets/site.js`.
6. Abra a página e teste os links da release em uma sessão sem login. Faça homologação manual do instalador em Windows 10/11 x64.

```sh
git add .
git commit -m "Organiza MMC 31.2.0 para publicacao"
git push
git tag v31.2.0
git push origin v31.2.0
```

O fluxo manual gera um artefato, mas não publica release. A tag aciona publicação após validação. O instalador não foi compilado neste ambiente Linux; não publique uma release vazia como produto pronto.
