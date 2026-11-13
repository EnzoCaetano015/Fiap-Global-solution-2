# API /api/v1

Contrato completo em `/docs` e `/openapi.json`. JSON, datas ISO AAAA-MM-DD e campos desconhecidos como null. O marcador do banco determina `loaded`/`not_loaded`, nunca a mera existência das tabelas.

## Consulta do catálogo
`GET /units`: `q` opcional (1–200 caracteres não brancos), `type` opcional (CRAS/CREAS/CENTRO_POP), `district` opcional (1–100 caracteres não brancos), `page` >=1 (padrão 1), `page_size` 1–100 (padrão 20).

Busca q é correspondência textual literal no nome **ou** endereço; filtros são combinados por AND. Busca e distrito ignoram acentos/maiúsculas e normalizam espaços. Distrito é igualdade, não busca parcial. Metacaracteres SQL LIKE são tratados literalmente. Ordenação estável: nome normalizado e ID.

Resposta: `status`, `message`, `items: UnitOut[]`, `total` de correspondências antes da paginação, `page`, `page_size` e `total_pages`. Página além do fim retorna items vazio mantendo o total. Catálogo não carregado retorna status=not_loaded, items=[], total=0 e total_pages=0; não significa ausência de serviços na cidade.

`GET /units/{unit_id}`: inteiro positivo; unidade disponível retorna UnitOut; ausente retorna 404 com detail; identificador inválido retorna 422.

## Metadados
`GET /catalog/metadata`: status, message, loaded_on (data UTC da importação), collected_on (coleta mais recente entre fontes), total_units, types, districts e sources. Cada source tem id, url, collected_on e notes (título e limitações).

As opções são valores reais do catálogo; se districts=[], não existe distrito verificável disponível para filtro. Não preencher com nomes de bairros. Sem carga: datas e total null, opções/fontes vazias. Fontes podem ter datas diferentes, consultáveis individualmente.

## Indicadores
`GET /indicators`: status, message, total_units, by_type, by_district e missing_district_count. Distritos desconhecidos não entram em by_district; são contados separadamente. A soma de distritos conhecidos + desconhecidos equivale ao total. Sem carga: totais null e distribuições vazias. Contagens não medem impacto social nem vagas.

## Sistema e orientação
`GET /health`: 200 status=ok indica processo disponível, não prontidão do catálogo.

`POST /recommendations`: body com **need obrigatório**, string de 1–500 caracteres não brancos após trim; district opcional (1–100 caracteres), também aceita null. Objeto vazio, need=null e campos extras retornam 422. Não enviar CPF, nomes ou detalhes sensíveis.

Resposta 200: status=available, outcome, message, profile_version e items. Cada item tem type (CRAS/CREAS/CENTRO_POP), title, description, score, reasons, matched_terms, sources e available_unit_count. O score é similaridade lexical de 0 a 1, não confiança estatística ou probabilidade de atendimento; a interface não o apresenta como percentual.

Outcomes:
- matched: um tipo tem evidência positiva e similaridade >=0,08.
- multiple_matches: dois ou três tipos têm evidências positivas independentes e similaridade >=0,08; todos são possibilidades.
- no_match: ausência de evidência positiva ou similaridade insuficiente; items vazio, sem recomendação aleatória.
- no_units: há correspondência, mas todos os tipos selecionados têm zero registros para o filtro. Items conserva a explicação do tipo com contagem zero. O distrito não é ampliado silenciosamente.

Resposta 503: status=unavailable, reason=catalog_not_loaded ou profiles_unavailable e message. O catálogo continua disponível quando somente os perfis de orientação falham. As consultas não são persistidas nem entram em cache do modelo; apenas o índice público é reutilizado.

O endpoint passou do stub 501 para esse contrato de tipos de serviço; não retorna mais o UnitOut individual da proposta inicial. A necessidade agora é obrigatória. O frontend e testes foram atualizados em conjunto.

Erros 422 têm detail com loc, msg e type, omitindo input. Strings em branco e parâmetros inválidos são recusados. Não registrar consultas ou corpos em logs. Não existem endpoints públicos de importação/edição. Falha de conexão é exibida com nova tentativa na interface; erro não é tratado como lista vazia.

## Compatibilidade
UnitOut e rotas existentes foram preservados. Campos de paginação, ausência de distrito e rota de metadados foram acrescentados. Clientes devem interpretar `total` como total das correspondências, não como tamanho da página.

## Qualidade documental

`GET /api/v1/catalog/quality`: status/message como nos contratos existentes, `as_of` (data de referência UTC), `total_units` (inteiro ou null), `summary` (grupo global ou null), `by_type` e `by_source` (listas de grupos).

Cada grupo contém `key` string estável, `label`, `source_url` (URL ou null), `total_units`, `fields`, `oldest_verified_on`, `newest_verified_on` e `unknown_verified_on_count`. As datas de conferência não são datas de atendimento ou de publicação. `fields` contém address, district, phone, email, opening_hours, latitude, longitude e verified_on. Cada campo retorna `present_count`, `missing_count` e `completeness`: proporção de 0 a 1, com seis casas, ou null se o grupo não tiver registros. Texto vazio/apenas espaços conta como ausente; coordenada zero é conhecida. A resposta não modifica dados persistidos.

Base não carregada: total_units=null, summary=null e listas vazias. Base carregada vazia: total_units=0, grupo global com contagens zero e proporções null; fontes cadastradas continuam na lista com zero unidades. Fontes são preservadas por LEFT JOIN. Grupos por tipo e fonte somam o total global. COALESCE é usado somente em resultados de apresentação/agregação, sem substituir os NULL do catálogo.

O endpoint não aceita nem persiste necessidades de cidadãos. Não mede cobertura territorial, demanda, vagas ou impacto social. Nenhum contrato anterior foi removido.
