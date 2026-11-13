# Hospedagem — AWS Academy / EC2

Uma EC2 com Docker Compose, SQLite em EBS e proxy Caddy foi implantada no AWS Academy. Aplicação: https://184.198.227.186. [Estado e operação atuais](../docs/aws-operacao.md), incluindo alarmes CloudWatch/SNS e certificado público sem domínio. Os procedimentos abaixo também permitem reproduzir a infraestrutura em outra sessão autorizada.

## Arquitetura

```mermaid
flowchart LR
  B[Navegador HTTPS] --> SG[Security Group: 80/443 quando habilitado]
  SG --> C[Caddy: frontend React + proxy]
  C --> A[FastAPI: porta interna 8000]
  A --> E[(EBS criptografado: SQLite)]
  O[Aluno: sessão AWS Academy] --> S[Systems Manager]
  S --> I[EC2 Amazon Linux 2023]
  R[Artefato ZIP com SHA-256] --> P[S3 privado e versionado]
  P --> I
```

Não há ALB, NAT Gateway, ECS, ECR, RDS, Route 53, Elastic IP ou novas roles IAM. A EC2 usa o instance profile **já existente**, inicialmente `LabInstanceProfile`. O nome e as permissões variam conforme o laboratório: confirmar no Academy. A API e o banco não têm portas publicadas. A administração usa SSM, sem SSH/porta 22.

O security group começa sem entrada pública. Na implantação atual, o aluno autorizou TCP 80/443 para 0.0.0.0/0. Caddy atende HTTPS com certificado para o IPv4 público, sem domínio, usando perfil ACME shortlived. Administração permanece via SSM, sem SSH. Não publique o formulário via HTTP sem TLS.

## 1. Testar Docker localmente

Na raiz, com Docker Desktop Linux iniciado:

```powershell
docker compose build
docker compose run --rm --no-deps api python -m app.cli import-catalog --dry-run
docker compose run --rm --no-deps api python -m app.cli import-catalog
docker compose up -d --no-build --wait
```

Abra [localhost:8080](http://localhost:8080). O frontend usa `/api/v1` na mesma origem; não tenta acessar localhost:8000 no computador do visitante. `.runtime/` guarda os arquivos locais. `docker compose down` remove os contêineres, preservando o diretório. Em Linux, crie `.runtime/db` e dê propriedade ao UID/GID 10001 antes da importação (`sudo install -d -o 10001 -g 10001 .runtime/db`). A configuração local é diferente da publicação HTTPS; veja `infra/runtime.env.example`.

## 2. Credenciais temporárias do Academy

Inicie o Learner Lab na plataforma da faculdade. Abra **AWS Details → AWS CLI** e configure o perfil `academy` no seu gerenciador de credenciais AWS local, incluindo **aws_session_token**. Use apenas os valores temporários exibidos pelo laboratório. Não cole credenciais no chat, nos arquivos do projeto, no GitHub, no Dockerfile ou em UserData.

As credenciais expiram: uma sessão nova requer atualização do perfil. `aws configure` sozinho não solicita session token; ele precisa estar configurado também. Confirme região permitida no laboratório (exemplo abaixo: `us-east-1`) e obtenha o ID de 12 dígitos da conta **Academy** no console. Não use sua conta pessoal. O CLI do projeto recusa qualquer conta diferente da esperada.

Neste PC, a sessão Academy foi confirmada no perfil **default**, conta **063386412529**, região **us-east-1**. Para usá-la nos exemplos abaixo, substitua `--profile academy` por `--profile default` e informe o ID real da conta. Comandos que omitem `--profile` usam o default do script, `academy`; acrescente `--profile default` também nesses casos. O estado e o plano específicos desta sessão estão em [docs/infra-plan.md](../docs/infra-plan.md). Nenhuma chave foi copiada para o projeto.

```powershell
aws sts get-caller-identity --profile academy --region us-east-1
python infra/aws/manage.py preflight --profile academy --region us-east-1 --account 123456789012
```

`123456789012` é um exemplo; substitua pelo ID real. Preflight valida identidade e template remotamente, sem criar recursos. Não confirma todas as permissões do laboratório. O role associado precisa permitir SSM, leitura do bucket do projeto e o usuário precisa permitir CloudFormation, EC2/VPC/EBS/S3 e `iam:PassRole` para o profile existente. Se o Academy negar algo, registre a restrição e adapte; não crie roles nem amplie políticas para contornar regras.

## 3. Revisar e provisionar

```powershell
python infra/aws/manage.py plan --profile academy --region us-east-1 --account 123456789012
```

Cria somente um change set **sem executar**. Revise no CloudFormation: uma EC2 `t3.small`, disco raiz gp3 de 24 GiB, disco persistente gp3 de 10 GiB, VPC/subnet pública/rotas/IGW, security group fechado e bucket S3 privado. `t3.small` pode não ser permitido no seu laboratório; o CLI aceita também t3.medium/t2.small/t2.medium. Tipos maiores custam mais. Não se presume gratuidade ou saldo disponível.

Somente depois de revisar plano, permissões e saldo Academy:

```powershell
python infra/aws/manage.py provision --profile academy --region us-east-1 --account 123456789012 --execute
python infra/aws/manage.py status --profile academy --region us-east-1 --account 123456789012
```

A primeira criação resolve a AMI AL2023 x86_64 pelo parâmetro público SSM; seu ID fica fixado nas atualizações subsequentes. Isso evita trocar a EC2 implicitamente ao atualizar a aplicação. A stack não declara sucesso do aplicativo: UserData ainda precisa terminar e criar `/opt/perto/bootstrap-ready`. Em falha, consultar `/var/log/cloud-init-output.log` via SSM/console.

## 4. Publicar a aplicação por SSM

```powershell
python infra/aws/manage.py package
python infra/aws/manage.py release --profile academy --region us-east-1 --account 123456789012 --execute
```

O pacote é determinístico e exclui `.git`, `.aws`, `.env`, bancos locais, dependências e caches. Uma verificação adicional recusa padrões de tokens/chaves conhecidos; não substitui revisão de arquivos. SHA-256 identifica cada ZIP. S3 usa criptografia e versionamento. A EC2 verifica o hash, constrói as imagens, valida/importa o catálogo offline e verifica saúde e metadados. O código privado não exige token GitHub dentro da EC2. Bases e perfis publicados via imagem são os mesmos arquivos revisados do repositório.

A atualização faz backup SQLite consistente antes de importar e tem breve indisponibilidade, por ser uma única instância. Uma falha aciona tentativa de voltar aos contêineres da versão anterior. Isso não é garantia de rollback de schema/banco; nesta versão não há migração de schema. Não faz rolling deploy nem alta disponibilidade. Certificado/DNS e interface no navegador devem ser conferidos separadamente após a implantação.

Para visualizar sem domínio, instale o [Session Manager plugin](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html) no PC e use o InstanceId retornado por `status`:

```powershell
aws ssm start-session --target i-SUBSTITUA --document-name AWS-StartPortForwardingSession --parameters 'portNumber=80,localPortNumber=8080' --profile academy --region us-east-1
```

Abra [localhost:8080](http://localhost:8080) enquanto o túnel estiver ativo. A conexão administrativa é transportada pela sessão SSM; o security group permanece fechado para visitantes.

## 5. Domínio e acesso público

Defina um registro DNS A apontando para o IP público da EC2. O IP pode mudar depois de parar/iniciar o laboratório; sem Elastic IP, será preciso atualizar o DNS. Não compramos domínio nesta etapa.

```powershell
python infra/aws/manage.py plan --account 123456789012 --public-cidr 0.0.0.0/0 --site exemplo.seudominio.com --origin https://exemplo.seudominio.com
python infra/aws/manage.py provision --account 123456789012 --public-cidr 0.0.0.0/0 --site exemplo.seudominio.com --origin https://exemplo.seudominio.com --execute
python infra/aws/manage.py release --account 123456789012 --site exemplo.seudominio.com --origin https://exemplo.seudominio.com --execute
```

Esses comandos usam por padrão perfil academy/região us-east-1; informe outros valores quando necessário. `0.0.0.0/0` abre somente as portas web 80 e 443 para a internet. Para restringir a um CIDR, valide também como a autoridade certificadora alcançará o desafio HTTPS; o fluxo padrão supõe acesso público às portas web. Também é possível usar um IPv4 público em --site e https://IP em --origin; release seleciona Caddyfile.public-ip com ACME shortlived. Sem HTTPS válido, mantenha o preview via SSM. O túnel HTTP descrito acima destina-se ao modo privado :80; a implantação pública redireciona HTTP para HTTPS.

## Persistência, backup e recuperação

EBS criptografado separado, montado em `/srv/perto-state`, contém banco, certificados e arquivos do Caddy. Docker exige a montagem via dependência systemd: não deve iniciar silenciosamente com outro diretório se o volume faltar. Uma instância, um worker Uvicorn e um escritor de catálogo preservam a estratégia SQLite aprovada.

Antes de cada release, a API SQLite backup cria `/srv/perto-state/db/pre-deploy-<sha>.db`. O catálogo original continua reproduzível pelos snapshots oficiais versionados. Backups locais não protegem contra perda do EBS; **não há backup externo agendado**. Antes de mudanças de instância, crie snapshot EBS manualmente e aguarde sua conclusão. A política `Retain` preserva EBS e bucket ao excluir a stack; ela não cria snapshot e não implica backup. Troca de instância com o volume ainda anexado exige parada/desanexação e restauração planejadas; não force atualizações que substituam a EC2.

Para voltar ao código anterior via SSM: leia o diretório da versão desejada em `/opt/perto/releases`, entre nele e use `docker compose --env-file runtime.env up -d --no-build --wait`. Para restaurar um banco, pare a API, salve uma cópia consistente do estado atual, restaure o backup escolhido como `perto_de_voce.db`, mantenha UID/GID 10001 e reinicie. Reimporte o catálogo salvo se necessário. Não execute exclusões de volumes como tentativa de corrigir permissões.

Imagens e releases anteriores ficam disponíveis para rollback. Monitore disco (`df -h`, `docker system df`) e remova apenas versões comprovadamente desnecessárias depois de salvar backup. Não há limpeza destrutiva automática. Ao terminar o teste, confira orçamento/recursos no console do laboratório; encerrar a sessão Academy pode interromper a aplicação.

## Encerrar recursos

Inspecione a stack e seus Outputs; salve o ID do EBS e o nome do bucket antes de excluir. `aws cloudformation delete-stack --stack-name perto-de-voce-academy --profile academy --region us-east-1` encerra a stack após sua decisão explícita. EBS e bucket são retidos, continuam sujeitos a custos/regras do laboratório e precisam de remoção manual **somente após backup e confirmação de que não são mais necessários**. O script não oferece destruição automática. Não deixa ALB/NAT/EIP órfãos porque esses recursos não são criados.

## Verificações reproduzíveis

```powershell
python -m unittest discover -s infra/tests -v
python infra/aws/manage.py package
docker compose config --quiet
# Instalação isolada do validador, sem alterar os locks da aplicação:
python -m venv .infra-venv
.infra-venv/Scripts/python.exe -m pip install cfn-lint
.infra-venv/Scripts/cfn-lint.exe infra/aws/stack.json infra/aws/monitoring.json
```

Evidências locais: [validação da infraestrutura](../docs/infra-validacao.md). Regras/patterns ArchBase da aplicação permanecem preservados; infraestrutura está separada em `infra/`. Nenhuma alteração foi necessária nos contratos ou nas camadas Router → Service → Repository.

## Referências oficiais

- [AMI AL2023 por parâmetro público SSM](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/finding-an-ami-parameter-store.html).
- [CloudFormation DeletionPolicy](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-attribute-deletionpolicy.html).
- [EC2 IMDSv2 obrigatório](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html).
- [Session Manager port forwarding](https://aws.amazon.com/blogs/aws/new-port-forwarding-using-aws-system-manager-sessions-manager/).
- [Instalação do Docker Compose plugin](https://docs.docker.com/compose/install/linux/).
- [Caddy reverse proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy).
