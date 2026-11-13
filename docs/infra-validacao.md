# Evidências — preparação AWS Academy

## Implementado e verificado

- Dockerfiles Linux da API e frontend construídos com sucesso. API Python 3.14, frontend Node 24 no build e Caddy no runtime.
- Compose validado; API com usuário 10001, filesystem somente leitura, sem porta pública, um worker e sem access log. Caddy sem access log e frontend com endpoint relativo.
- Catálogo oficial validado/importado: 92 unidades. Contêineres removidos e recriados; catálogo permaneceu carregado com as mesmas 92 unidades.
- Navegador Chromium desktop e celular emulado: orientação com negação → CREAS → catálogo filtrado com 32 unidades → detalhes → recarregamento de rota → indicadores com 92 unidades. Requisições permaneceram em localhost:8080/api; sem erros JavaScript.
- 74 testes backend passaram dentro da imagem Linux. O runner usa banco temporário gravável e monta testes/relatório de referência somente para leitura; arquivos de teste não foram incluídos no runtime.
- Seis testes da infraestrutura passaram: pacote reproduzível, exclusão de arquivos locais, detecção de token sintético, conta explícita obrigatória, rejeição de conta divergente, rejeição de HTTP público e ausência de provisionamento sem --execute (os casos estão agrupados em seis testes).
- Avaliação congelada reproduzida no contêiner: 40/40 cenários sintéticos da V2, baseline 26/40. Nenhuma alteração no modelo de orientação ou nos hashes históricos.
- cfn-lint aprovou o template CloudFormation. `bash -n` aprovou bootstrap/release e Caddy aprovou sua configuração. HTTP local não solicita certificado por ser apenas preview via loopback/SSM.
- CLI conectou à conta Academy 063386412529 por role voclabs, em us-east-1. AWS validate-template aprovou o template; iam:GetInstanceProfile confirmou LabInstanceProfile associado a LabRole. Tipo t3.small disponível na região (não é confirmação de quota/saldo/permissão de lançamento).

## Ajuste de portabilidade

A reprodução em Linux expôs conversão implícita CRLF/LF em JSON com hash. O coletor agora grava o formato CRLF revisado explicitamente e os atributos Git preservam os bytes. Scripts Linux usam LF. Catálogo, snapshots e arquivos congelados foram preservados, sem reescrever seus hashes. Antes do próximo commit, reaplicar os atributos com git add --renormalize e revisar o diff, conforme data/README.md.

## Implantação real — 12/11/2026

- CloudFormation principal UPDATE_COMPLETE; monitoramento CREATE_COMPLETE. Amazon Linux 2023, Docker Compose 2.39.4, EBS montado e persistente. Bootstrap executado: pacote awscli-2 e verificação SHA-256 compatível com marcador binário dos checksums.
- ZIP preserva permissões UNIX 0644 e Docker COPY atribui código/dados ao UID 10001. Importação offline de 92 unidades/14 fontes concluída; API e web em execução.
- HTTPS público verificado com cadeia/SAN válidos, TLS 1.3, sem ignorar erros de certificado. Caddy configura SNI padrão para clientes que acessam por IPv4.
- Chromium desktop e celular: orientação → CREAS → 32 unidades → detalhes/reload → indicadores 92. API na mesma origem HTTPS; sem erros JavaScript.
- Sonda systemd publicou ApplicationHealthy=1. Três alarmes CloudWatch OK. Teste controlado ALARM→OK do alarme de CPU registrou ações SNS bem-sucedidas. Assinatura de e-mail PendingConfirmation: entrega ainda não comprovada.
- Seis testes da infraestrutura passaram após ajuste de permissões do pacote; cfn-lint aprovou os dois templates. Caddy validou a configuração pública. App/padrões ArchBase e perfis congelados não foram alterados nesta implantação.

## Limites ainda não comprovados

Não foi simulada perda/restauração do EBS nem comprovada disponibilidade contínua ou custos finais. Não existe backup externo agendado, autoscaling ou alta disponibilidade. Não há teste com cidadãos ou medição de impacto social. O laboratório e suas credenciais têm duração limitada; IP pode mudar. [Runbook e recursos](aws-operacao.md).

## Localização e reprodução

Comandos e operação estão em [infra/README.md](../infra/README.md). Pacotes temporários em .artifacts e estado Docker em .runtime não entram no Git. Arquivos runtime.env e credenciais também são ignorados. Estado remoto/change set deve ser conferido no console antes de executar, para detectar alterações de terceiros ou uma sessão expirada.
