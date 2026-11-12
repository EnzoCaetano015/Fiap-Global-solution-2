# Instruções do projeto — Perto de Você

- A raiz contém apenas esta atividade: `src/`, `data/`, `docs/`, `notebooks/`, `assets/` e arquivos de configuração/documentação.
- Antes de editar backend, leia `src/backend/AGENTS.md` e a rule ArchBase vinculada.
- Antes de editar frontend, leia `src/frontend/AGENTS.md` e a rule ArchBase vinculada.
- As rules oficiais estão instaladas em raízes separadas. Seus escopos são relativos ao respectivo backend/frontend. Não modificar os blocos gerenciados nem as rules exportadas manualmente.
- Backend: Router → Service → Repository; schemas sem dependência de persistência. Configuração e provider de banco em `app/core`.
- Frontend: Tailwind, páginas de renderização, hooks locais para comportamento, controllers TanStack Query, modelos de transporte e catálogo único de endpoints. Registro de páginas separado da árvore de rotas.
- Preservar SQLite nesta POC, conforme escopo aprovado. Não migrar para PostgreSQL apenas por causa da descrição do padrão de persistência; preservar suas responsabilidades e consultas parametrizadas.
- Não importar bases, ativar recomendações, publicar serviços ou inventar evidências fora de uma tarefa que peça essas mudanças. Base não carregada não é zero de impacto.
- Validar alterações de contrato com pytest; frontend com build, `npm run check:architecture` e testes de navegador quando afetar fluxos.
- Ao final de cada tarefa, sugerir commit semântico. Se houver processo de releases GitHub para este projeto, também sugerir tag e mensagem de release. Não criar commits, tags ou releases sem solicitação.
- Respeitar `C:\Users\enzo_\.codex\RTK.md` quando disponível no ambiente.


## Resolução de patterns ArchBase

- Patterns e rules ficam versionados em `src/backend/.archbase` e `src/frontend/.archbase`; cada aplicação é uma raiz ArchBase independente.
- Antes de alterar código, resolva o arquivo com `arc resolve <caminho-absoluto> --project-root <raiz-backend-ou-frontend> --plain` e leia o manifest e os exemplos tipados retornados. O executável deste PC fica em `C:\Users\enzo_\AppData\Local\Programs\Archbase\arc.exe` quando não está no PATH.
- Aplique a rule e o pattern em conjunto. Não copie exemplos oficiais literalmente sem adaptar imports e dependências; não instale bibliotecas apenas porque aparecem em um exemplo.
- O bundle Python local combina as quatro camadas e preserva SQLAlchemy/SQLite; o bundle de infraestrutura da API combina catálogo, transporte e cliente de queries. Referências oficiais originais estão preservadas para consulta.
- Valide mudanças na configuração com `./docs/verify-archbase.ps1`. Mudanças intencionais nos bundles exigem revisão dos exemplos e atualização dos hashes em `docs/archbase-patterns.json`.
