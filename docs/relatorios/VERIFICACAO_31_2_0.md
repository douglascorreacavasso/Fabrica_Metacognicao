# Verificação MMC 31.2.0

- A abertura foi verificada na área real de trabalho, sem navegação obrigatória por aulas.
- Autoteste Linux/Xvfb: executou análise de arquivo real de teste, acionou os dois botões superiores, completou uma aula isolada, retornou e verificou preservação da seleção, resultado, aba e contadores. Também verificou preservação do progresso da aula ao retornar.
- 46 testes unitários e de integração aprovados; 9 cenários didáticos com 47 critérios aprovados.
- 1.000 ciclos de regressão, 21 perfis determinísticos, 21.000 verificações aprovadas; zero falhas. Não são agentes de IA independentes.
- Inspeção visual a 900 × 650 e 1190 × 780 no Linux. Capturas da área de trabalho, guia e aula incluídas.
- Motores e tutorial preservados; alterações concentradas na interface, autoteste e documentação/versão de empacotamento.
- Ícone e AppUserModelID da versão anterior preservados. Windows ainda não compilado nem homologado neste ambiente; a configuração de compilação e instalação permanece incluída.
- Nenhuma alteração no GitHub ou no Nerael.
