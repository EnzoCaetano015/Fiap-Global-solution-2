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

## Limitações

- Apenas três perfis editoriais, não 92 exemplos independentes.
- Casos sintéticos do mesmo autor não demonstram generalização.
- Correspondência lexical não compreende negação, contexto ou ironia com confiabilidade.
- Não mede elegibilidade, atendimento, vagas, distância ou impacto social.

Perfis, parâmetros, engine e lock foram congelados antes da primeira execução deste conjunto. Os rótulos são expectativas técnicas propostas para o exercício acadêmico. Não foram ajustados para melhorar os números após a avaliação. Detalhes e hashes no JSON ao lado.
