# Plano AWS Academy — aguardando execução

- Perfil local verificado: `default`.
- Conta Academy: `063386412529`; sessão STS assumida via role `voclabs`.
- Região: `us-east-1`.
- Stack: `perto-de-voce-academy`, estado `REVIEW_IN_PROGRESS`.
- Change set: `awscli-cloudformation-package-deploy-1794445349`.
- ARN: `arn:aws:cloudformation:us-east-1:063386412529:changeSet/awscli-cloudformation-package-deploy-1794445349/2fbd8d9f-c7bf-4c29-96a1-a46ff4725e8f`.
- Validação remota: `CREATE_COMPLETE`, execução `AVAILABLE` (ainda não executado).
- AMI AL2023 x86_64 fixada para este plano: `ami-09bf9dfeeb1e9adbc`.
- Profile existente confirmado: `LabInstanceProfile`, associado a `LabRole`.

São 11 adições planejadas: VPC, subnet, internet gateway, ligação do gateway, tabela de rotas, rota padrão, associação da subnet, security group, EC2, EBS persistente e bucket S3. A EC2 é `t3.small`, disco raiz criptografado gp3 de 24 GiB e disco persistente criptografado gp3 de 10 GiB. O security group inicia sem entrada pública; SSH/API não ficam expostos. Não cria IAM, NAT, balanceador, RDS ou ECS.

**Não houve provisionamento nem publicação da aplicação.** CloudFormation criou somente os metadados de revisão da stack e seu change set. Executá-lo poderá consumir os créditos do laboratório (EC2, armazenamento EBS/S3, IPv4 público e transferências conforme uso/regras da conta). Saldo e quota não foram comprovados. A disponibilidade regional de t3.small não garante autorização de lançamento.

Após aprovação do plano, executar exatamente este change set com a sessão Academy ativa:

```powershell
aws cloudformation execute-change-set --change-set-name arn:aws:cloudformation:us-east-1:063386412529:changeSet/awscli-cloudformation-package-deploy-1794445349/2fbd8d9f-c7bf-4c29-96a1-a46ff4725e8f --profile default --region us-east-1
aws cloudformation wait stack-create-complete --stack-name perto-de-voce-academy --profile default --region us-east-1
python infra/aws/manage.py status --profile default --region us-east-1 --account 063386412529
python infra/aws/manage.py release --profile default --region us-east-1 --account 063386412529 --execute
```

Não execute automaticamente esta sequência apenas por ler o documento. Ela registra o próximo passo revisável: a execução depende da aprovação de provisionamento. Depois conferir SSM/Cloud-Init, catálogo e navegador. Acesso inicial via túnel SSM; nenhum domínio foi informado. Se o change set expirar, for removido ou a infraestrutura mudar, gerar e revisar outro plano.

Operação, custos remanescentes de EBS/S3 retidos e encerramento estão em [infra/README.md](../infra/README.md). As credenciais não foram registradas no repositório.
