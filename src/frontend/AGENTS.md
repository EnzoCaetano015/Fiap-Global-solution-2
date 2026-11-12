<!-- archbase:rules start -->

## Archbase architecture rules

Before changing files, open and follow every linked rule whose scopes match the target paths. Scope paths are relative to the project root. These links are instructions to read the documents, not automatic imports.

- architecture/react-tailwind-modular@1 — Separates Tailwind pages, domain components, UI primitives, endpoint paths, transport contracts, query controllers, shared behavior, and routing. — scopes: src/api/controllers/\*\*, src/api/models/\*\*, src/api/routes.ts, src/components/\[A-Z\]\*/\*\*, src/components/ui/\*\*, src/lib/hooks/\*\*, src/lib/utils.ts, src/lib/utils/\*\*, src/pages/\*\*, src/routes/\*\* — [rule](.archbase/rules/architecture-react-tailwind-modular-1.md)

<!-- archbase:rules end -->


## Patterns locais

Antes de editar código, execute `arc resolve <caminho-absoluto-do-arquivo> --project-root <raiz-desta-aplicacao> --plain` usando o CLI instalado. Leia o manifest e os exemplos Markdown tipados do bundle retornado, além da rule acima. Caminhos relativos do argumento de resolve são interpretados a partir do diretório atual; prefira caminhos absolutos ou execute na raiz desta aplicação.

Os exemplos são referências arquiteturais, não comandos de geração nem autorização para criar funcionalidades. Preserve os contratos existentes, as dependências instaladas e o escopo da tarefa. Não copie aliases, bibliotecas ou recursos de demonstração sem adaptar ao projeto. Camadas sem responsabilidade e hooks em páginas estáticas podem ser omitidos conforme a rule. SQLite continua sendo a persistência aprovada.

Em escopos sobrepostos, o diretório mais específico prevalece. No backend, o bundle local combina as quatro camadas por módulo; no frontend, componentes/ui, lib/hooks e api/controllers/models prevalecem sobre seus diretórios pais. Consulte `../../docs/archbase.md` e execute `../../docs/verify-archbase.ps1` para verificar instalação e resolução.
