# AWS Academy — implantação executada

A stack `perto-de-voce-academy` está em UPDATE_COMPLETE e a stack `perto-de-voce-monitoring` em CREATE_COMPLETE. Conferência em 12/11/2026 (Brasil). Conta 063386412529, região us-east-1, perfil local default. O change set inicial de revisão já foi executado; não representa uma ação pendente.

Uma EC2 t3.small com Amazon Linux 2023 (AMI ami-09bf9dfeeb1e9adbc), raiz gp3 criptografada de 24 GiB e EBS persistente criptografado de 10 GiB. Bucket de artefatos privado, criptografado e versionado. Administração SSM com LabInstanceProfile/LabRole existentes; nenhuma role IAM nova.

Após autorização explícita do aluno, somente TCP 80/443 foram abertos para 0.0.0.0/0. SSH, SQLite e porta 8000 não estão expostos. Publicação sem domínio com certificado público para o IPv4: https://184.198.227.186. Não há ALB, NAT, ECS, RDS ou Elastic IP.

CloudWatch possui alarmes de status EC2, CPU e saúde da aplicação. SNS criado e ações verificadas; assinatura de e-mail ainda pendente de confirmação pelo destinatário na última conferência.

Recursos consomem créditos do laboratório. Não foi comprovado saldo disponível nem disponibilidade contínua. EBS e bucket são retidos na exclusão da stack. [Operação e IDs atuais](aws-operacao.md), [evidências](infra-validacao.md) e [infraestrutura](../infra/README.md).
