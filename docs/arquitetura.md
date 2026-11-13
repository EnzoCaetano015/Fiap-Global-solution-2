# Arquitetura — padrão ArchBase

```mermaid
flowchart LR
  A[Página Tailwind] --> B[Hook da página]
  B --> C[Controller TanStack Query]
  C --> D[Axios + catálogo de endpoints]
  D -->|HTTP JSON| E[Router FastAPI]
  E --> F[Service: aplicação e DTOs]
  F --> G[Repository: SQL parametrizado]
  G --> H[(SQLite: catálogo e proveniência)]
```

## Frontend
Páginas em `src/pages` cuidam de renderização; hooks colocados ao lado delas controlam formulários e estado remoto. Páginas estáticas não têm hooks artificiais. Controllers em `src/api/controllers` combinam cliente HTTP configurado, catálogo `src/api/routes.ts`, modelos e chaves estáveis TanStack Query. Requisições aceitam cancelamento e timeout. Estado remoto distingue carregamento, falha, ausência de catálogo e sucesso; botão de busca sinaliza operação pendente.

`src/components/ui` contém primitivas sem regras do domínio; componentes de unidade e catálogo ficam em diretórios próprios. Button encaminha ref e suporta variante/estado pendente. `src/lib/hooks` concentra comportamento compartilhado, e `src/lib/utils.ts` contém composição pura de classes. `src/routes/pages.ts` é o registro de páginas, separado de `src/routes/index.tsx`, que define a árvore e o layout. `main.tsx` instala RouterProvider e QueryClientProvider.

## Backend
`app/modules/catalog` contém router, schemas, service, repository e models. Dependência em um sentido: Router → Service → Repository. Router cuida do contrato HTTP e converte ausência em 404; service decide estados do catálogo e converte entidades em DTOs; repository concentra consultas e agregações SQL. Schemas não importam ORM ou serviços.

`recommendations` tem router, schemas e service; seu repository consulta somente disponibilidade/contagens do catálogo, sem armazenar consultas. `system` tem apenas router e schemas, pois health não possui orquestração de aplicação. Configuração, provider de sessões e contratos transversais ficam em `app/core`.

Dois processos locais: Vite na 5173 e Uvicorn na 8000. O navegador não acessa o banco. SQLite permanece no escopo aprovado, sem migração para PostgreSQL. Sem autenticação, mapa, telemetria ou nuvem.

## Dados e estados
`sources` registra origem, `units` referencia fonte e `dataset_state` distingue base não importada de catálogo revisado vazio. Futura importação deve gravar marcador id=1 na mesma transação dos dados após revisão. Criar tabelas não carrega dados. `total_units=null` significa desconhecido; zero só é total válido em catálogo carregado vazio. Campos ausentes aparecem como “Não informado”. Distrito ou proximidade não comprovam responsabilidade territorial.

## Segurança e acessibilidade
Sem endpoints públicos de escrita; SQL parametrizado; CORS com origem configurada. Validação omite valores de entrada nas respostas e o serviço não registra consultas. Usar Uvicorn com `--no-access-log`; não habilitar registro de corpos em proxies futuros. Não coletar CPF, renda, posição pessoal ou relatos sensíveis. Testes com registros sintéticos ficam apenas no banco isolado da suíte.

Formulários rotulados, HTML semântico, foco visível, link para conteúdo, foco no título após navegação e estados de carregamento/erro. Emulação móvel não substitui avaliação com pessoas com deficiência ou aparelho físico.

## Evolução e proteção
Fundamentação documental → importação revisada → recomendação avaliada → PDF/vídeo. Pesquisa externa não integra esta entrega acadêmica. `create_all` não migra tabelas existentes; futuras mudanças persistidas precisam de migrações versionadas. Testes de arquitetura protegem parte das fronteiras; instruções e diagnóstico do CLI estão em [ArchBase](archbase.md).

## Catálogo funcional
Coleta opcional em `data/collect.py` → snapshots institucionais → JSON processado + manifestos → CLI local `app.cli import-catalog` → validação estrutural/checksum → service → repository → transação SQLite. Não há endpoint público de escrita nem consulta externa durante a navegação.

A CLI valida antes de criar tabelas e suporta dry-run sem acesso ao banco. Na importação efetiva, unidades, fontes e marcador são substituídos atomicamente com IDs explícitos. Um erro após exclusão reverte toda a transação. SQLite recebe uma função determinística de normalização Unicode para busca parametrizada sem acentos/maiúsculas; metacaracteres LIKE são escapados. Schema SQL não mudou.

Listagem faz paginação no banco; metadados fornecem filtros e fontes; indicadores distinguem distrito desconhecido de distrito real. Requests de dados e metadados são independentes no TanStack Query, evitando uma sequência desnecessária. Controllers e endpoints seguem o catálogo central. As referências ArchBase são exemplos de arquitetura, não snapshots que precisem mudar a cada feature; seus arquivos e hashes não foram alterados.

## Orientação por conteúdo
Página Orientation → hook (estado transitório e cancelamento) → mutation controller → POST /recommendations → router/service → engine híbrido TF-IDF/cosseno e evidência positiva por trecho (somente perfis públicos) + repository (contagens por tipo/distrito) → explicações e link ao catálogo. A API distingue ausência de correspondência, múltiplas possibilidades, ausência de unidades e indisponibilidade 503. Need obrigatório de 1–500 caracteres.

O índice público é carregado uma vez por processo; consultas não mudam a matriz/vocabulário e não são armazenadas. Não há integração com LLM, rotas de encaminhamento automático ou migrações SQL. Arquivos de avaliação são cenários sintéticos offline, não requisições de usuários. A navegação para o catálogo transporta apenas filtros validados de tipo/distrito.

## Hospedagem AWS Academy publicada

Uma EC2 Amazon Linux 2023 com o instance profile existente LabInstanceProfile, Docker Compose, Caddy e API em rede interna. Frontend compilado com `/api/v1` na mesma origem; não usa localhost do visitante. SQLite e certificados ficam em EBS criptografado separado. API com um worker e usuário sem privilégios; administração por SSM sem SSH. O security group começa fechado para visitantes.

Template e scripts em [infra](../infra/README.md), sem alteração nos contratos/camadas ou nos patterns gerenciados. Aplicação publicada em HTTPS público com certificado IPv4, somente portas 80/443 abertas. CloudWatch monitora EC2 e sonda da aplicação; SNS aguarda confirmação da assinatura de e-mail. [Operação](aws-operacao.md).

## Qualidade documental e voz local

GET catalog/quality segue o módulo catalog existente. Repository agrega global/tipo/fonte em SQL com LEFT JOIN e CASE; service converte as contagens em DTOs e proporções sem SQL; router mantém o transporte. Não há migração, escrita pública ou alteração de dados. O dashboard consulta indicadores/metadados/qualidade independentemente para que uma falha não esconda os demais resultados.

SpeechControls usa useSpeech compartilhado para ciclo de vida de vozes e reprodução. Funções puras constroem texto apenas de campos públicos; a necessidade não é parâmetro dessas funções. Há uma única reprodução ativa no documento, com cancelamento ao sair ou invalidar conteúdo. Nenhum transporte/API adicional é necessário para TTS.
