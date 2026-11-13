# Matriz da Global Solution

| Requisito | Evidência atual | Pendência |
| --- | --- | --- |
| Problema e público | Hipótese e público definidos | Fundamentação documental nas fontes oficiais; sem estudo de campo |
| Ecossistema | Cidadãos, equipe, SMADS e profissionais como atores propostos | Validar papéis; não alegar parceria |
| Programa funcional | Busca, filtros, paginação, detalhes e indicadores | Avaliação de uso pelo grupo |
| Dados e resultados | 92 registros, snapshots, importação, gráfico/tabela e limitações | Revisar periodicamente fontes |
| Abordagem recente de IA | TF-IDF/cosseno, três perfis, orientação e avaliação sintética com baseline | Limitações lexicais documentadas; ampliar cenários quando necessário |
| Banco SQL | Modelos, consultas parametrizadas e importação transacional | Evidências finais da equipe |
| Testes e limitações | 81 testes backend e 60 navegador, registrados em validação | Grupo precisa executar/revisar a versão final |
| Segurança | Sem persistência de consultas, sem nomes de responsáveis nos snapshots | Revisão final antes de publicação |
| Colaboração | Enzo Caetano Peracio Rodrigues, trabalho individual | Informar turma; não inventar colaboração |
| Vídeo até 5 minutos | Não produzido | Demonstrar solução/decisões e fornecer link acessível |
| PDF único | Documentação em Markdown | Estrutura pedida, identificação, links e código em texto |
| GitHub privado | [Repositório privado](https://github.com/EnzoCaetano015/Global-solution-2), código enviado e convite da tutoria emitido | Aguardar e conferir aceite de fiap-tutoria |

## ODS propostos
| ODS | Relação | Medição futura |
| --- | --- | --- |
| 1 — Erradicação da pobreza | Orientação sobre portas de entrada da assistência | Localização correta em cenários; não prova redução de pobreza |
| 10 — Redução das desigualdades | Informação pública mais clara | Sucesso de tarefas por perfis e barreiras de acessibilidade |
| 11 — Cidades sustentáveis | Visibilidade da rede territorial | Cobertura verificável do catálogo e tempo para localizar fonte; não equivale a atendimento |

O catálogo já apresenta resultados reais de organização dos dados, mas não conclui a GS. PDF final exige Introdução, Desenvolvimento, Resultados Obtidos ou Esperados e Conclusões; nomes/turma na primeira página e links do vídeo/repositório. Código como texto, nunca prints. ZIP não substitui documentação. Vídeo obrigatório independentemente do pódio, cuja participação segue pendente.

## Orientação por tipo de serviço
Versão 2.0.0: evidência positiva por tipo, tratamento conservador de negação e TF-IDF/cosseno por trecho. Nos 40 novos cenários sintéticos: 40/40 correspondências exatas, contra 26/40 da baseline; 26/26 acertos top-1 em tipo único, 10/10 abstinências fora do escopo e 4/4 casos de múltiplos tipos. Nos 32 casos antigos, agora usados como regressão conhecida: 32/32, contra 23/32 na versão original. Resultados restritos a esses conjuntos artificiais; não demonstram desempenho com a população. [Relatório reproduzível](evaluation/recommendation.md).

Os testes verificam 200/422/503, limiares, empates, filtros sem unidades, não alteração do índice por consultas e ausência de escrita SQL. Navegador verifica orientação → catálogo filtrado → detalhes, edição/limpeza, repetição impedida enquanto pendente, retry, indisponibilidade, múltiplas possibilidades, ausência de correspondência e nenhum need em URLs/localStorage/sessionStorage. Consultas de teste são sintéticas. Docker/EC2 implantados no AWS Academy; fluxo público HTTPS e monitoramento verificados. [Evidências](infra-validacao.md). PDF e vídeo ainda não foram produzidos.

## Ampliação local: interface, SQL e texto-fala

Cinco telas modernizadas, voz local com alternativa textual, qualidade por fonte/tipo em SQL e métricas multirrótulo adicionais implementadas. Evidências em [interface](interface-e-acessibilidade.md) e [conteúdos do semestre](conteudos-semestre.md). CloudWatch/SNS e execução AWS implementados; confirmação da assinatura SNS, PDF e vídeo permanecem pendentes.
