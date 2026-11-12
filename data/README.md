# Dados oficiais — reprodução e origem

## Conteúdo desta versão
Coleta documental em 11/11/2026: **92 unidades**, sendo 54 CRAS, 32 CREAS e 6 Centros POP. Os números refletem os registros extraídos, não vagas ou atendimentos.

- `raw/`: 14 snapshots JSON institucionais, um por lista regional, e manifesto.
- `processed/catalog.json`: catálogo validado com IDs estáveis, referências e campos desconhecidos como null.
- `processed/manifest.json`: hashes, contagens, campos incompletos e limitações.
- `collect.py`: coleta opcional e reconstrução offline.

Os snapshots são **recortes de campos institucionais**, não cópias integrais do HTML. O coletor processa a página em memória e descarta linhas de responsáveis antes de salvar. Não são retidos nomes de funcionários, prontuários ou dados de beneficiários. O hash `response_sha256` documenta o HTML recebido mas não retido; `sha256` verifica o recorte efetivamente salvo.

## Fontes
Páginas de apresentação: [CRAS](https://prefeitura.sp.gov.br/web/assistencia_social/w/protecao_social_basica/1906), [CREAS](https://prefeitura.sp.gov.br/web/assistencia_social/w/protecao_social_especial/2003) e [Centro POP](https://prefeitura.sp.gov.br/web/assistencia_social/w/protecao_social_especial/161192). Cada uma referencia suas listas regionais. Os endereços consultados estão no manifesto e em cada registro. Foi usado o endereço público alternativo `www2.prefeitura.sp.gov.br` porque o domínio principal retornou 403 na coleta HTTP local. Não há autenticação ou integração com sistemas de prontuários.

São preservados nomes de unidades, endereços, telefones, e-mails institucionais e horários publicados. Removem-se espaços redundantes, normaliza-se Unicode NFC e uma duplicação de dois-pontos no rótulo de endereço. Descrições são resumos editoriais por tipo, baseados nas páginas de apresentação; não representam uma confirmação individual de serviços.

Todos os registros têm endereço, telefone, e-mail e horário na publicação consultada. **92 não têm distrito separado, latitude ou longitude.** Não deduzimos distrito de bairro, de nomes como “Sé” ou do nome da unidade. Não há mapa nem afirmações de acessibilidade. A data `verified_on` representa a conferência documental da extração, sem telefone/visita. A data de coleta não é a data de atualização da página, que não foi presumida.

## Reconstruir offline
Na raiz, depois da instalação das dependências:
```powershell
.\src\backend\.venv\Scripts\python.exe data/collect.py
```
O catálogo deve ser reproduzido byte a byte. Snapshot alterado sem atualização de seu manifesto interrompe a reconstrução. O teste de reprodução usa uma cópia temporária dos dados.

## Atualizar as fontes conscientemente
```powershell
.\src\backend\.venv\Scripts\python.exe data/collect.py --refresh --collected-on AAAA-MM-DD
```
Substitua pela **data real da coleta**. Revisar o diff de snapshots, campos, contagens e fontes antes de importar. O coletor falha se faltar lista regional ou endereço; não publica silenciosamente uma extração parcial. Uma falha de coleta não modifica o banco já carregado. Mudanças no HTML podem exigir adaptação do parser. Não interpretar uma contagem esperada como prova suficiente de qualidade: conferir a correspondência dos registros.

IDs são os primeiros 48 bits de SHA-256 de tipo + nome normalizado; são inteiros representáveis com exatidão no navegador. Fontes usam o mesmo método sobre a URL. A ordem dos registros ou alteração do endereço não muda o ID. Renomear uma unidade muda o identificador e exige revisão. Colisões/duplicatas são recusadas pela validação.

## Importação administrativa
Em `src/backend`:
```powershell
.\.venv\Scripts\python.exe -m app.cli import-catalog --dry-run
.\.venv\Scripts\python.exe -m app.cli import-catalog
```
O importador verifica checksum do catálogo, estrutura, contagem, IDs, duplicatas, URLs, referências, coordenadas e campos. Pacote vazio não substitui o catálogo. A transação substitui unidades/fontes/marcador juntos; reimportar não duplica IDs. Essa é uma importação de snapshot completo, não uma mesclagem incremental. Checksums verificam consistência dos arquivos, não autenticidade criptográfica da Prefeitura.

## Limitações e condições
Não foram feitas visitas, ligações, validação com cidadãos ou confirmação de capacidade/filas. Uma fonte oficial também pode estar desatualizada. Manter os links e a atribuição à Prefeitura; não foi identificada uma licença específica para estas listas, portanto não atribuir a elas automaticamente a licença FIAP ou do código.

## Reprodução entre Windows e Linux

Os JSON revisados usam bytes UTF-8 com CRLF, incluindo o terminador final; os hashes dos manifestos correspondem exatamente a esses bytes. `collect.py` passa a gravar esse formato explicitamente em todos os sistemas, sem alterar snapshots ou hashes já revisados. `.gitattributes` preserva os arquivos com hash no checkout e usa LF explicitamente para scripts shell.

Ao preparar o próximo commit, reveja a normalização dos arquivos já rastreados: `git add --renormalize .` reaplica os atributos ao índice. Isso é necessário porque o Git anterior armazenava versões LF enquanto os hashes foram calculados sobre a cópia CRLF do Windows. Revise também suas outras alterações antes de adicionar tudo; esta etapa não criou commit nem alterou o índice por conta própria. Não recalcule silenciosamente hashes dos históricos congelados para esconder a diferença.
