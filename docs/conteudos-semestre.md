# Conteúdos do semestre e evidências da POC

| Conteúdo | Aplicação demonstrável | Limite |
| --- | --- | --- |
| F5 cap. 4/5 — SQL e manipulação | Tabelas relacionais, restrições e importação transacional | SQLite; não Oracle/MongoDB |
| F5 cap. 8 — Segurança | Minimização, consultas parametrizadas e isolamento do runtime | Não é auditoria completa |
| F6 cap. 4/5 — Consultas e funções SQL | JOIN, GROUP BY, CASE, COALESCE, MIN/MAX em qualidade por fonte/tipo | Não preenche dados desconhecidos |
| F6 cap. 6 — Pipeline e qualidade | Fontes públicas, extração, validação, manifestos/hashes, completude | Não comprova cobertura de atendimento |
| F6 cap. 13 — Recomendação | TF-IDF/cosseno, regras de evidência, explicações, baseline, precisão/recall/F1 e confusão multirrótulo | Três perfis; casos sintéticos; sem treinamento supervisionado |
| F7 cap. 3 — Texto-fala | Leitura de orientação e informações públicas, apenas voz local portuguesa | Integra TTS; não treina modelos de áudio nem capta fala |
| F7 cap. 6 — Contêineres/CloudFormation | Docker Compose em EC2 e CloudFormation executado | Instância única; sem ECS ou alta disponibilidade |
| F7 cap. 8 — Princípios de POO | Classes de serviços, repositórios e encapsulamento em Python | Encapsulamento de responsabilidades |

F7 cap. 5: alarmes EC2/CPU/sonda, métrica customizada e SNS implementados na AWS. Ações SNS verificadas. [Evidências e operação](aws-operacao.md).

Esta matriz relaciona o conteúdo do semestre às evidências de código e testes do projeto.
