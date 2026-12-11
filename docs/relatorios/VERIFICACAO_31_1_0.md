# Verificação MMC 31.1.0

- 46 testes unitários/integração aprovados (43 anteriores + 3 novos; os novos incluem 9 cenários reais, detecção de resultado negativo e cenário desconhecido).
- 9 cenários aprovados, 47 verificações explícitas, inclusive integridade dos arquivos e recuperação lexical. Dados temporários, sem escrita na memória pessoal.
- 1.000 ciclos de regressão × 21 perfis determinísticos = 21.000 execuções aprovadas, zero falhas. Não são agentes de IA independentes.
- Autoteste do launcher em Linux/Xvfb: abriu a interface, executou o cenário texto via fluxo guiado e validou a saída; todos os cenários também executados pelo autoteste.
- Capturas reais em Linux da interface (início, explicação e beta); inspeção em resolução normal e 900 × 650.
- Código dos motores e histórico preservados. Novidades em interface, tutorial, empacotamento, identidade visual e documentação.
- Windows: identidade do processo definida antes da criação de janelas; atalhos Inno Setup com mesma AppUserModelID e ícone do EXE. ICO em sete resoluções. Compilação PyInstaller/Inno e homologação visual da barra de tarefas NÃO executadas aqui. Não há binário Windows nesta entrega. Workflow configurada para compilar, instalar, testar e publicar o binário; não foi disparada.
- Nenhuma publicação no GitHub e nenhuma alteração do Nerael.
