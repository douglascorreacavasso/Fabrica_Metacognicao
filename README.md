# Fábrica de Metacognição — MMC 31.2.0

![Símbolo da Fábrica de Metacognição](assets/logo.png)

**Autor e idealizador:** Douglas Corrêa Cavasso  
**Contato:** [douglas.cavasso@gmail.com](mailto:douglas.cavasso@gmail.com)  
**Plataforma:** aplicação desktop local, com distribuição Windows x64 preparada.  
**Projeto independente:** desenvolvido para pesquisa e futura integração à memória do Nerael.

## O que é

A Fábrica de Metacognição investiga dados, organiza evidências, propõe métodos de análise, registra falhas e recupera experiências anteriores. O objetivo é estudar como uma IA pode aprimorar a forma pela qual aprende e gerencia sua própria memória, sem alterar diretamente o sistema Nerael durante o desenvolvimento.

A aplicação funciona localmente. A página `index.html` é uma apresentação do produto e não executa o motor Python no navegador.

## Download e instalação

Acesse a seção **Releases** do repositório no GitHub e procure `MMC-Setup-x64.exe` e `SHA256SUMS.txt`. O instalador só estará disponível depois que o fluxo Windows terminar com sucesso e os arquivos forem publicados. Não há um instalador compilado dentro deste pacote-fonte.

1. Baixe o instalador da release oficial.
2. Compare seu SHA-256 com o arquivo de checksums.
3. Execute o instalador e abra **Fábrica de Metacognição** no menu Iniciar.
4. Selecione arquivos ou uma pasta, execute a análise e examine os diagnósticos, evidências e receitas.

O instalador preparado usa instalação por usuário, sem Python pré-instalado, com atalho no menu Iniciar e opção de atalho na área de trabalho. O executável e o instalador serão gerados no Windows, com PyInstaller e Inno Setup. Não estão assinados digitalmente; não ignore avisos de segurança sem verificar a origem.

**Alternativa já disponível no código-fonte:** instale Python 3.11 ou 3.12 com Tk e execute `app/iniciar_windows.bat` (Windows) ou `sh app/iniciar_linux_mac.sh` (Linux/macOS). O primeiro uso por código-fonte pode exigir internet para instalar as dependências. Leia [o manual de instalação](docs/INSTALACAO.md) e a [página de instalação](install.html).

## Uso direto e aprendizagem opcional

O programa abre diretamente na área de análise, sem aula obrigatória. Se desejar, clique em **Como funciona** no topo para entender o objetivo e os limites. Em **Modo aula**, escolha um dos nove cenários, gere os arquivos fictícios, execute o teste, valide cada critério e exporte um relatório com suas observações. Os dados de aula ficam em uma memória temporária isolada. Veja o [guia de beta testers](docs/GUIA_BETA.md).

## Funcionalidades atuais

| Frente | Capacidade atual |
|---|---|
| Identificação automatizada | Classificação de arquivos e lotes por assinatura, extensão e estrutura |
| Texto | Métricas, trechos amostrais e indexação lexical |
| Imagem | Dimensões, cores e contraste |
| Áudio | Duração, canais e características do sinal |
| Vídeo | Amostragem de quadros e propriedades estruturais |
| Grafos | Nós, arestas, integridade, componentes e métricas |
| SQLite | Inventário em leitura e adaptador explícito de grafos |
| Memória | SQLite local, evidências, episódios, feedback, falhas e afirmações temporais |
| Receitas | Validação de pré-condições e síntese simbólica de planos por busca |
| Motores | Fórmulas (MFO), regras (MRE), receitas (MRC), padrões (MCR) e metacognição (MMC) |
| Interface | Área de trabalho imediata, explicação opcional, 9 cenários guiados, fontes, diagnóstico, evidências, receitas, busca e exportação JSON |

## Arquitetura

```text
Arquivos / grafos / SQLite
        ↓ identificação e extração limitada
Observações e diagnósticos
        ↓ escolha e síntese de métodos
Evidências + receitas + reflexão
        ↓ persistência SQLite e recuperação lexical
Exportação candidata (JSON)
        ↓ integração futura, com validação independente
Nerael
```

Não há promoção automática de hipóteses a fatos nem escrita no grafo de origem. A análise de mídia é estrutural e estatística; não equivale a compreensão semântica, OCR ou transcrição automática.

## Organização

```text
README.md                apresentação e início rápido
index.html               página pública do projeto
install.html             instalação e download
assets/                  identidade visual e ícone ICO
app/                     código ativo, motores e testes
app/RESULTADOS/          evidências históricas e resultados de bancadas
docs/                    manuais, pesquisa, arquitetura e histórico
packaging/               configuração do instalador Windows
scripts/                 compilação e verificações
.github/workflows/       CI e publicação automatizada de releases
archives/                base histórica preservada no ZIP (ignorada pelo Git)
```

## Documentação

- [Instalação e distribuição Windows](docs/INSTALACAO.md)
- [Manual de uso e integração](docs/USO_E_ARQUITETURA.md)
- [Publicar no GitHub](docs/PUBLICACAO_GITHUB.md)
- [Manual técnico original MMC 29–31](docs/manual-tecnico-original.md)
- [Relatório da MMC 31](docs/relatorios/RELATORIO_MMC31.md)
- [Pesquisa da MMC 31](docs/pesquisa/PESQUISA_MMC31.md)
- [Segurança e privacidade](SECURITY.md)
- [Histórico de alterações](CHANGELOG.md)
- [Autoria e condições de distribuição](AUTHORS.md)

## Desenvolvimento e testes

Na raiz, após instalar as dependências:

```sh
python -m pip install -r app/requirements.txt
python -m unittest discover -s app -v
python -m compileall -q app
python app/bancada31.py --ciclos 1000 --saida regressao-local.json
```

Para uma bancada extensa, use `--ciclos 100000` e um caminho de saída novo. Os resultados da MMC 31 original registram 100 mil ciclos com 21 perfis determinísticos (2,1 milhões de execuções). Não são agentes LLM independentes. O resultado histórico não garante desempenho em todos os dados. A revisão de empacotamento tem relatório próprio em `docs/relatorios/VERIFICACAO_31_0_1.md`.

## Privacidade e limites

A interface mantém a memória em `~/.mmc29/memoria.sqlite` por compatibilidade. Ela pode armazenar nomes de arquivos, hashes, características, trechos textuais e feedback. Faça backup antes de atualizar, não publique essa base e proteja relatórios com dados sensíveis. A aplicação não tem serviço de upload. Não execute binários de origem desconhecida.

## Licença

O autor ainda não definiu uma licença de distribuição para esta publicação. Não se presume licença de código aberto. Os materiais históricos e de terceiros exigem revisão de direitos antes de publicação; a pasta `archives/` permanece no pacote de entrega e é ignorada por padrão pelo Git.
