# Interface editorial e leitura em voz alta

Direção escolhida: editorial sofisticada. Paleta verde/creme e textos existentes preservados. Tipografia Newsreader/Manrope local, composição assimétrica no início, índice de serviços com atalhos reais ao catálogo, cards com hierarquia de identificação/endereço, fichas de detalhe, tabelas e novo painel de qualidade. Não há mapa fictício, dados simulados ou imagens decorativas apresentadas como evidência. As rotas continuam as mesmas.

Comportamento de formulários/estado remoto continua nos hooks de página; controllers TanStack Query usam endpoints centralizados e DTOs de transporte. QualityPanel e SpeechControls são componentes de domínio com contratos próprios, Icon é primitiva neutra e useSpeech é um hook compartilhado. Regras e bundles ArchBase gerenciados não foram alterados.

## Voz com privacidade

“Ouvir orientação” lê título, descrição, justificativas públicas e contagem de unidades do tipo. “Ouvir dados da unidade” lê nome, descrição, endereço/distrito, contatos/horário públicos e lembrete de confirmação. A necessidade digitada, o corpo da consulta e informações pessoais não entram no texto falado. Sem captura de microfone, provedor de voz externo, armazenamento de áudio, persistência de consultas ou analytics.

Apenas vozes da Web Speech API com localService=true e idioma português são elegíveis; preferência pt-BR e, depois, outro português local. Sem suporte ou voz adequada, controle desabilitado com explicação e todo o texto disponível. A lista é atualizada por voiceschanged. Não é promessa de disponibilidade universal: depende do navegador e das vozes instaladas. Consulte https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisVoice/localService.

Leitura inicia só com clique/teclado, nunca automaticamente. Um controle por vez pode reproduzir; iniciar outro cancela o anterior. Parar leitura, editar/substituir o resultado, remover a voz disponível ou sair da página cancela a leitura. Erros são anunciados em aria-live e mantêm a opção de tentar novamente. Fontes tipográficas são locais e suas licenças ficam em src/frontend/public/fonts.

## Evidências e limites

Testes usam um simulador determinístico de síntese para conferir seleção de voz, conteúdo exato, exclusão do marcador privado de teste, erro, cancelamento e vozes que chegam tardiamente. Isso valida integração/privacidade, não qualidade acústica da voz em todos os dispositivos. Não se treinou uma rede neural de áudio e não se implementou reconhecimento de fala.

Teclado, foco, fontes locais, ausência de transbordamento global e movimento reduzido foram conferidos em Chromium desktop e Pixel 7 emulado. Tabelas largas têm rolagem horizontal em região identificada e focável. Não constitui auditoria completa de acessibilidade nem teste com pessoas com deficiência.
