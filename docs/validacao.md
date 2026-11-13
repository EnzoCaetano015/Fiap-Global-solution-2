# Validação — catálogo funcional, 11/11/2026

Ambiente: Windows, Node.js 24.19.0, Python 3.14.7. Dependências fixadas nos locks. Execução automatizada pelo agente; a equipe ainda deve revisar e testar a entrega final.

| Verificação | Resultado |
| --- | --- |
| pytest | 81 testes passaram |
| TypeScript + Vite | Build concluído |
| Playwright/Chromium | 60 testes passaram, 30 cenários em desktop e Pixel 7 emulado |
| Arquitetura frontend | Verificação de endpoints, imports e fronteiras passou |
| ArchBase | Dois doctors, 30 resoluções e integridade dos patterns verificados |
| Reprodução offline | Catálogo reconstruído byte a byte a partir dos snapshots |

## Dados e importação
92 unidades, 14 fontes regionais, 54 CRAS/32 CREAS/6 Centros POP. Testes verificam validação de arquivo/checksum/contagem, duplicatas por nome e ID, campos inválidos, referências de origem, coordenadas, idempotência e rollback após falha durante inserção. Dry-run foi executado em subprocesso e não criou SQLite. Banco real da aplicação não usa fixtures sintéticas.

## Fluxo comprovado
Página de busca → controller TanStack Query → GET /units com q/tipo/paginação → router/service/repository → SQLite com catálogo real → resultados e detalhes com fonte/data → indicadores reais. Testes incluem busca sem acentos, filtros combinados, caracteres SQL literais, páginas sem registros, erro de conexão e nova tentativa, fontes temporariamente indisponíveis, carregamento, teclado e ausência de transbordamento no painel móvel.

Os fluxos principais de navegador usam o catálogo oficial importado em banco e2e separado. Somente testes de falha, atraso e catálogo não carregado interceptam respostas; esses estados não são apresentados como dados reais da aplicação. Backend usa dados sintéticos explicitamente identificados para exercitar distritos conhecidos, pois o catálogo oficial tem 92 distritos desconhecidos.

## Limitações
Celular emulado não é aparelho físico; não houve auditoria completa de acessibilidade ou teste com cidadãos. Nenhuma ligação/visita confirmou a atualidade dos contatos. Coordenadas e distritos não foram inferidos. A orientação foi testada tecnicamente com cenários sintéticos; não houve validação com cidadãos, vagas ou impacto social.

Starlette emitiu aviso de depreciação do TestClient com httpx; testes passaram. A migração do cliente de testes deve ser avaliada numa atualização própria. Avisos de cores do terminal não afetaram a execução. Nenhuma infraestrutura AWS, Docker ou autenticação foi criada.

## Orientação por tipo de serviço
Versão 2.0.0: evidência positiva por tipo, tratamento conservador de negação e TF-IDF/cosseno por trecho. Nos 40 novos cenários sintéticos: 40/40 correspondências exatas, contra 26/40 da baseline; 26/26 acertos top-1 em tipo único, 10/10 abstinências fora do escopo e 4/4 casos de múltiplos tipos. Nos 32 casos antigos, agora usados como regressão conhecida: 32/32, contra 23/32 na versão original. Resultados restritos a esses conjuntos artificiais; não demonstram desempenho com a população. [Relatório reproduzível](evaluation/recommendation.md).

Os testes verificam 200/422/503, limiares, empates, filtros sem unidades, não alteração do índice por consultas e ausência de escrita SQL. Navegador verifica orientação → catálogo filtrado → detalhes, edição/limpeza, repetição impedida enquanto pendente, retry, indisponibilidade, múltiplas possibilidades, ausência de correspondência e nenhum need em URLs/localStorage/sessionStorage. Consultas de teste são sintéticas. AWS/Docker/PDF/vídeo não foram criados.

## Interface editorial e recursos acadêmicos locais

81 testes backend e 60 testes de navegador (30 cenários em desktop e celular emulado). Incluem grupos vazios, fontes sem unidades, NULL/texto em branco, coordenada zero, agregações SQL e métricas multirrótulo com denominador zero. Browser confere privacidade/cancelamento de TTS com vozes simuladas locais/remotas, ausência da API/idioma, chegada tardia de vozes e falha de síntese, além das cinco telas, fontes locais e movimento reduzido. A síntese real depende das vozes instaladas; o simulador não avalia qualidade acústica. Nenhum arquivo/modelo congelado foi ajustado.

## Atualização AWS — 12/11/2026

As menções históricas acima a AWS/Docker ainda não criados descrevem aquelas etapas. A aplicação agora está publicada em EC2 com HTTPS público e alarmes; consulte [evidências de infraestrutura](infra-validacao.md) e [operação](aws-operacao.md). Nenhuma métrica sintética foi apresentada como impacto social.
