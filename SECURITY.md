# Segurança e privacidade

Relate vulnerabilidades ao responsável: douglas.cavasso@gmail.com. Não inclua bases de memória, segredos, informações de terceiros nem amostras sensíveis em issues públicas.

- Processamento local; não há API remota de upload no programa.
- Arquivos analisados são dados, não comandos. A aplicação não constitui sandbox de segurança para codecs ou parsers; mantenha dependências atualizadas e analise fontes confiáveis.
- A memória local pode conter trechos de texto e nomes de arquivos. Faça backups privados, não sincronize sem autorização e não publique a base no GitHub.
- SQLite de origem é aberto somente leitura; valide backups antes de migrar esquemas. Não importe exportações para a memória do Nerael sem conferir proveniência, tipos e conflitos.
- Instalação Windows prevista por usuário. Sem assinatura de código nesta entrega; verifique checksums e origem. O instalador não remove a base de memória do usuário.
- Sem auditoria de segurança independente, sem garantia de ausência de vulnerabilidades.
