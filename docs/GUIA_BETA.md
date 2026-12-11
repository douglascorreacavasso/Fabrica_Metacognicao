# Guia de primeiros passos — MMC 31.2.0

Autor: Douglas Corrêa Cavasso. Contato: consulte AUTHORS.md na raiz.

## O que é a fábrica?

Imagine uma IA que recebe arquivos e precisa aprender como organizar sua memória. A fábrica identifica tipos de dados, registra observações, sinaliza problemas, guarda evidências e sugere procedimentos de análise. Ela é independente do Nerael e não altera diretamente sua memória. Ainda não interpreta completamente imagens, áudios e vídeos nem executa autonomamente todos os planos propostos.

## Instalar

Quando a release Windows estiver publicada, baixe `MMC-Setup-x64.exe`, confira o SHA-256 e instale. Abra **Fábrica de Metacognição** pelo menu Iniciar. O pacote-fonte não contém o instalador compilado. O arquivo `GERAR_INSTALADOR_WINDOWS.bat` prepara o instalador em um PC Windows com os pré-requisitos descritos em INSTALACAO.md. Para teste do código-fonte, use `app/iniciar_windows.bat`.

## Aula prática (não é simulação de resultados)

1. O programa abre diretamente na área de trabalho. Se desejar aprender, clique em **Como funciona** no topo e leia a explicação.
2. Clique em **Modo aula** no topo (opcional). Use **Voltar ao programa** para retornar sem perder a seleção ou resultados. Selecione um cenário. Leia o exemplo e a saída esperada.
3. Clique em **1. Gerar arquivos**. O aplicativo cria arquivos fictícios em uma pasta temporária.
4. Clique em **2. Executar teste**. O motor real analisa os arquivos em uma base isolada.
5. Clique em **3. Validar resultado**. Confira os critérios individuais e o valor observado. Aprovação significa somente que os critérios daquele cenário foram satisfeitos.
6. Digite uma observação (inclusive sobre interface e facilidade) e clique em **Exportar**. O JSON contém os resultados, verificações, relatório do motor e sua anotação. Envie ao desenvolvedor.
7. Selecione outro cenário para recomeçar. A aula é descartada quando você muda de cenário ou fecha o programa. Exporte antes disso se quiser preservar o resultado.

## Cenários e o que conferir

| Cenário | Resultado esperado |
|---|---|
| Texto e memória | Texto identificado e termo energia recuperado |
| Duplicatas | Duas fontes, um conteúdo único e alerta |
| Imagem | 80 × 60 pixels, extração observada |
| Áudio | Um segundo, mono, 8 kHz |
| Vídeo | Dez quadros, amostragem disponível; codec MJPG necessário |
| Grafo | Dois nós, uma relação órfã, alerta |
| SQLite | Dois nós, duas arestas, uma órfã, fonte intacta |
| Fonte danificada | Falha de extração, diagnóstico, nenhuma evidência criada |
| Lote misto | Cinco modalidades, alerta de grafo, planos por modalidade |

Em todos os cenários também se verifica se os arquivos gerados permaneceram intactos. A ausência de um codec é uma falha de ambiente a registrar, não um teste aprovado.

## Agora use seus próprios arquivos

Na área principal, adicione arquivos ou uma pasta e clique em **Analisar**. Consulte Diagnóstico, Evidências, Receitas e Memória. A aba Memória aceita termos para recuperação lexical. Exporte um relatório ou a memória em JSON. Esta área usa a memória local persistente `~/.mmc29/memoria.sqlite`; não misture dados pessoais ou confidenciais com relatórios públicos. Os exercícios não usam essa base.

## Checklist de homologação Windows

- Instalar em Windows 10/11 x64 sem Python pré-instalado.
- Confirmar ícone no arquivo EXE, menu Iniciar, atalho, janela e barra de tarefas enquanto executa; fixar o aplicativo e reabrir.
- Conferir os três ambientes, maximizar/restaurar e usar em 900 × 650 ou resolução maior.
- Executar os nove cenários, conferir critérios, testar exportação e registrar falhas, inclusive de codec.
- Reiniciar, testar busca com dados próprios e verificar preservação da base após atualização/desinstalação.
- Informar sistema, versão, resolução, cenário, passos, resultado esperado/real e anexar JSON sem dados privados.

O autoteste automatizado cobre os cenários, mas a aparência da barra de tarefas e a instalação precisam ser confirmadas em Windows real.
