# Operação AWS Academy

## Estado conferido em 12/11/2026

Aplicação: https://184.198.227.186. Conta 063386412529, região us-east-1, perfil CLI local default. Learner Lab deve estar ativo; as credenciais temporárias devem ser atualizadas no perfil local quando expirarem. Nunca registrar chaves ou tokens no projeto.

| Recurso | Identificador |
| --- | --- |
| Stack principal | perto-de-voce-academy |
| Stack de monitoramento | perto-de-voce-monitoring |
| EC2 | i-08f2312eb1dc6f05d |
| EBS persistente | vol-017e6bfdca63527cb |
| Security group | sg-0a1fe00ccc7533915 |
| Bucket privado | perto-de-voce-academy-artifacts-web9ob91eife |
| SNS | perto-de-voce-monitoring-Notifications-2FPBNwvpDSnL |

Release funcional verificado: `142777c4d99e7c44d172961553164e4b0bdae32eb1cbd3fc455df2fdc10feb31`. Diretório `/opt/perto/releases/<sha>`; `/opt/perto/current` aponta para o release ativo. Documentação posterior pode produzir outro hash de pacote sem alterar o código já publicado.

## Acesso e atualizações

```powershell
python infra/aws/manage.py status --profile default --region us-east-1 --account 063386412529
aws ssm start-session --target i-08f2312eb1dc6f05d --profile default --region us-east-1
python infra/aws/manage.py release --profile default --region us-east-1 --account 063386412529 --site 184.198.227.186 --origin https://184.198.227.186 --execute
```

O último comando substitui a aplicação e deve ser executado quando houver uma atualização desejada. Não altera o security group. Para futuras alterações da stack, preservar explicitamente `--public-cidr 0.0.0.0/0`, site e origin no plan/provision; omitir o CIDR fecha o acesso público por padrão.

O IP pode mudar após parar/iniciar o laboratório. Consulte status, atualize site/origin com o novo IP e publique o release correspondente. Atualize também o endereço informado aos avaliadores. Não foi contratado domínio ou IP fixo.

## HTTPS sem domínio

Caddy usa o perfil ACME shortlived da Let's Encrypt para IPv4, em `Caddyfile.public-ip`. `default_sni` permite atender clientes IP sem SNI. Certificados e conta ACME ficam no EBS; renovação é automática enquanto a instância estiver ativa e os desafios alcançáveis por 80/443. Certificado conferido com validação TLS normal: SAN 184.198.227.186, emissor Let's Encrypt YE1, expiração 19/11/2026 15:35:09 UTC. A data é evidência daquele certificado, não prazo fixo do sistema.

HTTP redireciona para HTTPS. Apenas TCP 80/443 são públicos; API usa a mesma origem via proxy, sem porta 8000 externa. Caddy e Uvicorn não geram access logs de consultas.

## Monitoramento e SNS

`infra/aws/monitoring.json` define alarmes de status EC2, CPU média acima de 85% por três períodos de cinco minutos, e ApplicationHealthy menor que 1 por dois períodos de um minuto. Ausência da métrica de aplicação também alarma. Notificações de ALARM e OK apontam para SNS. A assinatura de e-mail precisa ser confirmada pelo destinatário na mensagem enviada pela AWS; estava PendingConfirmation na conferência. Ação SNS bem-sucedida não comprova recebimento de e-mail.

`install_monitor.sh` instala `health_probe.py` e um timer systemd a cada minuto. Verifica API, catálogo carregado, consistência do total/qualidade, orientação com necessidade sintética e frontend com certificado TLS válido. Publica apenas ApplicationHealthy 0/1, dimensionada pelo InstanceId. Não captura tráfego ou conteúdo informado por cidadãos. Requer cloudwatch:PutMetricData no role existente; confirmado nesta sessão.

Na EC2, via SSM:

```bash
systemctl status perto-health.timer
journalctl -u perto-health.service -n 12 --no-pager
cd /opt/perto/current
docker compose --env-file runtime.env ps
mountpoint /srv/perto-state
```

Um teste controlado colocou somente o estado do alarme de CPU em ALARM e depois OK, com motivos explicitamente sintéticos. O histórico registrou ações SNS bem-sucedidas. Não houve carga artificial ou interrupção da aplicação. Os três alarmes estavam OK e a sonda publicou ApplicationHealthy=1.

## Persistência e encerramento

SQLite e certificados ficam em `/srv/perto-state`, com volume exigido pelo Docker. Release faz backup consistente antes da importação; banco executa como UID 10001. Não há alta disponibilidade nem backup externo agendado. Regras de recuperação/rollback e exclusão estão em [infra/README](../infra/README.md). Ao excluir a infraestrutura principal, EBS e bucket são retidos e podem continuar consumindo créditos. Excluir monitoramento também remove alarmes/tópico conforme a política do template. Nenhum encerramento foi executado nesta entrega.
