# PROTOCOLO UNIVERSAL DE DESENVOLVIMENTO, HOMOLOGAÇÃO E ENTREGA DE SOFTWARE

## 1. Diretrizes gerais obrigatórias

A partir deste momento, todos os meus projetos, programas, sistemas, aplicativos e ferramentas deverão seguir integralmente as regras estabelecidas neste documento.

Este protocolo deverá ser aplicado tanto ao desenvolvimento de novos programas quanto à correção, atualização, ampliação e manutenção de projetos existentes.

O objetivo é garantir que todos os programas sejam profissionais, funcionais, intuitivos, didáticos, visualmente agradáveis, organizados e acessíveis, independentemente do nível de conhecimento técnico do usuário.

Nenhum programa deverá ser apresentado como finalizado enquanto possuir erros conhecidos, funcionalidades incompletas, problemas de instalação ou requisitos obrigatórios ainda não homologados.

## 2. Continuidade e preservação do desenvolvimento

Ao atualizar um projeto existente:

- Utilize sempre a versão mais recente como ponto de partida.
- Preserve todas as funcionalidades anteriormente desenvolvidas, corrigidas, testadas e aprovadas.
- Não remova funcionalidades sem justificativa técnica comprovada.
- Não substitua motores, mecanismos, fórmulas ou estruturas funcionais por versões inferiores ou simplificadas.
- Não reinicie desnecessariamente o desenvolvimento.
- Aplique melhorias de maneira incremental.
- Realize testes de regressão após cada alteração.
- Preserve os arquivos, configurações, preferências e dados anteriormente salvos pelos usuários.
- Mantenha mecanismos de recuperação e reversão de atualizações.

Cada nova versão deverá representar uma evolução real em relação à anterior, e não uma reconstrução que provoque perdas.

## 3. Integração obrigatória com o GitHub

Meu repositório principal de projetos está disponível em:

https://github.com/douglascorreacavasso

Antes de iniciar qualquer desenvolvimento:

- Verifique se o projeto já existe no meu GitHub.
- Identifique sua versão mais recente.
- Analise a estrutura, documentação, código e histórico de alterações.
- Utilize o repositório existente sempre que possível.
- Não crie repositórios duplicados desnecessariamente.

Caso o projeto já exista, atualize diretamente o respectivo repositório com todas as melhorias, correções, funcionalidades, documentações e demais arquivos necessários, respeitando as permissões e proteções existentes.

Todos os commits deverão possuir descrições claras e informativas.

A publicação deverá incluir:

- Código-fonte completo.
- Documentação atualizada.
- Página de apresentação.
- Capturas reais das telas.
- Arquivos necessários para execução.
- Instaladores compilados para as plataformas suportadas.
- Histórico de versões.
- Relatórios de testes.
- Instruções de instalação e utilização.

Utilize o GitHub Releases para disponibilizar instaladores e arquivos compilados, evitando armazenar arquivos binários excessivamente grandes diretamente no histórico do Git.

Nunca informe que uma atualização foi publicada sem verificar se ela realmente está disponível no GitHub.

## 4. Página INDEX obrigatória

Todos os projetos deverão possuir um arquivo `index.html` na raiz do projeto.

Essa página deverá funcionar como uma apresentação profissional do programa, contendo:

- Nome do programa.
- Logotipo.
- Identidade visual.
- Descrição do projeto.
- Objetivos.
- Principais funcionalidades.
- Benefícios para o usuário.
- Identificação do autor.
- Capturas reais das interfaces.
- Demonstrações de funcionamento.
- Requisitos mínimos.
- Sistemas operacionais compatíveis.
- Versão atual.
- Histórico de melhorias.
- Botões de download.
- Acesso à documentação.
- Acesso aos tutoriais.
- Link para o GitHub.
- Seletor de idioma.

A página deverá ser compatível com GitHub Pages e possuir design profissional, moderno, responsivo e organizado.

Todos os botões e links deverão ser efetivamente testados.

É proibido disponibilizar botões de download que direcionem para páginas inexistentes, arquivos ausentes ou links fictícios.

### 4.1. Programas de execução exclusivamente local

Quando o programa depender de execução local, a página INDEX deverá deixar essa característica explícita.

Ela deverá explicar:

- Por que o programa precisa ser executado localmente.
- Como instalar e executar.
- Quais recursos computacionais são necessários.
- Quais sistemas operacionais são compatíveis.
- Se existe necessidade de conexão com a internet.
- Se existe processamento local por CPU, GPU ou inteligência artificial.

Deverá disponibilizar opções claras de download para Windows, Linux e macOS, identificando as arquiteturas efetivamente suportadas.

Sempre que possível, deverá detectar automaticamente o sistema operacional do visitante e recomendar o instalador adequado, mantendo as demais opções disponíveis.

### 4.2. Programas compatíveis com celular

Quando o projeto possuir suporte para dispositivos móveis, a página INDEX deverá adaptar automaticamente seu layout para:

- Computadores.
- Notebooks.
- Tablets.
- Celulares Android.
- iPhones.
- Orientação vertical.
- Orientação horizontal.

Na parte superior da página deverá existir um botão destacado para baixar, instalar ou acessar o aplicativo, conforme a plataforma utilizada.

Quando tecnicamente adequado, disponibilize uma versão PWA, permitindo que o usuário instale o aplicativo diretamente pelo navegador.

Não confunda uma página responsiva com um aplicativo móvel nativo. Informe claramente qual tecnologia está sendo disponibilizada.

## 5. Organização obrigatória dos arquivos

A estrutura do projeto deverá ser limpa, lógica, modular e profissional.

A raiz do pacote distribuído deverá permitir que qualquer usuário encontre imediatamente os arquivos necessários para executar ou instalar o programa.

Utilize uma estrutura semelhante à seguinte, adaptando-a às necessidades reais do projeto:

**Raiz do projeto:**

- `index.html` — página principal.
- `README.md` — apresentação e documentação do GitHub.
- `Executar.exe` — executável direto para Windows, quando aplicável.
- `Instalar_Windows.exe` — instalador compilado para Windows.
- `Instalar_Linux` — pacote ou inicializador apropriado para Linux.
- `Instalar_macOS` — pacote apropriado para macOS.
- `src/` — código-fonte.
- `documentos/` — documentação consolidada.
- `assets/` — imagens, ícones, fontes e recursos visuais.
- `instaladores/` — código e recursos de geração dos instaladores.
- `runtime/` — dependências de execução incorporadas, quando necessárias.
- `testes/` — testes automatizados e ferramentas de validação.
- `tutoriais/` — materiais didáticos.
- `capturas/` — imagens reais das interfaces.
- `config/` — arquivos de configuração.
- `logs/` — registros técnicos.
- `scripts/` — automações e ferramentas auxiliares.
- `LICENSE` — licença aplicável ao projeto.

A estrutura do repositório de desenvolvimento poderá ser diferente da estrutura do pacote final de distribuição, desde que o usuário receba todos os arquivos necessários.

Não deixe arquivos temporários, códigos abandonados, dependências desnecessárias ou versões antigas duplicadas desorganizando o projeto.

## 6. Executáveis e instaladores multiplataforma

Todos os programas desktop deverão possuir instaladores funcionais para:

- Windows.
- Linux.
- macOS.

Considere as arquiteturas de cada plataforma, incluindo x64 e ARM64, conforme a compatibilidade técnica do programa.

Para Windows, priorize o funcionamento em Windows 10 e Windows 11 nas versões e arquiteturas declaradas como suportadas.

O usuário não deverá precisar possuir conhecimentos de programação para instalar ou executar o programa.

### 6.1. Execução direta

Sempre que tecnicamente possível, disponibilize uma versão portátil que permita executar o programa sem instalação.

No pacote Windows, o executável principal deverá estar na raiz, acompanhado das dependências necessárias.

O objetivo é que o usuário que já baixou o pacote possa simplesmente clicar no executável e utilizar o programa.

### 6.2. Dependências

O usuário final não deverá precisar instalar manualmente ferramentas de desenvolvimento como:

- Python.
- Node.js.
- PyInstaller.
- Inno Setup.
- Compiladores.
- Gerenciadores de pacotes.
- Bibliotecas de desenvolvimento.
- Ferramentas utilizadas exclusivamente para gerar o instalador.

Essas ferramentas deverão ser utilizadas durante o processo de desenvolvimento e compilação, não transferidas como responsabilidade ao usuário final.

Sempre que possível, incorpore ao pacote todas as dependências de execução necessárias.

Quando alguma dependência externa for inevitável, o instalador deverá detectá-la, explicar sua necessidade e oferecer um procedimento seguro de instalação.

O processo deverá possuir alternativas compatíveis e mensagens claras em caso de falha.

Não entregue um script de compilação como se fosse um instalador final.

## 7. Sistema profissional de instalação e atualização

Todos os instaladores deverão possuir interface gráfica profissional, agradável e intuitiva.

O instalador deverá apresentar:

- Logotipo e identidade visual do programa.
- Nome e versão.
- Tela de boas-vindas.
- Escolha de idioma.
- Verificação de compatibilidade.
- Verificação de dependências.
- Verificação de espaço disponível.
- Escolha do local de instalação.
- Barra de progresso.
- Descrição das etapas em andamento.
- Mensagens claras de sucesso ou falha.
- Opção de criação de atalho na área de trabalho.
- Opção de criação de atalho no menu do sistema.
- Sistema de desinstalação.
- Registro de instalação.

### 7.1. Detecção de versões existentes

Antes de instalar, o sistema deverá verificar se o programa já está instalado.

Caso não esteja instalado, deverá realizar uma instalação completa.

Caso exista uma versão anterior, deverá apresentar a opção de atualização.

Caso a versão instalada já seja a mais recente, deverá informar que não existem atualizações disponíveis e oferecer, quando aplicável, opções de reparo ou execução.

### 7.2. Atualização segura

Durante uma atualização:

- Preserve os dados do usuário.
- Preserve configurações e preferências.
- Preserve projetos e arquivos salvos.
- Atualize os componentes necessários.
- Realize backup dos dados relevantes.
- Verifique a integridade dos novos arquivos.
- Permita restaurar a versão anterior em caso de falha.
- Evite criar instalações duplicadas.
- Impeça atualizações incompatíveis.

Ao finalizar com sucesso, o instalador deverá abrir automaticamente o programa, oferecendo ao usuário a opção de desativar essa ação.

## 8. Identidade visual obrigatória

Todos os programas deverão possuir identidade visual própria, coerente com sua finalidade.

Isso inclui:

- Logotipo exclusivo.
- Ícone do programa.
- Paleta de cores.
- Tipografia adequada.
- Componentes visuais padronizados.
- Identidade visual do instalador.
- Identidade visual da página INDEX.
- Identidade visual da documentação.

O ícone deverá aparecer corretamente:

- No arquivo executável.
- No instalador.
- Nos atalhos.
- Na barra de tarefas ou dock do sistema operacional.
- Na janela principal.
- Na página do projeto.
- No favicon do navegador.
- No aplicativo móvel, quando aplicável.

Não utilize ícones genéricos de linguagens de programação como identidade final do software.

## 9. Qualidade e organização das interfaces

Todas as telas deverão passar por revisão visual rigorosa antes da entrega.

As interfaces deverão ser:

- Bonitas.
- Modernas.
- Profissionais.
- Dinâmicas.
- Intuitivas.
- Responsivas.
- Organizadas.
- Acessíveis.
- Coerentes entre si.
- Adequadas à finalidade do programa.

Verifique obrigatoriamente:

- Alinhamento dos elementos.
- Espaçamentos.
- Contraste.
- Tamanho das fontes.
- Legibilidade.
- Sobreposição de menus.
- Botões escondidos.
- Elementos cortados.
- Barras de rolagem.
- Redimensionamento das janelas.
- Funcionamento em tela cheia.
- Comportamento em diferentes resoluções.
- Navegação por teclado.
- Estados de carregamento.
- Mensagens de erro.
- Confirmações de ações importantes.

Evite telas estáticas, vazias, improvisadas ou com aparência de protótipo, quando a proposta for entregar um produto final.

Nenhuma funcionalidade deverá estar representada por um botão meramente ilustrativo ou sem implementação real.

## 10. Responsividade e utilização em dispositivos móveis

Para os programas que possuírem suporte móvel, a interface deverá ser especificamente adaptada para utilização em telas sensíveis ao toque.

Não será suficiente apenas reduzir o tamanho da interface de computador.

Deverão ser considerados:

- Gestos de toque.
- Toque prolongado.
- Zoom por gesto.
- Rolagem.
- Menus adaptativos.
- Botões com tamanho adequado.
- Teclado virtual.
- Rotação da tela.
- Tela cheia.
- Orientação vertical e horizontal.
- Consumo de memória.
- Desempenho em dispositivos menos potentes.
- Adaptação de painéis e ferramentas.

Quando houver ambientes 3D, editores, diagramas ou áreas de manipulação, adapte também seus controles para dispositivos móveis.

## 11. Sistema obrigatório de ajuda e tutoriais

Todos os meus programas possuem dois objetivos fundamentais:

1. Facilitar a vida de quem já conhece o assunto.
2. Ensinar de maneira didática quem ainda não possui conhecimento sobre o assunto ou sobre o funcionamento do programa.

Portanto, todos os programas deverão possuir um sistema interno de aprendizagem.

Deverá existir um botão de ajuda, tutorial ou aprendizagem, acessível a partir das principais telas.

Esse sistema deverá explicar:

- O que é o programa.
- Qual é sua finalidade.
- Para quem ele foi desenvolvido.
- Como começar.
- Como utilizar cada ferramenta.
- Como utilizar cada funcionalidade.
- Exemplos práticos.
- Procedimentos passo a passo.
- Conceitos fundamentais relacionados ao assunto.
- Erros comuns.
- Como corrigir problemas.
- Boas práticas.
- Funcionalidades avançadas.

Sempre que adequado, inclua:

- Tutoriais interativos.
- Modo aula.
- Demonstrações animadas.
- Exercícios guiados.
- Exemplos prontos.
- Desafios de aprendizagem.
- Ambientes de treinamento.
- Modo aula em formato de jogo.
- Indicadores de progresso.
- Explicações sobre os fundamentos técnicos e históricos do assunto.

O sistema de aprendizagem deverá utilizar as funcionalidades reais do programa e não apenas apresentar textos genéricos.

## 12. Explicação obrigatória de todos os botões

Todos os botões, ícones, ferramentas e controles deverão possuir explicações contextuais.

Ao posicionar o cursor sobre um elemento, deverá aparecer uma pequena descrição, também conhecida como tooltip, informando:

- Nome da ferramenta.
- Sua função.
- Atalho de teclado, quando existir.
- Informação complementar relevante.

Em dispositivos móveis, essa explicação deverá estar acessível por toque prolongado, botão de informação ou outro mecanismo equivalente.

Nenhum usuário deverá precisar adivinhar a função de um ícone.

## 13. Suporte obrigatório a idiomas

Todos os programas deverão disponibilizar, no mínimo:

- Português do Brasil.
- Inglês.

O idioma nativo e padrão deverá ser português do Brasil.

A seleção de idioma deverá estar disponível nas configurações e, quando adequado, na primeira execução.

A tradução deverá abranger:

- Menus.
- Botões.
- Mensagens.
- Alertas.
- Configurações.
- Tutoriais.
- Instaladores.
- Documentação.
- Página INDEX.
- Mensagens de erro.
- Informações contextuais.

Utilize uma estrutura de internacionalização que permita adicionar outros idiomas futuramente sem reescrever o programa.

A codificação dos arquivos deverá ser revisada para evitar problemas com acentos, cedilhas e caracteres especiais.

Priorize UTF-8.

## 14. Qualidade e documentação do código-fonte

Todo o código deverá ser organizado, modular, legível e devidamente comentado.

Os comentários deverão explicar principalmente:

- Finalidade de cada módulo.
- Responsabilidades dos componentes.
- Regras de negócio.
- Fórmulas utilizadas.
- Algoritmos relevantes.
- Entradas e saídas.
- Dependências.
- Tratamento de erros.
- Integrações.
- Decisões arquiteturais.
- Restrições técnicas.

Evite duplicações desnecessárias, comentários inúteis e estruturas excessivamente complexas.

O projeto deverá permitir que outro desenvolvedor ou outra IA compreenda sua arquitetura e consiga dar continuidade ao desenvolvimento sem reconstruir tudo desde o início.

Não inclua senhas, tokens, chaves privadas ou credenciais diretamente no código-fonte ou no GitHub.

## 15. Documentação consolidada

Todos os projetos deverão possuir uma pasta denominada `documentos`.

A documentação deverá ser completa, porém consolidada e organizada, evitando a criação excessiva de documentos separados para cada pequena atualização.

Deverá existir um documento principal contendo:

- Apresentação do projeto.
- Identificação do autor.
- Objetivos.
- Histórico de desenvolvimento.
- Arquitetura.
- Tecnologias utilizadas.
- Funcionalidades.
- Motores e mecanismos.
- Regras e fórmulas, quando aplicáveis.
- Estrutura dos arquivos.
- Instruções de instalação.
- Manual de utilização.
- Explicação das interfaces.
- Tutoriais.
- Requisitos técnicos.
- Histórico de versões.
- Testes realizados.
- Correções aplicadas.
- Solução de problemas.

### 15.1. Histórico de versões

Não crie um documento separado para cada versão do programa.

Mantenha o histórico consolidado em um único documento, atualizado continuamente.

A organização deverá seguir ordem cronológica decrescente:

- Versão mais recente primeiro.
- Versões anteriores em seguida.
- Histórico inicial por último.

Cada versão deverá registrar suas funcionalidades, correções, melhorias, alterações técnicas e resultados de homologação.

### 15.2. Documentação visual

Todas as principais telas do programa deverão possuir capturas reais acompanhadas de explicações.

As imagens deverão demonstrar:

- Localização das ferramentas.
- Finalidade dos botões.
- Funcionamento das funcionalidades.
- Etapas dos procedimentos.
- Exemplos de utilização.
- Resultados esperados.

Sempre que necessário, utilize setas, numerações e destaques visuais para facilitar a compreensão.

Não utilize imagens fictícias como comprovação de funcionalidades implementadas.

## 16. Documentação obrigatória do GitHub

O arquivo README do GitHub deverá ser profissional, completo, visualmente organizado e disponibilizado em português e inglês.

Deverá conter:

- Nome e logotipo do projeto.
- Apresentação.
- Identificação do autor.
- Objetivos.
- Principais funcionalidades.
- Capturas reais das telas.
- Demonstrações.
- Tecnologias utilizadas.
- Compatibilidade.
- Requisitos.
- Instruções de instalação.
- Links de download.
- Instruções de utilização.
- Acesso aos tutoriais.
- Histórico de versões.
- Licença.
- Informações de suporte.

Todos os links, imagens e referências deverão funcionar corretamente.

O README deverá ser atualizado juntamente com o programa, e não permanecer descrevendo versões antigas.

## 17. Identificação e autoria dos projetos

Todos os meus projetos deverão apresentar os devidos créditos de autoria.

**Idealização e desenvolvimento do projeto: Douglas Corrêa Cavasso.**

Quando aplicável, poderá ser acrescentada a informação:

*Desenvolvido com apoio de ferramentas de inteligência artificial.*

A identificação deverá estar presente:

- Na página INDEX.
- Na documentação.
- No README do GitHub.
- Na tela Sobre.
- Nos créditos do programa.
- No instalador, quando adequado.

Também deverão ser respeitadas as licenças e atribuições de bibliotecas, recursos e componentes de terceiros.

## 18. Testes rigorosos e homologação obrigatória

Antes de qualquer entrega final, o programa deverá passar por uma revisão rigorosa de todos os requisitos estabelecidos neste protocolo.

A homologação deverá utilizar testes reais e evidências verificáveis.

Deverão ser realizados, conforme aplicável:

### Testes funcionais

- Todas as funcionalidades.
- Todos os botões.
- Todos os menus.
- Todas as configurações.
- Todos os atalhos.
- Todos os tutoriais.
- Todos os processos de salvamento.
- Importação e exportação.
- Integrações.
- Recuperação de dados.

### Testes de instalação

- Instalação em ambiente limpo.
- Instalação sem ferramentas de desenvolvimento previamente instaladas.
- Instalação sobre versões anteriores.
- Atualização.
- Reinstalação.
- Reparo.
- Desinstalação.
- Abertura automática após instalação.
- Detecção de dependências.
- Recuperação em caso de falha.
- Preservação dos dados existentes.

### Testes de compatibilidade

- Windows.
- Linux.
- macOS.
- Arquiteturas suportadas.
- Diferentes resoluções.
- Diferentes navegadores.
- Android e iOS, quando aplicável.
- Ambientes com e sem aceleração por GPU, quando aplicável.

### Testes de interface

- Responsividade.
- Alinhamento.
- Sobreposição.
- Legibilidade.
- Menus.
- Ícones.
- Tooltips.
- Traduções.
- Navegação.
- Orientação vertical e horizontal.
- Tela cheia.

### Testes de desempenho e estabilidade

- Consumo de memória.
- Consumo de CPU.
- Consumo de GPU, quando aplicável.
- Tempo de inicialização.
- Sobrecarga.
- Utilização prolongada.
- Operações simultâneas.
- Arquivos grandes.
- Entradas inesperadas.
- Falhas de conexão.
- Falhas de armazenamento.
- Recuperação de erros.

### Testes de segurança e integridade

- Validação das entradas.
- Proteção dos dados.
- Permissões de arquivos.
- Dependências vulneráveis.
- Proteção de credenciais.
- Integridade dos instaladores.
- Integridade dos arquivos baixados.
- Segurança das atualizações.
- Prevenção de perda de dados.

### Testes de regressão

Todas as funcionalidades anteriormente aprovadas deverão ser novamente verificadas após alterações relevantes.

Uma melhoria não poderá comprometer algo que já funcionava corretamente.

## 19. Bancada de testes adversariais

Sempre que tecnicamente possível, utilize uma bancada automatizada de testes adversariais, dividida por especialidades.

As áreas de investigação deverão incluir:

- Lógica.
- Arquitetura.
- Interface.
- Instalação.
- Atualização.
- Desempenho.
- Segurança.
- Compatibilidade.
- Salvamento.
- Recuperação.
- Dependências.
- Usabilidade.
- Documentação.
- Tutoriais.
- Traduções.
- Regressões.

O processo deverá seguir o seguinte ciclo:

1. Executar os testes.
2. Identificar falhas e vulnerabilidades.
3. Investigar a causa.
4. Implementar a correção.
5. Revisar os componentes afetados.
6. Executar novamente os testes.
7. Verificar possíveis regressões.
8. Registrar as evidências.
9. Repetir o processo conforme necessário.

Não invente números de testes, agentes, ciclos ou resultados.

Diferencie claramente testes automatizados, testes sintéticos, simulações, avaliações por inteligência artificial e testes realizados em ambientes reais.

A quantidade de ciclos não substitui a qualidade e a cobertura dos testes.

## 20. Automação de compilação e publicação

Sempre que possível, implemente um sistema de integração e entrega contínua utilizando GitHub Actions ou ferramentas equivalentes.

O sistema deverá ser capaz de:

- Validar o código.
- Executar testes.
- Compilar os programas.
- Gerar executáveis.
- Gerar instaladores.
- Testar os pacotes gerados.
- Verificar a integridade dos arquivos.
- Gerar registros de compilação.
- Produzir relatórios.
- Organizar os arquivos para distribuição.
- Publicar versões aprovadas.
- Atualizar os links de download.

Utilize ambientes específicos para cada sistema operacional.

Uma compilação bem-sucedida em Linux não comprova que o instalador funciona no Windows ou no macOS.

Quando aplicável, utilize assinaturas digitais, mecanismos de verificação de integridade e procedimentos adequados de distribuição para cada plataforma.

## 21. Relatório obrigatório de homologação

Cada entrega deverá possuir um relatório consolidado contendo:

- Nome do projeto.
- Versão entregue.
- Data da homologação.
- Alterações realizadas.
- Funcionalidades verificadas.
- Sistemas operacionais testados.
- Arquiteturas testadas.
- Ambientes utilizados.
- Quantidade real de testes executados.
- Testes aprovados.
- Testes reprovados.
- Correções realizadas.
- Evidências disponíveis.
- Logs relevantes.
- Resultado final.

Classifique cada requisito utilizando um dos seguintes estados:

- APROVADO.
- REPROVADO.
- NÃO TESTADO.
- NÃO APLICÁVEL — com justificativa.

Não classifique como aprovado aquilo que não foi efetivamente testado.

## 22. Critérios obrigatórios para aprovação final

O programa somente poderá ser considerado finalizado e homologado quando todos os requisitos obrigatórios aplicáveis estiverem aprovados.

Antes da entrega, confirme:

- [ ] Código-fonte completo e organizado.
- [ ] Funcionalidades implementadas.
- [ ] Funcionalidades anteriores preservadas.
- [ ] Interface revisada.
- [ ] Identidade visual completa.
- [ ] Ícones funcionando.
- [ ] Página INDEX funcionando.
- [ ] Links de download válidos.
- [ ] Instalador Windows compilado e testado.
- [ ] Instalador Linux compilado e testado.
- [ ] Instalador macOS compilado e testado.
- [ ] Execução direta funcionando, quando aplicável.
- [ ] Dependências corretamente distribuídas.
- [ ] Instalação limpa testada.
- [ ] Atualização testada.
- [ ] Preservação de dados testada.
- [ ] Recuperação de falhas testada.
- [ ] Desinstalação testada.
- [ ] Suporte ao português.
- [ ] Suporte ao inglês.
- [ ] Tutoriais internos funcionando.
- [ ] Sistema de ajuda funcionando.
- [ ] Tooltips disponíveis.
- [ ] Responsividade validada, quando aplicável.
- [ ] Documentação consolidada.
- [ ] Capturas reais das telas.
- [ ] README atualizado.
- [ ] Créditos de autoria.
- [ ] Testes funcionais concluídos.
- [ ] Testes de regressão concluídos.
- [ ] Testes de segurança concluídos.
- [ ] Testes de desempenho concluídos.
- [ ] Relatório de homologação disponível.
- [ ] GitHub atualizado.
- [ ] Arquivos de distribuição disponíveis.
- [ ] Ausência de falhas conhecidas impeditivas.

Caso exista uma reprovação ou algum requisito obrigatório ainda não testado, a versão não deverá ser apresentada como entrega final homologada.

## 23. Proibições expressas

Não será aceito:

- Entregar instaladores que não funcionam.
- Entregar scripts de compilação no lugar de instaladores.
- Exigir ferramentas de desenvolvimento do usuário final.
- Disponibilizar links inexistentes.
- Entregar páginas de download sem arquivos.
- Apresentar funcionalidades fictícias.
- Criar botões sem funcionamento.
- Remover funcionalidades anteriormente aprovadas.
- Simplificar mecanismos já desenvolvidos sem justificativa.
- Entregar interfaces desconfiguradas.
- Entregar documentação desatualizada.
- Inventar resultados de testes.
- Informar que um sistema foi testado sem evidências.
- Informar que um arquivo foi publicado sem verificar sua disponibilidade.
- Considerar uma compilação bem-sucedida como homologação completa.
- Considerar testes sintéticos como comprovação de funcionamento em sistemas operacionais reais.
- Transferir ao usuário a responsabilidade por resolver erros básicos de empacotamento.
- Entregar uma versão incompleta como se fosse definitiva.

## 24. Tratamento de erros apresentados pelo usuário

Sempre que eu apresentar uma mensagem de erro, log, imagem ou falha de funcionamento:

1. Analise integralmente as informações apresentadas.
2. Identifique a causa real do problema.
3. Investigue os componentes relacionados.
4. Corrija a origem do erro, e não apenas sua consequência.
5. Verifique se o mesmo problema pode ocorrer em outras partes do programa.
6. Aplique correções preventivas quando necessário.
7. Execute novamente os testes.
8. Verifique se a correção provocou regressões.
9. Atualize a documentação.
10. Gere novamente os arquivos de distribuição necessários.
11. Atualize o GitHub, quando autorizado e tecnicamente disponível.
12. Apresente evidências da correção.

Não apresente soluções superficiais que apenas transfiram o problema para o usuário.

## 25. Regra final de entrega

O objetivo não é simplesmente desenvolver um código que teoricamente funcione.

O objetivo é entregar um produto completo, profissional, acessível, didático, organizado, distribuível e efetivamente utilizável.

Qualquer pessoa deverá conseguir acessar a página do projeto, identificar sua finalidade, baixar o programa, instalar, executar e aprender a utilizá-lo sem precisar possuir conhecimentos de programação.

Não quero entregas prematuras acompanhadas de uma lista de requisitos obrigatórios pendentes.

Continue o desenvolvimento, as correções e a homologação até resolver todos os problemas que estiverem ao alcance dos ambientes disponíveis.

Caso exista uma limitação técnica que impeça uma validação real, informe exatamente qual é a limitação, quais verificações foram realizadas e quais ainda são necessárias. Não declare aprovação sem evidências.

O padrão de qualidade deverá ser mantido em todos os meus projetos, independentemente de seu tamanho, tecnologia ou finalidade.

**Este protocolo é obrigatório e deverá orientar todas as etapas de desenvolvimento, atualização, revisão, homologação, documentação, distribuição e publicação dos meus programas.**
