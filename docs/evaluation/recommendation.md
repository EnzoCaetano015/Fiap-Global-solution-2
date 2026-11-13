# Avaliação sintética da orientação

Avaliação técnica automatizada para trabalho acadêmico individual, com casos sintéticos preparados pelo agente. Sem estudo com cidadãos ou profissionais.

Perfis 2.0.0; limiar 0.08; seleção por evidência positiva independente.

| Medida | Híbrido TF-IDF/evidência | Palavras-chave |
| --- | --- | --- |
| Acerto no primeiro resultado — casos de tipo único | 1.0 | 0.769231 |
| Cobertura — qualquer resultado | 0.75 | 0.725 |
| Identificação de casos fora do escopo | 1.0 | 0.5 |
| Correspondência exata — múltiplos tipos | 1.0 | 0.5 |
| Correspondência exata — todos os casos | 1.0 | 0.65 |

Casos: 40. Falhas do modelo: nenhuma neste conjunto. Valores são proporções de 0 a 1; cobertura isolada não indica qualidade.

| ID | Esperado | TF-IDF | Baseline |
| --- | --- | --- | --- |
| v2-01 | CRAS | CRAS | CRAS |
| v2-02 | CRAS | CRAS | CRAS |
| v2-03 | CRAS | CRAS | CRAS |
| v2-04 | CRAS | CRAS | CRAS |
| v2-05 | CRAS | CRAS | CRAS |
| v2-06 | CRAS | CRAS | CRAS |
| v2-07 | CRAS | CRAS | sem correspondência |
| v2-08 | CRAS | CRAS | CRAS |
| v2-09 | CRAS | CRAS | CRAS |
| v2-10 | CRAS | CRAS | CRAS |
| v2-11 | CREAS | CREAS | CREAS |
| v2-12 | CREAS | CREAS | CREAS |
| v2-13 | CREAS | CREAS | CREAS |
| v2-14 | CREAS | CREAS | CREAS |
| v2-15 | CREAS | CREAS | CREAS |
| v2-16 | CREAS | CREAS | sem correspondência |
| v2-17 | CREAS | CREAS | CREAS |
| v2-18 | CREAS | CREAS | CREAS |
| v2-19 | CENTRO_POP | CENTRO_POP | sem correspondência |
| v2-20 | CENTRO_POP | CENTRO_POP | sem correspondência |
| v2-21 | CENTRO_POP | CENTRO_POP | sem correspondência |
| v2-22 | CENTRO_POP | CENTRO_POP | CENTRO_POP |
| v2-23 | CENTRO_POP | CENTRO_POP | sem correspondência |
| v2-24 | CENTRO_POP | CENTRO_POP | CENTRO_POP |
| v2-25 | CRAS, CREAS | CRAS, CREAS | CRAS, CREAS |
| v2-26 | CRAS, CENTRO_POP | CENTRO_POP, CRAS | CENTRO_POP, CRAS |
| v2-27 | CENTRO_POP, CREAS | CREAS, CENTRO_POP | CREAS |
| v2-28 | CRAS, CREAS, CENTRO_POP | CENTRO_POP, CRAS, CREAS | CENTRO_POP, CRAS |
| v2-29 | CENTRO_POP | CENTRO_POP | CENTRO_POP, CRAS |
| v2-30 | CRAS | CRAS | CRAS |
| v2-31 | sem correspondência | sem correspondência | sem correspondência |
| v2-32 | sem correspondência | sem correspondência | CRAS |
| v2-33 | sem correspondência | sem correspondência | sem correspondência |
| v2-34 | sem correspondência | sem correspondência | CREAS |
| v2-35 | sem correspondência | sem correspondência | CRAS, CREAS |
| v2-36 | sem correspondência | sem correspondência | sem correspondência |
| v2-37 | sem correspondência | sem correspondência | sem correspondência |
| v2-38 | sem correspondência | sem correspondência | sem correspondência |
| v2-39 | sem correspondência | sem correspondência | CENTRO_POP |
| v2-40 | sem correspondência | sem correspondência | CRAS |

## Precisão, recall e F1 multirrótulo

Cada tipo é uma decisão binária independente. TP/FP/FN/TN incluem todos os cenários, inclusive fora do escopo. Denominadores zero retornam 0; macro considera os três tipos. Similaridade não é confiança.

| Método / tipo | Precisão | Recall | F1 | TP | FP | FN | TN |
| --- | --- | --- | --- | --- | --- | --- | --- |
| model / CRAS | 1.0 | 1.0 | 1.0 | 14 | 0 | 0 | 26 |
| model / CREAS | 1.0 | 1.0 | 1.0 | 11 | 0 | 0 | 29 |
| model / CENTRO_POP | 1.0 | 1.0 | 1.0 | 10 | 0 | 0 | 30 |
| model / micro | 1.0 | 1.0 | 1.0 | — | — | — | — |
| model / macro | 1.0 | 1.0 | 1.0 | — | — | — | — |
| baseline / CRAS | 0.764706 | 0.928571 | 0.83871 | 13 | 4 | 1 | 22 |
| baseline / CREAS | 0.818182 | 0.818182 | 0.818182 | 9 | 2 | 2 | 27 |
| baseline / CENTRO_POP | 0.833333 | 0.5 | 0.625 | 5 | 1 | 5 | 29 |
| baseline / micro | 0.794118 | 0.771429 | 0.782609 | — | — | — | — |
| baseline / macro | 0.805407 | 0.748918 | 0.760631 | — | — | — | — |

## Limitações

- Apenas três perfis editoriais, não 92 exemplos independentes.
- Casos sintéticos do mesmo autor não demonstram generalização.
- Correspondência lexical não compreende negação, contexto ou ironia com confiabilidade.
- Não mede elegibilidade, atendimento, vagas, distância ou impacto social.

Perfis, parâmetros, engine e lock foram congelados antes da primeira execução deste conjunto. Os rótulos são expectativas técnicas propostas para o exercício acadêmico. Não foram ajustados para melhorar os números após a avaliação. Detalhes e hashes no JSON ao lado.
