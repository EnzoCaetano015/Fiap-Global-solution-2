# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href="https://www.fiap.com.br/">
  <img src="assets/logo-fiap.png"
       alt="FIAP - Faculdade de Informática e Administração Paulista"
       width="40%">
</a>
</p>

<br>

# Perto de Você — Global Solution 2026.2

## Nome do grupo

Perto de Você — trabalho individual.

## 👨‍🎓 Integrantes:

- <a href="https://github.com/EnzoCaetano015">Enzo Caetano Peracio Rodrigues</a> — único integrante.
- **Turma:** pendente de informação.

## 👩‍🏫 Professores:

### Coordenador(a)

- <a href="https://www.linkedin.com/in/andregodoichiovato/">André Godoi Chiovato</a>

## 📜 Descrição

O **Perto de Você** é uma POC CitizenTech para ajudar moradores de São Paulo a consultar unidades de assistência social: **CRAS, CREAS e Centro POP**. Disponibiliza busca por nome/endereço, filtros, paginação, detalhes com fontes oficiais, indicadores e orientação explicável por tipo de serviço a partir da necessidade informada.

O catálogo reúne **92 unidades oficiais**: 54 CRAS, 32 CREAS e 6 Centros POP, com coleta documental em 11/11/2026. Distrito e coordenadas permanecem desconhecidos quando não informados nas fontes. Conferência documental não equivale a confirmação por telefone ou visita.

A orientação é informativa: não determina elegibilidade, vagas, prioridade social ou garantia de atendimento. Os ODS **1, 10 e 11** são vínculos propostos; os indicadores técnicos não comprovam impacto social. Pesquisa externa não integra esta entrega acadêmica.

Na avaliação técnica, a versão 2 acertou 40/40 novos cenários sintéticos, contra 26/40 da baseline. Esse resultado é restrito ao conjunto artificial e não representa precisão geral com cidadãos. Evidências e limitações estão nos relatórios vinculados abaixo.

## 📁 Estrutura de pastas

Abaixo encontra-se a descrição da organização da raiz do projeto e a finalidade de cada diretório e arquivo:

* **`data/`** Armazena todas as bases de dados utilizadas no projeto, incluindo arquivos estruturados (como CSV, Excel, JSON), bases de dados sintéticas e outros formatos brutos ou processados.

* **`docs/`** Centraliza a documentação técnica e de negócio do projeto.

* **`notebooks/`** Destinado a cadernos interativos (como *Jupyter Notebooks* ou *Google Colab*) utilizados para análise exploratória de dados, experimentação de algoritmos, prototipagem de modelos, etc.

* **`src/`** Contém todo o código-fonte desenvolvido para o projeto. Dependendo do âmbito da atividade, pode incluir arquivos como: scripts (Python, R, JS), ficheiros web (HTML), firmware para hardware (ESP32/Arduino), além de APIs, microsserviços e ficheiros de modelos e inferências.

* **`assets/`** Contém os recursos visuais, incluindo o logo da FIAP.

* **`README.md`** Este ficheiro. Funciona como o guia principal de introdução, configuração e contextualização do projeto.

## 📎 Links e Observações

### 🔗 Links do Projeto

- **[Aplicação no AWS Academy](https://184.198.227.186)** — HTTPS público; depende do Learner Lab ativo.
- **[Operação AWS](docs/aws-operacao.md)** — acesso, monitoramento e recuperação.
- **[Interface e acessibilidade](docs/interface-e-acessibilidade.md)** — visual editorial e leitura por voz local.
- **[Conteúdos do semestre](docs/conteudos-semestre.md)** — disciplinas, evidências e limites.

- **[Infraestrutura AWS Academy / EC2](infra/README.md)** — Docker Compose, CloudFormation, publicação via SSM, backup e encerramento.

- **[Repositório GitHub privado](https://github.com/EnzoCaetano015/Global-solution-2)** — código, dados salvos e documentação.
- **[Arquitetura](docs/arquitetura.md)** e **[padrões ArchBase](docs/archbase.md)** — organização das aplicações.
- **[Contrato da API](docs/api.md)** e **[dicionário de dados](docs/dicionario.md)**.
- **[Dados e fontes](data/README.md)** — origem, tratamento, cobertura e limitações.
- **[Orientação explicável](docs/recomendacao.md)** e **[avaliação reproduzível](docs/evaluation/recommendation.md)**.
- **[Testes e evidências](docs/validacao.md)** e **[matriz da GS/ODS](docs/requisitos.md)**.
- **Vídeo demonstrativo:** pendente; será produzido em etapa posterior.
- **PDF único de entrega:** pendente; será produzido em etapa posterior.

### 🧠 Decisões Técnicas

Interface editorial com fontes locais Newsreader/Manrope e seus arquivos OFL. Leitura de conteúdo institucional por voz local em português, sem microfone ou envio da necessidade ao sintetizador. Indicadores de completude por fonte/tipo usam SQL sem alterar os dados originais.

React/TypeScript/Vite/Tailwind → controllers TanStack Query → FastAPI Router → Service → Repository → SQLAlchemy/SQLite. Padrões ArchBase instalados em raízes próprias de frontend e backend. Navegador não acessa o banco.

92 unidades oficiais (54 CRAS, 32 CREAS, 6 Centro POP), coletadas em 11/11/2026. Distrito e coordenadas permanecem desconhecidos; bairro não foi convertido em distrito. Conferência documental não significa contato com a unidade. TF-IDF/cosseno e regras de evidência sugerem tipos, sem classificar a adequação de unidades individuais. Necessidades não são persistidas.

- [Arquitetura](docs/arquitetura.md), [ArchBase](docs/archbase.md) e [API](docs/api.md).
- [Dados e fontes](data/README.md), [dicionário](docs/dicionario.md) e [orientação](docs/recomendacao.md).
- [Avaliação reproduzível](docs/evaluation/recommendation.md), [testes](docs/validacao.md) e [matriz GS/ODS](docs/requisitos.md).

### 📢 Observações Gerais

- **Participação na Competição:** [ ] Sim, aceitamos participar / [ ] Não vamos participar. **Decisão pendente do aluno.**
- Trabalho individual, conforme informado pelo aluno. O enunciado menciona 3–5 integrantes e a plataforma informa mínimo 1; nenhum integrante adicional foi inventado.
- Repositório privado com convite enviado somente a `fiap-tutoria`. Na última conferência, o aceite estava pendente. [Estado do acesso](docs/github.md).
- PDF e vídeo permanecem para etapas posteriores. Aplicação publicada em EC2 no AWS Academy com Docker Compose, HTTPS, CloudWatch e SNS. A assinatura de e-mail dos alertas aguarda confirmação do destinatário. Não há mapa funcional ou autenticação nesta versão.
- O modelo consulta somente perfis públicos versionados; necessidades são processadas em memória, sem armazenamento, analytics ou envio a provedores externos.

## 🔧 Como executar o código

### Obter o projeto

Com acesso autorizado ao repositório privado:

```powershell
git clone https://github.com/EnzoCaetano015/Global-solution-2.git
cd Global-solution-2
```

### Iniciar backend e frontend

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

### Executar verificações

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

---

## 📋 Licença

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/fiap-tutoria/FIAP-PORTFOLIO-AI">TEMPLATE - FIAP PORTFÓLIO AI</a> por <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">FIAP</a> está licenciado sobre <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>
