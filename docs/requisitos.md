# Matriz de requisitos e evidências

| Área | Implementação | Evidência |
| --- | --- | --- |
| Problema e público | Consulta da rede de assistência social de São Paulo | Fontes oficiais e documentação do projeto |
| Programa funcional | Busca, filtros, paginação, detalhes, orientação e indicadores | Cinco telas e contratos da API |
| Dados | 92 unidades, 14 fontes, snapshots e importação transacional | data/README.md e manifestos |
| IA | TF-IDF/cosseno e regras explícitas para três perfis de serviço | docs/recomendacao.md |
| Avaliação técnica | 40 cenários sintéticos comparados com baseline | docs/evaluation/recommendation.md |
| SQL | Modelagem, consultas parametrizadas e agregações por fonte/tipo | Repository e endpoint catalog/quality |
| Testes | 81 testes backend e 60 testes de navegador registrados | docs/validacao.md |
| Segurança e acessibilidade | Minimização, HTTPS, voz local e alternativa textual | docs/interface-e-acessibilidade.md |
| Nuvem | Docker Compose em EC2, EBS, S3, SSM, CloudWatch e SNS | docs/aws-operacao.md |
| Autoria | Enzo Caetano Peracio Rodrigues, trabalho individual | Tecnologia em Inteligência Artificial (On-Line) |
| Documentação | Arquitetura, fluxos, dados, código e resultados | docs/entrega/Perto-de-Voce-Global-Solution.pdf |

## ODS relacionados

| ODS | Relação com o projeto |
| --- | --- |
| 1 - Erradicação da pobreza | Informação sobre portas de entrada da assistência social |
| 10 - Redução das desigualdades | Informação pública legível e leitura por voz local |
| 11 - Cidades sustentáveis | Consulta da rede de serviços de São Paulo |

Os indicadores do catálogo e a avaliação sintética medem aspectos técnicos. Não constituem medição de impacto social. A fundamentação é documental e a avaliação de IA usa casos artificiais identificados.

## Orientação e qualidade

A V2 utiliza evidência positiva por tipo, tratamento conservador de negação e TF-IDF/cosseno por trecho. Nos 40 cenários sintéticos, houve 40 correspondências exatas, contra 26 da baseline. Resultados restritos a esse conjunto, sem evidência de generalização com cidadãos.

As consultas são processadas em memória. Testes verificam contratos, abstenção, múltiplos tipos, filtros sem unidades e ausência de escrita SQL. Indicadores de qualidade preservam campos desconhecidos e distinguem completude documental de atendimento.

Vídeo demonstrativo: https://youtu.be/fLEL84lqeiU
