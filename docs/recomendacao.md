# Orientação explicável — versão 2

São classificados três perfis públicos de serviço, sem ordenar individualmente as 92 unidades. Os perfis, sinônimos, palavras vazias, evidências e exclusões estão em `data/recommendation/profiles.json`, com fontes oficiais e data de conferência documental. Não determina elegibilidade, vagas ou atendimento territorial.

## Algoritmo

1. Normaliza acentos e maiúsculas e expande sinônimos versionados.
2. Separa trechos por pontuação e conjunções. Busca evidências positivas explícitas por tipo, aceitando conectivos como “de” e “meu”. Palavras genéricas como “rua” isolada não bastam.
3. Recusa evidência precedida por negação no mesmo trecho. Construções específicas de falta (“não tenho renda”) e dificuldade (“não sei como”, “não consigo”) são tratadas separadamente. Há exclusões editoriais como imposto de renda e teto solar. Regras conservadoras não equivalem a compreensão geral da língua.
4. Calcula TF-IDF com unigramas/bigramas e cosseno apenas nos trechos com evidência positiva. O índice contém somente os três perfis públicos, construído uma vez. Consultas não ajustam vocabulário ou pesos.
5. Seleciona todos os tipos independentemente sustentados com cosseno >=0,08. O maior cosseno de trecho ordena os resultados. A regra antiga de diferença <0,05 foi substituída: necessidades distintas podem ter escores diferentes. Sem evidência suficiente, abstém-se.
6. Explica com termos do vocabulário publicado, descrição e fonte. O repositório consulta a quantidade disponível, respeitando distrito sem ampliar o filtro. Similaridade não é probabilidade; a interface não exibe percentual.

## Reprodução e histórico

Da pasta `src/backend`: `.venv/Scripts/python.exe -m app.modules.recommendations.evaluate`. O comando verifica hashes antes de avaliar e gera `docs/evaluation/recommendation.json` e `.md`. Não acessa a internet nem grava consultas reais.

A versão 1.0.0 está preservada em `data/recommendation/versions/1.0.0`, incluindo código, perfis, hashes, casos e relatórios originais. Seus 32 casos passaram a ser regressões conhecidas, usadas durante o desenvolvimento da V2, e não uma avaliação inédita. Dez exemplos separados permanecem em development.json. A V2 foi congelada em frozen.json antes da criação e execução dos 40 novos casos. O relatório mantém falhas por cenário, inclusive quando não houver falhas neste conjunto.

Versão 2.0.0: evidência positiva por tipo, tratamento conservador de negação e TF-IDF/cosseno por trecho. Nos 40 novos cenários sintéticos: 40/40 correspondências exatas, contra 26/40 da baseline; 26/26 acertos top-1 em tipo único, 10/10 abstinências fora do escopo e 4/4 casos de múltiplos tipos. Nos 32 casos antigos, agora usados como regressão conhecida: 32/32, contra 23/32 na versão original. Resultados restritos a esses conjuntos artificiais; não demonstram desempenho com a população. [Relatório reproduzível](evaluation/recommendation.md).

Os casos foram preparados pelo mesmo agente para avaliação automatizada do trabalho acadêmico individual. Não houve revisão externa, estudo com cidadãos/profissionais, medição de satisfação ou impacto social. Essas atividades não são exigidas como uma etapa deste projeto. A proximidade entre o vocabulário dos casos e os perfis limita a evidência de generalização. Ironia, negação distante, erros de escrita e construções não previstas podem produzir erros. Não se alegam precisão geral de 100% ou superioridade fora desses casos.

## Privacidade

Necessidade apenas em memória; sem persistência SQL, logs de conteúdo, analytics, cache de consultas ou provedores externos. Só o índice de perfis públicos é reutilizado. Corpo inválido não é ecoado nos erros 422. A necessidade não entra na URL nem no armazenamento do navegador. Testes usam entradas sintéticas identificadas.

## Métricas adicionais multirrótulo

O relatório também calcula precisão, recall, F1 e suporte por tipo, médias micro/macro e confusão binária TP/FP/FN/TN por CRAS, CREAS e CENTRO_POP. Um cenário pode ter mais de um tipo esperado e sugerido; não se usa uma matriz 3×3 de rótulo único. Cenários fora do escopo participam como negativos para cada tipo; recomendações indevidas aumentam falsos positivos. Não se criou uma quarta categoria de serviço.

Precisão = TP/(TP+FP); recall = TP/(TP+FN); F1 = 2TP/(2TP+FP+FN). Denominadores zero retornam 0 explicitamente; macro considera sempre os três tipos. Micro agrega contagens antes do cálculo, macro é a média dos escores por tipo. Métricas anteriores continuam no relatório. Os arquivos/modelos congelados e o conjunto final da V2 não foram alterados: são novas medidas sobre as mesmas previsões, sem treinamento ou ajuste posterior do modelo. O histórico V1 permanece byte a byte.

Nos 40 casos artificiais existentes, F1 micro/macro do modelo é 1; a baseline tem F1 micro 0,782609 e macro 0,760631. São resultados restritos aos casos preparados, sem evidência de precisão geral ou validação com cidadãos. Reportar os limites junto dos números.
