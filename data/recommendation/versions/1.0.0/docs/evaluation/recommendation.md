# Avaliação sintética da orientação

Casos e rótulos preparados pelo agente; revisão humana independente pendente. Sem validação com cidadãos ou profissionais.

Perfis 1.0.0; limiar 0.15; diferença para múltiplas possibilidades 0.05.

| Medida | TF-IDF/cosseno | Palavras-chave |
| --- | --- | --- |
| Acerto no primeiro resultado — casos de tipo único | 0.888889 | 0.888889 |
| Cobertura — qualquer resultado | 0.71875 | 0.65625 |
| Identificação de casos fora do escopo | 0.7 | 0.8 |
| Correspondência exata — múltiplos tipos | 0.0 | 0.5 |
| Correspondência exata — todos os casos | 0.71875 | 0.8125 |

Casos: 32. Falhas do modelo: eval-09, eval-12, eval-19, eval-20, eval-21, eval-22, eval-25, eval-26, eval-32. Valores são proporções de 0 a 1; cobertura isolada não indica qualidade.

| ID | Esperado | TF-IDF | Baseline |
| --- | --- | --- | --- |
| eval-01 | CRAS | CRAS | CRAS |
| eval-02 | CRAS | CRAS | CRAS |
| eval-03 | CRAS | CRAS | CRAS |
| eval-04 | CRAS | CRAS | CRAS |
| eval-05 | CRAS | CRAS | CRAS |
| eval-06 | CRAS | CRAS | CRAS |
| eval-07 | CREAS | CREAS | CREAS |
| eval-08 | CREAS | CREAS | CREAS |
| eval-09 | CREAS | sem correspondência | CREAS |
| eval-10 | CREAS | CREAS | CREAS |
| eval-11 | CREAS | CREAS | sem correspondência |
| eval-12 | CREAS | sem correspondência | CREAS |
| eval-13 | CENTRO_POP | CENTRO_POP | CENTRO_POP |
| eval-14 | CENTRO_POP | CENTRO_POP | sem correspondência |
| eval-15 | CENTRO_POP | CENTRO_POP | CENTRO_POP |
| eval-16 | CENTRO_POP | CENTRO_POP | CENTRO_POP |
| eval-17 | CENTRO_POP | CENTRO_POP | CENTRO_POP |
| eval-18 | CENTRO_POP | CENTRO_POP | CENTRO_POP |
| eval-19 | CRAS, CREAS | CREAS | sem correspondência |
| eval-20 | CENTRO_POP, CREAS | CENTRO_POP | CREAS |
| eval-21 | CRAS, CREAS | CREAS | CRAS, CREAS |
| eval-22 | CRAS, CREAS | CRAS | CRAS, CREAS |
| eval-23 | sem correspondência | sem correspondência | sem correspondência |
| eval-24 | sem correspondência | sem correspondência | sem correspondência |
| eval-25 | sem correspondência | CENTRO_POP | sem correspondência |
| eval-26 | sem correspondência | CRAS | CRAS |
| eval-27 | sem correspondência | sem correspondência | CRAS |
| eval-28 | sem correspondência | sem correspondência | sem correspondência |
| eval-29 | sem correspondência | sem correspondência | sem correspondência |
| eval-30 | sem correspondência | sem correspondência | sem correspondência |
| eval-31 | sem correspondência | sem correspondência | sem correspondência |
| eval-32 | sem correspondência | CENTRO_POP | sem correspondência |

## Limitações

- Apenas três perfis editoriais, não 92 exemplos independentes.
- Casos sintéticos do mesmo autor não demonstram generalização.
- Correspondência lexical não compreende negação, contexto ou ironia com confiabilidade.
- Não mede elegibilidade, atendimento, vagas, distância ou impacto social.

Perfis, parâmetros, engine e lock foram congelados antes da primeira execução deste conjunto. Os rótulos são expectativas técnicas propostas, sujeitos a revisão humana. Não foram ajustados para melhorar os números após a avaliação. Detalhes e hashes no JSON ao lado.
