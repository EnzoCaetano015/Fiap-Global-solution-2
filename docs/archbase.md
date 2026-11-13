# ArchBase — rules e patterns configurados

CLI instalado: **0.10.0**, em `C:\Users\enzo_\AppData\Local\Programs\Archbase\arc.exe` neste PC. Nada foi instalado globalmente nem a configuração global do Codex foi alterada.

## Raízes e rules
Cada aplicação é uma raiz independente, com `AGENTS.md`, `.archbase/scopes.yaml`, `.archbase/rules/` e `.archbase/patterns/` versionados. O AGENTS da raiz do repositório direciona ao índice da aplicação.

| Raiz | Rule oficial | Versão |
| --- | --- | --- |
| src/backend | architecture/python-fastapi-modular@1 | 1.0.0 |
| src/frontend | architecture/react-tailwind-modular@1 | 1.0.0 |

## Patterns oficiais instalados
Todos os 13 patterns abaixo estão preservados localmente, com manifest e exemplos Markdown tipados, na versão **1.0.1**. O inventário [archbase-patterns.json](archbase-patterns.json) registra caminhos e hashes SHA-256, distinguindo referências oficiais de adaptações locais.

| Pattern | Aplicação |
| --- | --- |
| python/router@2784 | Transporte HTTP |
| python/service@7315 | Orquestração e transformação |
| python/repository@8462 | Persistência parametrizada |
| python/schemas@3950 | Contratos Pydantic |
| react-tailwind/api-controller@7251 | Controllers de queries |
| react-tailwind/api-model@4380 | Contratos de transporte |
| react-tailwind/api-routes@2648 | Catálogo central de endpoints |
| react-tailwind/component@5463 | Componentes de domínio |
| react-tailwind/ui-primitive@7924 | Primitivas acessíveis |
| react-tailwind/page@6592 | Páginas e hooks colocados ao lado delas |
| react-tailwind/routes@2159 | Registro de páginas e árvore de rotas |
| react/hook@8534 | Comportamento compartilhado |
| react/util@3469 | Funções puras |

## Escopos ativos
O CLI 0.10.0 aceita **diretórios**, com um pattern ativo por escopo; caminhos de arquivo e globs não são escopos válidos para `arc add`. O diretório mais específico prevalece. Para conservar a arquitetura sem criar pastas artificiais para cada arquivo, dois bundles locais foram derivados com `arc create --from` e adaptados:

| Raiz | Diretório | Pattern resolvido |
| --- | --- | --- |
| backend | app/modules | local/backend-module@1 |
| frontend | src/api | local/api-infrastructure@1 |
| frontend | src/api/controllers | react-tailwind/api-controller@7251 |
| frontend | src/api/models | react-tailwind/api-model@4380 |
| frontend | src/components | react-tailwind/component@5463 |
| frontend | src/components/ui | react-tailwind/ui-primitive@7924 |
| frontend | src/lib | react/util@3469 |
| frontend | src/lib/hooks | react/hook@8534 |
| frontend | src/pages | react-tailwind/page@6592 |
| frontend | src/routes | react-tailwind/routes@2159 |

`local/backend-module@1` combina os quatro patterns Python e contém exemplos do catálogo atual com SQLAlchemy/SQLite, além de modelo de persistência opcional. Router e schemas são referências principais; service e repository só são necessários quando têm responsabilidade. O health não precisa ganhar service ou repository artificialmente. A descrição PostgreSQL do exemplo oficial de repository não autoriza uma migração desta POC.

`local/api-infrastructure@1` deriva do catálogo oficial e inclui exemplos do cliente Axios e do QueryClient existentes. Controllers e models têm escopos mais específicos, por isso não herdam esse bundle. Os dois bundles locais têm versão 1.0.0; sua origem é explicitamente local, não são apresentados como padrões oficiais novos.

As cópias oficiais Python e api-routes ficam em `.archbase/patterns/reference--*`, sem escopos ativos próprios. Elas são referências de origem dos bundles compostos. Não há diretórios de exemplo ou referência adicionados ao código executável. Os demais patterns oficiais estão vinculados diretamente aos diretórios reais do frontend.

## Uso cotidiano
Execute no PowerShell a partir da raiz do projeto:
```powershell
$arcPath = 'C:\Users\enzo_\AppData\Local\Programs\Archbase\arc.exe'
$backendRoot = (Resolve-Path src/backend).Path
$routerFile = (Resolve-Path src/backend/app/modules/catalog/router.py).Path
& $arcPath resolve $routerFile --project-root $backendRoot --plain

$frontendRoot = (Resolve-Path src/frontend).Path
$pageFile = (Resolve-Path src/frontend/src/pages/Search/Search.tsx).Path
& $arcPath resolve $pageFile --project-root $frontendRoot --plain

.\docs\verify-archbase.ps1 -ArcPath $arcPath
```

O comando `resolve` informa a raiz do bundle, seus exemplos e a origem. Leia `manifest.yaml` e os arquivos `.py.md`, `.ts.md` ou `.tsx.md` antes da alteração. Se preferir caminhos relativos, primeiro entre na raiz da aplicação; o CLI interpreta caminhos do argumento a partir do diretório atual.

Os exemplos são orientação, não geração automática. Os oficiais podem usar aliases, bibliotecas, formulários ou cores que não existem nesta aplicação: adapte-os sem introduzir dependências desnecessárias. Páginas estáticas continuam sem hooks artificiais. Nenhum catálogo, recomendação, endpoint de escrita ou dado simulado foi ativado por esta instalação.

## Manutenção e verificação
- `docs/verify-archbase.ps1` executa os dois doctors, valida resolução em 30 arquivos reais e verifica os hashes dos 41 arquivos dos patterns. A precedência de escopos é testada explicitamente.
- Rules oficiais e seus blocos gerenciados devem ser atualizados pelo CLI, não editados manualmente.
- Para adicionar um pattern novo a um diretório sem vínculo: na raiz da aplicação, use `arc add <id> <diretorio> --project-root . --plain`. Não substitua um bundle composto por uma camada isolada.
- Customização intencional deve ocorrer nos bundles locais, mantendo as referências oficiais. Revise o diff, atualize os hashes do inventário e execute novamente a verificação.
- `arc doctor` verifica configuração e integridade estrutural, não a correção semântica da aplicação. Build, testes e as verificações de arquitetura continuam com os comandos do README.

Validação da instalação em 11/11/2026: dois diagnósticos, 30 resoluções e inventário passaram. Código executável e dependências não foram alterados nesta etapa.
