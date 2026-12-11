# Verificação da preparação 31.0.1

Executado no ambiente Linux desta revisão:
- 43 testes unitários/de integração da MMC31: aprovados (`testes_31_0_1.txt`).
- 1.000 ciclos de regressão com 21 perfis: 21.000 execuções aprovadas, nenhuma falha (`regressao_31_0_1.json`). Não é uma repetição da bancada histórica completa.
- Compilação Python: aprovada.
- Autoteste do launcher com dados temporários, texto, PNG, SQLite, recuperação lexical e Tk: aprovado (`smoke_linux_31_0_1.json`).
- Abertura da interface em Xvfb, tamanho mínimo e seis botões: aprovado.
- Validação de caminhos locais e âncoras das páginas HTML, leitura do ICO em múltiplas resoluções e parsing YAML: aprovados.
- Comparação dos arquivos do programa com o ZIP MMC31: arquivos originais preservados byte a byte, salvo interface (ícone/versão) e scripts de entrada. Resultados históricos não regravados.

Pendente: execução do GitHub Actions no repositório de destino, compilação de binários Windows, execução do instalador, homologação Windows 10/11, assinatura digital, teste dos links de release após publicação. O script Windows foi preparado, não executado neste ambiente. O nome de repositório sugerido e o e-mail de contato devem ser verificados pelo autor antes de tornar públicos. Nenhuma publicação realizada.
