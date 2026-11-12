# Dados atuais e IA futura

## Dados utilizados
O catálogo foi coletado em 11/11/2026 das listas regionais oficiais de CRAS, CREAS e Centro POP, vinculadas às páginas de apresentação da Prefeitura. Contém 92 unidades (54/32/6), com 14 fontes. Origem, transformação, campos incompletos, checksums e comandos estão em [data/README.md](../data/README.md) e nos manifestos versionados.

Há endereço, telefone, e-mail institucional e horário para todos os registros publicados neste recorte. Distrito e coordenadas não foram informados: permanecem null. Nomes de responsáveis foram descartados antes de salvar. Resumos de descrição são editoriais por tipo, apoiados nas páginas oficiais. Conferência documental não equivale a confirmação com a unidade.

O protótipo já permite uma apresentação objetiva dos dados: contagens por tipo, gráfico de barras, tabela e indicador de ausência de distrito. Não contém estatísticas inventadas de vagas, atendimentos ou impacto social.

## Orientação implementada
Versão 2.0.0: evidência positiva por tipo, tratamento conservador de negação e TF-IDF/cosseno por trecho. Nos 40 novos cenários sintéticos: 40/40 correspondências exatas, contra 26/40 da baseline; 26/26 acertos top-1 em tipo único, 10/10 abstinências fora do escopo e 4/4 casos de múltiplos tipos. Nos 32 casos antigos, agora usados como regressão conhecida: 32/32, contra 23/32 na versão original. Resultados restritos a esses conjuntos artificiais; não demonstram desempenho com a população. [Relatório reproduzível](evaluation/recommendation.md).

## Escopo acadêmico e impacto
Trabalho individual de Enzo Caetano Peracio Rodrigues. Pesquisa com cidadãos e profissionais não integra esta etapa. Não houve estudo de campo nem confirmação de impacto social. A fundamentação do problema é documental, apoiada nas fontes oficiais. Consultas são processadas somente em memória, sem analytics ou envio a provedores externos.
