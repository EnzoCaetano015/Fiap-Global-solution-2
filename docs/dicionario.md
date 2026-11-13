# Dicionário

## units
| Campo | Tipo SQL / API | Regra |
| --- | --- | --- |
| id | INTEGER / integer | Chave estável explícita do catálogo; inteiro de 48 bits derivado de tipo/nome |
| name | VARCHAR(200) / string | Nome oficial obrigatório |
| type | VARCHAR(20) / enum | CRAS, CREAS, CENTRO_POP; restrição no banco |
| description | TEXT / string ou null | Descrição curada |
| address | TEXT / string ou null | Endereço da unidade |
| district | VARCHAR(100) / string ou null | Distrito oficial, não bairro |
| phone, email | VARCHAR(200) / string ou null | Contatos institucionais públicos |
| opening_hours | VARCHAR(200) / string ou null | Texto da fonte |
| latitude, longitude | FLOAT / number ou null | Coordenadas da unidade, não do cidadão |
| source_id | INTEGER / não exposto | Referência a sources.id |
| source_url | TEXT / URL HTTP(S) | Fonte pública verificável |
| verified_on | DATE / date ou null | Conferência documental, não data da publicação ou confirmação telefônica |

## sources
id (INTEGER, chave primária); url (TEXT, obrigatório); collected_on (DATE, obrigatório); notes (TEXT ou null, versão e limitações).

## dataset_state
id (INTEGER, aplicação consulta id=1); loaded_on (DATE, conclusão de importação revisada). Sem marcador inicial.

Tabelas novas iniciam vazias; a CLI carrega o catálogo validado em transação. Não inserir marcador para aparentar base carregada. Importador futuro deverá validar referências, duplicatas, URLs, coordenadas (-90…90/-180…180) e tamanhos: SQLite não impõe tamanho de VARCHAR. Não substituir campos ausentes por valores inventados.

## Campos de resposta adicionais
Listagem: page, page_size, total_pages e total antes da paginação. Metadados: loaded_on, collected_on, total_units, types/districts disponíveis e sources. Indicadores: missing_district_count separado de by_district.

O esquema SQL existente foi preservado: Source.notes contém título e observações da origem; DatasetState.loaded_on é a data UTC da importação. Não foi necessário migrar colunas. Nos 92 registros desta versão, distrito e coordenadas são null; não foram inferidos. verified_on refere-se apenas à conferência documental da extração.

## Visão derivada de qualidade (sem migração)

CatalogQuality/QualityGroup/FieldCompleteness são contratos de leitura, não tabelas novas. Grupos globais, por tipo e por fonte são calculados com COUNT, SUM(CASE...), MIN/MAX e LEFT JOIN. A contagem de ausentes é total - presentes; proporção indefinida usa null. Uma fonte sem unidades tem total zero e não soma uma ausência fictícia da linha externa do JOIN. Datas oldest/newest consideram apenas datas conhecidas; unknown_verified_on_count registra as demais.

as_of é a data UTC no instante da consulta, não uma nova data de conferência dos registros. As datas originais e o esquema SQLite foram preservados.
