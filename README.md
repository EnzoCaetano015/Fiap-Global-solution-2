# Perto de Você — Global Solution 2026.2

Catálogo de CRAS, CREAS e Centro POP de São Paulo com busca, indicadores e orientação explicável por tipo de serviço. Trabalho acadêmico CitizenTech, fundamentado em fontes públicas oficiais. Orientação informativa: não define elegibilidade, vagas ou garantia de atendimento.

## Identificação

- Integrante único: **Enzo Caetano Peracio Rodrigues** ([GitHub](https://github.com/EnzoCaetano015)).
- Turma: pendente de informação.
- Participação no pódio: pendente de decisão.
- Vídeo e PDF: etapas posteriores; links ainda não disponíveis.
- Repositório: [EnzoCaetano015/Global-solution-2](https://github.com/EnzoCaetano015/Global-solution-2) — privado. Convite enviado somente a `fiap-tutoria`; aceite ainda pendente. O GitHub exige permissão de escrita para colaboradores neste repositório pessoal privado. [Estado do acesso](docs/github.md).

O enunciado menciona 3–5 integrantes e a plataforma informa mínimo 1. Este projeto registra o trabalho individual informado pelo aluno, sem inventar integrantes ou colaboração.

## Executar localmente

Pré-requisitos: Python 3.12+ e Node.js 22.12+ com npm. Validado em Windows com os locks versionados. Dois terminais; comandos PowerShell a partir da raiz:

```powershell
cd src/backend
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.lock.txt
Copy-Item .env.example .env
.venv/Scripts/python.exe -m app.cli import-catalog --dry-run
.venv/Scripts/python.exe -m app.cli import-catalog
.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

```powershell
cd src/frontend
npm ci
Copy-Item .env.example .env
npm run dev -- --port 5173 --strictPort
```

Abrir http://localhost:5173; API http://localhost:8000/api/v1/health e OpenAPI http://localhost:8000/docs. Sem necessidade de acessar a Prefeitura em tempo real: snapshots e catálogo revisado estão versionados. Importação transacional e idempotente. SQLite e ambientes locais não entram no Git.

## Arquitetura e dados

React/TypeScript/Vite/Tailwind → controllers TanStack Query → FastAPI Router → Service → Repository → SQLAlchemy/SQLite. Padrões ArchBase instalados em raízes próprias de frontend e backend. Navegador não acessa o banco.

92 unidades oficiais (54 CRAS, 32 CREAS, 6 Centro POP), coletadas em 11/11/2026. Distrito e coordenadas permanecem desconhecidos; bairro não foi convertido em distrito. Conferência documental não significa contato com a unidade. TF-IDF/cosseno e regras de evidência sugerem tipos, sem classificar a adequação de unidades individuais. Necessidades não são persistidas.

- [Arquitetura](docs/arquitetura.md), [ArchBase](docs/archbase.md) e [API](docs/api.md).
- [Dados e fontes](data/README.md), [dicionário](docs/dicionario.md) e [orientação](docs/recomendacao.md).
- [Avaliação reproduzível](docs/evaluation/recommendation.md), [testes](docs/validacao.md) e [matriz GS/ODS](docs/requisitos.md).

## Verificações

```powershell
# src/backend
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -m app.modules.recommendations.evaluate
# src/frontend
npm run build
npm run check:architecture
npx playwright install chromium
npm run test:e2e
# raiz: informe o caminho do CLI quando não estiver no PATH
./docs/verify-archbase.ps1 -ArcPath 'C:/Users/enzo_/AppData/Local/Programs/Archbase/arc.exe'
```

Playwright inicia servidores próprios; as portas 8000 e 5173 devem estar livres. Alternativamente defina E2E_API_PORT e E2E_WEB_PORT. Dados sintéticos existem apenas nos testes/avaliação; o catálogo funcional usa os dados oficiais salvos.

## Limites e próximos passos

Pesquisa externa não integra esta entrega acadêmica; não foi demonstrado impacto social. ODS 1, 10 e 11 são vínculos propostos. PDF e vídeo obrigatórios serão preparados depois; AWS e Docker permanecem adiados. Sem autenticação, mapa ou infraestrutura cloud nesta etapa.

Estrutura: `src/` código, `data/` snapshots/catálogo/perfis, `docs/` documentação, `notebooks/` exploração, `assets/` recursos visuais.

Template baseado no [FIAP-PORTFOLIO-AI](https://github.com/fiap-tutoria/FIAP-PORTFOLIO-AI), da FIAP, licenciado em [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
