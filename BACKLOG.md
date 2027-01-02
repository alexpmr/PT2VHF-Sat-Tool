## Próxima versão

- [x] Pedido do operador em 02/01/2027: "9700, desligar entrar em sat automaticamente pois o app faz a correção.
  colocar no modo vfo automaticamente assim que conectar e selecionar o sat" e "ao entrar no modo sat, o tx e rx ficam
  invertidos...". O programa não liga mais o modo satélite do IC-9700 e manda 07 00 (VFO) nas duas bandas ao conectar
  e a cada troca de satélite. Pelo manual CI-V, no modo satélite a MAIN é o downlink e a SUB o uplink (o programa
  usava o contrário, daí a inversão); fora dele o TX sai na MAIN. O programa lê o 16 5A e segue o que está no rádio.
  Sem modo satélite não há full duplex: durante o TX não se ouve a descida.
- [x] Pedido do operador em 02/01/2027: "coloque como colaborador, PY2LGR". Linha "Colaboradores" na aba Sobre (10
  idiomas) e seção Colaboradores em www.pt2vhf.com/sat. Sai no programa na próxima versão.

## v1.11.3 (02/01/2027) — retorno do PY2LGR no IC-9700

Relato do operador: "PY2LGR sugeriu aumentar uma casa decimal pois o ic-9700 mostra uma a mais. Indicou um erro. Ao
mudar de satélite, ele não atualiza a mudança de frequência com dopler ao vivo no rádio." (vídeos com JO-97, AO-27, AO-7)

- [x] **Troca de satélite no IC-9700**: nos vídeos, depois do JO-97 (U/V: MAIN 435 TX, SUB 145 RX) o AO-27 (V/U) não
  chegava ao rádio (continuava em 435,115 / 145,863 CW), e o AO-7 (U/V, como o JO-97) funcionava. MAIN e SUB não
  ficam na mesma faixa: o rádio recusa o 05 (NG) e o Doppler parava. Agora, no NG, o programa troca as faixas de
  MAIN e SUB (07 B0), escolhe a banda de novo e repete a frequência. Teste: tests/test_v1113_ic9700_band_swap.py.
- [x] **Uma casa decimal a mais**: o formato 1 Hz já existia (Configurações → Aparência → Formato de frequência,
  426.252.120 MHz). Ao conectar o IC-9700 por Configurações → Rádio, o programa passa para 1 Hz uma vez
  (config `freq_1hz_auto_done`), sem desfazer se o operador voltar para 10 Hz.
- [x] **Log do PY2LGR (02/01/2027)** confirmou: 11.148 "ICOM recusou o comando 05h (NG)" logo depois de 07 D1 (SUB) com
  437,777 MHz, com a MAIN já em UHF. Ele também confirmou que invertendo as bandas no rádio volta a sincronizar.
- [x] **Porta perdida**: no mesmo log, com o cabo/rádio desligado, "WriteFile failed" a cada passo, sem fim. Agora três
  falhas seguidas da porta desconectam os equipamentos e avisam (o NG do rádio não conta).
- [x] **Fora da faixa** (áudio do PY2LGR): no SO-50 "V FM RX Only" o programa mandava ~149,023 MHz, e o IC-9700 vai até
  148 MHz. Agora a frequência fora das faixas do IC-9700 não é enviada (aviso uma vez por faixa) e a troca MAIN/SUB
  é desfeita se o rádio recusar de novo, para não inverter a cada passo.
- Publicação autorizada pelo operador em 02/01/2027: "quando quiser, pode atualizar..".
- [ ] PY2LGR conferir no rádio a troca U/V ↔ V/U (log CI-V com "07 B0") e o FTX-1.

## v1.11.2 (02/01/2027) — tudo do rádio em Configurações → Rádio

Relato do operador depois da v1.11.1: "no pc, configurações, rádio, ainda só aparece kenwood ts2000"; "ficou confuso
ajustar em 2 lugares. Deixe tudo relacionado a rádio, na aba cat rádio"; "acho que SDR podia ficar ali também..",
"mesmo que só seja rx"; "gere novo pc com estes ajustes."

- [x] Fabricante/Modelo em Configurações → Rádio com Kenwood TS-2000, ICOM IC-9700 e Yaesu FTX-1 (dica e velocidade
  padrão por modelo: 115200 e 38400). Conectar/Testar ali usa o mesmo driver dos equipamentos RX/TX.
- [x] A antiga aba "Equipamentos RX/TX" do painel SDR (outros rádios, RX e TX separados, DDE, receptor RTL-SDR só RX)
  passou para a mesma página. O painel de baixo virou "SDR · Telemetria" (waterfall/recepção e telemetria).
- [x] Configurações salvas continuam valendo (radio_brand/radio_model, rx_device/tx_device, ft817_port/ft817_baud).
- Teste: tests/test_v1112_radio_settings.py. Textos nos 10 idiomas.
- [ ] Teste em hardware pelo PY2LGR (IC-9700 e FTX-1), como na v1.11.1.

## v1.11.1 (02/01/2027) — CAT do IC-9700 e do Yaesu FTX-1, aviso da versão Android

Pedido do operador em 02/01/2027: "versão pc, inclua controle de cat para o ic-9700 e FTX1.. colaboração do PY2LGR
que irá testar". Versão nova pedida no mesmo dia: "para todos, todas as plataformas".

- [x] **IC-9700** com entrada própria na lista de equipamentos (RX e TX): CI-V A2h (ou o endereço escolhido na lista
  ICOM, se for de IC-9700). Mesmo rádio no RX e no TX: SUB = downlink, MAIN = uplink, modo satélite ligado por CI-V
  (16 5A 01) só se a leitura (16 5A) disser que está desligado. A banda (07 D0/D1) é escolhida antes de cada
  frequência (se o operador apertar MAIN/SUB no rádio, o Doppler não cai na banda errada); o modo (06) só vai quando
  muda, por banda, em vez de a cada passo do Doppler (vale para todos os ICOM). Velocidade: a do menu
  CI-V USB Baud Rate (Auto aceita qualquer uma; 115200 recomendado). Com "CI-V USB Echo Back" ligado ou desligado.
- [x] **Yaesu FTX-1 Field/Optima** (`rigs.FTX1`): porta **CAT-1** (Enhanced COM), 8N2, velocidade do menu CAT-1 RATE
  (38400 sugerido), firmware MAIN 1.08 ou mais novo (exigência da Yaesu para o CAT). Mesmo rádio: RX na MAIN
  (FA/MD0), TX na SUB (FT1 + FB/MD1). O SPLIT do rádio (ST) não é usado: no FTX-1 ele deixa a SUB presa em TX e o
  Doppler do uplink para (relato no Hamlib, issue 1972). Não há full duplex: nada é mudado durante o câmbio (TX;).
  Ao conectar, a MAIN sai do modo memória (VM000). Ao desconectar, o TX volta à MAIN (FT0). Sem PTT. O ID devolvido
  pelo rádio vai para o log.
- [x] **Aviso da versão Android ao entrar** (pedido de 02/01/2027: "adicione um popup ao entrar, informando que temos
  uma versão android, com download em www.pt2vhf.com/sat"): cartão dentro da janela logo depois da abertura
  (`show_android_notice`), com o link https://www.pt2vhf.com/sat#android, o botão **Baixar para Android** e
  **Não mostrar de novo** (config `android_notice_hidden`).
- Testes: tests/test_v1111_ic9700_ftx1.py (simuladores do barramento CI-V e do CAT texto; aviso Android). Textos nos 10 idiomas.
- [ ] **Teste em hardware pelo PY2LGR**: IC-9700 (FM SO-50/AO-91 e SSB RS-44/IO-117, conferir modo satélite, SUB/MAIN
  e que o filtro não muda a cada passo) e FTX-1 (conferir o ID no log, FT1/MD1 na SUB, se a SUB aceita FB e MD1 fora do
  TX e se o TX sai na SUB sem ligar o SPLIT). Comandos do FTX-1 conferidos no CAT Operation Reference Manual da
  Yaesu (2507-B): FA/FB, FT, MD0/MD1, VM000, TX e ID0840; ajustar pelo log CI-V/CAT que ele mandar.

## v1.11.0 (30/12/2026) — gravador do SDR com vídeo, elevação e tempo restante, paridade com o Android

Pedidos do operador: 29/12/2026 ("backlog todos": gravador do áudio do SDR com salvar e compartilhar; elevação
corrente e tempo restante da passagem com clareza); 30/12/2026 ("gere para todas as plataformas o backlog e os
recursos que implementamos só em uma, para tudo ficar igual"; vídeo: "grave só o que precisa e não a tela inteira.
Salvando localmente e compartilhando em whatsapp"; "pode gerar nova versão para todas as plataformas").

- [x] **Gravador do SDR** (`sat_tool/sdr_recorder.py`, `recordings.py`, `recordings_dialog.py`): ● Gravar / ■ Parar a
  qualquer momento, com tempo e tamanho; a gravação automática da passagem não interrompe a manual; `<base>.json` com
  satélite, modo, frequência, início, fim e duração. Lista **Gravações…**: tocar, renomear (todos os arquivos),
  apagar, salvar como (WAV/M4A/MP4), abrir pasta, compartilhar áudio (M4A) e vídeo (MP4).
- [x] **Vídeo MP4** (`media_export.py`, `video_frame.py`): waterfall + dados da passagem + áudio do SDR, 960×540 a
  10 quadros/s (~650 kbit/s), pelo FFmpeg do Qt Multimedia (QVideoFrameInput/QAudioBufferInput, Qt ≥ 6.8), sem gravar
  a tela. Tempo do vídeo tirado do áudio (sem dessincronizar). H.264 no Windows (Media Foundation); onde não houver,
  o MP4 sai com outro codec e a janela avisa que o WhatsApp pode não tocar.
- [x] **WhatsApp**: WAV vira M4A (AAC 64 kbit/s mono, ~10× menor, toca na conversa); o arquivo vai para a área de
  transferência como arquivo (Ctrl+V no WhatsApp Desktop/Web) e a pasta abre com ele selecionado. Aviso acima de
  64 MB (limite padrão de vídeo; como documento, até 2 GB).
- [x] **Elevação atual e tempo restante** (`pass_banner.py`): o quadro de visibilidade da TELEMETRIA ORBITAL mostra
  "▲ 34° subindo / Faltam 05:12 para o LOS" (verde > 3 min, âmbar ≤ 3 min, vermelho ≤ 1 min) e, fora da passagem,
  "AOS em … · máx …°"; o painel Web ganhou o mesmo destaque no topo.
- [x] **Paridade com o Android**: log de QSOs (`qso_log.py`, `qso_dialog.py`: ADIF 3.1.4 com PROP_MODE=SAT, SAT_NAME,
  BAND/BAND_RX; envio ao QRZ.com `ACTION=INSERT`); status AMSAT de 24 h por satélite e modo (regra do Android: o modo
  do transmissor escolhido manda) na barra das passagens e numa coluna da previsão; **Relatar à AMSAT** (POST
  `/api/v1/reports.php`, só com o clique); **Esconder satélites não ouvidos (AMSAT)** (só com dado ≤ 6 h; some da
  previsão e não toca alarme); passagem **visível a olho nu** 👁 (Sol < −6° na estação e satélite fora da sombra
  cilíndrica da Terra); passagem sai da lista no LOS (Android 0.6.1).
- Do Android, não levados (não fazem sentido no computador): apontamento por bússola/GPS e realidade aumentada
  (sem sensores nem câmera traseira), serviço em primeiro plano para escutar com a tela apagada (no PC o programa já
  recebe minimizado), atualização pelo Google Play (o Windows tem o OTA do site), "Fechar o SAT?" no botão Voltar e
  nome curto no ícone. Já existiam no Windows: waterfall do transponder inteiro (zoom até a captura toda), SSTV com o
  áudio do SDR, filtro por modo, satélite manual, Em uso (30 d), data da versão, estrelas de qualidade.
- Testes: tests/test_v1110_recorder_banner.py e tests/test_v1110_android_parity.py; autoteste do EXE grava M4A e MP4
  e mostra o codec do vídeo. Traduções nos 10 idiomas (scripts/i18n_v1110.py).
- [ ] Testar no Windows real com o RTL-SDR: gravar uma passagem com vídeo, compartilhar no WhatsApp Desktop (áudio e
  vídeo), conferir que o vídeo toca no celular. Enviar um QSO de teste ao QRZ.com e um relato real à AMSAT.

## v1.10.4 (25/12/2026) — escolher satélites pelo tipo de operação

Pedido do operador em 25/12/2026: "implemente o backlog e publique".

- **Feito:** botão **Modos** (múltipla seleção: FM, SSB, CW, Dados, SSTV, APRS) ao lado da busca da Operação
  (`sat_mode_filter`) e das categorias da aba Satélites (`catalog_mode_filter`). Classificação em
  `profile.operation_modes`/`satellite_operation_modes`, sobre os transmissores ativos do SatNOGS e do satélite manual
  (reaproveita a mesma leitura de `row_modes`; AFSK/BPSK/GMSK viram Dados, não FM). "Marcar os satélites destes modos"
  marca de uma vez o que o filtro mostra. Cache dos modos por satélite, renovado quando chegam frequências novas.
  Teste tests/test_v1104_operation_modes.py.
- Conferido no código (itens antigos do P1 com caixa aberta): o aviso de AOS já usa antecedência configurável com
  padrão de 10 s (`aos_alarm_lead_seconds`, popup de contagem da v1.7.2) e as passagens já têm a coluna Duração.
- [ ] Ver no Windows real o filtro com o cache de frequências já baixado.

## v1.10.3 (25/12/2026) — satélites em uso nos últimos 30 dias e data da versão

> Pedidos do operador (25/12/2026): "em todas as versões, adicione a data da versão entre parênteses, fonte menor, do
> dia em que foi gerada esta versão" e "adicione alguma forma de indicar ou poder filtrar os satélites usáveis por
> radioamadores que foram confirmados em uso nos últimos 30 dias" ("android primeiro. Depois pc"); depois
> "implemente e publique tudo". O Android saiu na 0.8.0 (PR #13 de sattoolandroid).

- [x] Data do build entre parênteses, em fonte menor, ao lado da versão (topo, barra de título, Sobre), PR #53.
- [x] `sat_tool/amsat_activity.py`: lê `https://www.pt2vhf.com/amsat-status.php` (`active30`, `hours_long: 720`) a cada
  1 h, cache `amsat-status.json` com gravação atômica; casa pelo NORAD e, sem NORAD na AMSAT, pelo nome normalizado.
- [x] Filtro **Em uso (30 d)** na Operação e na aba Satélites (salvos na configuração), marca verde e tooltip com o
  último relato; crédito AMSAT na aba Sobre; textos nos 10 idiomas.
- [ ] Ver no Windows real a marca e o filtro com o cache já baixado.

## v1.10.0 (12/12/2026) — privacidade no instalador e preparo da assinatura SignPath

> Pedido do operador (12/12/2026): "Se tiver algo no backlog, pode parar a geração do vídeo, implementar, subir no site
> e fazer o vídeo dessa versão nova." Itens pendentes que dependiam só de código: os da SignPath (PR #47).

- [x] CI da SignPath (PR #47) trazido para a main: etapas puladas sem os segredos; metadados de produto/versão nos EXEs.
- [x] Política de privacidade no instalador, opção de não informar o indicativo e aviso do certificado do RTL-SDR
  (detalhes no item da SignPath em Pendentes).
- [x] Página de privacidade do SAT Tool no site (/privacidade-sat) e changelog da v1.10.0.
- [ ] Testar no Windows real: tela de privacidade e tarefa desmarcada → indicativo fora da lista; OTA 1.9.9→1.10.0.

## v1.9.9 (07/12/2026) — Apoie o projeto (PT2VHF Support)

> Registrado em 02/12/2026 a pedido do operador. Porta para o Sat Tool o módulo publicado no PT2VHF Mesh Analyzer
> v0.7.0 (tag `v0.7.0` de `alexpmr/PT2VHF-Mesh-Analyzer`, `mesh_analyzer/support/` e `docs/support/`), mesmo contrato,
> mesma configuração assinada (`https://www.pt2vhf.com/api/support.json` + `.sig`) e mesma chave pública
> (`key_id c166fd0e203c8a4c`). O programa segue 100% gratuito, sem publicidade, sem assinatura e sem nenhuma diferença
> de funções entre quem contribui e quem não contribui. Não publicar versão sem pedido.

- [x] Tela "Apoie o projeto" (Pix, Buy Me a Coffee, GitHub Sponsors) com botão ♥ no topo e na aba Sobre; nada é
  consultado até o usuário abrir a tela, e a consulta roda em segundo plano.
- [x] Download por HTTPS (cadeia e nome do servidor conferidos, TLS 1.2+, 8 s, sem redirecionamento, sem cookies, sem
  identificador do aparelho; `support.json` até 16 KiB, `.sig` até 1 KiB; User-Agent `PT2VHF-Sat-Tool/<versão>`).
- [x] Assinatura Ed25519 conferida sobre os bytes recebidos antes de ler o JSON; `key_id` na lista embutida e fora da
  lista de revogadas; algoritmo fixo no código. Teste exige lista de confiáveis = só a chave de produção, revogadas vazia.
- [x] JSON estrito (UTF-8 sem BOM, sem chave duplicada, sem float, sem null, profundidade ≤ 6, textos ≤ 512, sem
  caracteres de controle/invisíveis) e esquema fechado (campo desconhecido recusado, datas UTC, CPF/CNPJ, nome ≤ 25,
  cidade ≤ 15, valores, endereços exatos).
- [x] Validade (`expires_at` no futuro, `issued_at` ≤ 4 h à frente, validade ≤ 366 dias) e versão (rollback e mesma
  versão com conteúdo diferente recusados); cache e estado com gravação atômica.
- [x] Falha de rede usa cache de até 24 h revalidado; falha de segurança desabilita, apaga o cache e bloqueia até nova
  validação; sem chave embutida não acessa a rede; nova consulta após 1 h; recuo de 60 s dobrando até 1 h; em qualquer
  falha "Contribuições temporariamente indisponíveis" e o programa segue normal.
- [x] Links só por comparação exata (`https://github.com/sponsors/alexpmr`, `https://buymeacoffee.com/pt2vhf`,
  `https://www.pt2vhf.com`), conferidos de novo ao abrir, no navegador padrão, com o nome do servidor ao lado.
- [x] Pix Copia e Cola e QR Code gerados no aparelho (sem serviço externo), valores em Decimal, sugeridos + R$ 1,00 a
  R$ 10.000,00 + valor livre; código idêntico ao de `mesh_analyzer/support/pix.py` (vetores de `test_support_pix.py`);
  aviso do beneficiário sempre visível; copiar usa o código em memória; chave Pix fora dos logs.
- [x] Textos nos 10 idiomas do programa; dado recebido só como texto puro; nada no painel web (acesso pela rede).
- [x] Testes portados da referência + teste de interface (Qt offscreen) com configuração assinada por chave descartável;
  suíte inteira local verde (499 passaram, 1 pulado já existente).
- [ ] CI do PR verde e abrir a tela no programa **montado** (Windows) com acesso ao site e ver os meios publicados.
- **Feito na branch `claude/project-thread-fpvhgr` (PR em rascunho, 02/12/2026), aguardando o pedido da versão 1.9.9:**
  `sat_tool/support/` (porta do módulo), `sat_tool/support_dialog.py` (tela Qt), botões no topo e na aba Sobre,
  traduções, `docs/support/README.md`, autoteste do binário (Ed25519 + QR) e testes `tests/test_support_*.py`.
  A configuração publicada no site foi validada com a chave embutida (bytes baixados pelo navegador, conferidos pelo
  módulo). Versão do programa **não** foi alterada.
- [ ] Pendência do mantenedor: ler o QR Code no app do banco e conferir o nome do beneficiário.

## Escopo implementado na branch release/v1.3.18 — verificar CI e instalação real

- [x] Botão CAT compacto verde/vermelho/âmbar, relógio UTC menor, topo e cartões RX/TX compactados; telemetria com altura mínima calculada pela fonte.
- [x] Tabela 36 h sem coluna Satélite, com nova coluna Duração e alturas adaptadas; mantém dados NORAD e duplo clique.
- [x] Alarme AOS com antecedência configurável (10 s por padrão), popup não modal, silêncio e arquivo WAV sintético (QtMultimedia com fallback).
- [x] Interface Web de consulta com mapa, frequências, estado CAT, telemetria e passagens: localhost e LAN opt-in com token temporário; sem controles CAT/PTT via HTTP.
- [x] Filtro múltiplo de categorias de satélites, persistente e independente das fontes de download orbital.
- [x] Erro de porta COM tratado com indicação compreensível e log técnico preservado.
- [ ] Testar builds e execução real Windows/Linux/macOS e entrega no site/OTA antes de declarar a release final concluída.
- [x] **P0:** homologar Auto CAT com TS-2000 real por 10 min, com correções sucessivas FA/FB, log, SAT ON e PTT inativo — **homologado pelo operador em 06/11/2026 (v1.5.0, TS-2000 físico): "controle de CAT no TS-2000 funcionando perfeitamente".**

---
# Auditoria do backlog ativo — 05/11/2026 (revisado para v1.3.18)

> **Escopo:** esta seção consolida pendências atuais; o histórico abaixo é preservado. **Registrar não significa implementar.** Não anunciar CAT contínuo como homologado sem teste com TS-2000 real.
>
> **Requisitos substituídos:** o relógio UTC menor e CAT compacto de 05/11 substituem solicitações antigas de elementos grandes no topo. O AOS a 10 s com contagem substitui o alerta simples de 30 s ainda presente no código. Windows 7 está fora da matriz de distribuição atual.

## Sprint ativa — prioridades e aceite

### P0 · Controle CAT contínuo — HOMOLOGADO em 06/11/2026 (v1.5.0)
- [x] Validar com TS-2000 físico por **10 minutos sem reconectar nem clicar**, múltiplas correções Doppler FA/FB e respectivos readbacks com timestamps, dentro/fora da visada, sem PTT. Corrigir starvation, concorrência ou estados inconsistentes quando reproduzidos. Diferenciar porta aberta, leitura CAT validada e Auto CAT efetivamente ativo.
- [x] (v1.7.1) Tratar porta ausente (ex.: COM15 / FileNotFoundError) com mensagem clara "Porta CAT indisponível", orientação sobre cabo/driver/COM e atalho para Configurações; registrar detalhes técnicos em LOGs/CAT. Não confundir falha de conexão com sintonia bloqueada.

### P1 · Responsividade da aba Operação — capturas de 05/11
- [ ] **Topo:** manter título/versão e atualização juntos; trocar indicador CAT largo por **botão compacto CAT** (verde só com comunicação validada, vermelho desconectado/erro, âmbar conectando/degradado), clicável, com tooltip e texto acessível; sincronizar os controles de conexão.
- [ ] **Relógio UTC:** reduzir fonte, altura e largura, sem cortar data/hora; usar fonte tabular. Prevalece sobre pedido antigo de relógio maior.
- [ ] **Frequências:** **agrupar RX/DOWNLINK e TX/UPLINK em um único painel horizontal compacto**, MHz e modos legíveis, sem os dois cartões altos de 108 px; liberar espaço para mapa/passagens.
- [ ] **Resumo do catálogo:** evitar quebra vertical palavra a palavra no cabeçalho ("12.273 satélites no catálogo de múltiplas categorias · CelesTrak OMM/TLE"); mostrar versão curta em uma linha e tooltip/segunda linha para detalhes.
- [ ] **Passagens 36 h:** remover coluna Satélite redundante, acrescentar **Duração = LOS − AOS** entre LOS e Máx °; manter AOS/TCA/LOS locais e Modos; preservar NORAD por dados ocultos de linha e duplo clique; ajustar índices e testes.
- [ ] **Fontes e telemetria:** dimensionar cabeçalhos AOS/TCA/LOS, alturas das linhas, margens e valores orbitais por métricas de fonte/DPI. Não cortar caracteres, esconder dados críticos ou comprimir tabela com altura fixa.
- [ ] **Aceite visual:** capturar 1280×720, 1366×768 e 1920×1080, normal/maximizada, DPI 100/125/150/200%, idiomas disponíveis, nomes longos como RS-44 & BREEZE-KM R/B, zero/uma/muitas passagens, teclado/mouse e CAT.
- [ ] **Controles redundantes:** revisar indicador CAT superior e botão inferior Conectar; manter uma fonte de estado e acesso claro às Configurações sem perder recursos.

### P1 · Aviso AOS 10 s — não entregue na v1.3.17
- [ ] Código atual ainda usa selected_aos_alarm(...,30), opção "Avisar 30 segundos" e QMessageBox com QApplication.beep(). Substituir por popup **não modal** e contagem 10→0 atualizada a cada segundo, bip por segundo e som diferente no AOS; silenciar/testar som, antecedência configurável (padrão 10 s), áudio confiável em Windows/Linux/macOS, sem roubar foco nem comandar CAT/PTT.
- [ ] Testar satélite/estação/taxa de elevação trocados, relógio atrasado, janela minimizada, retomada e um disparo por passagem.

### P1/P2 · Pendências anteriores mantidas
- [ ] Homologar Auto CAT e trajetória futura 2 h conforme persistência, sem reabilitar preferência explicitamente desativada; confirmar disponibilidade dos sete satélites padrão e suas efemérides.
- [ ] Implementar e testar filtro múltiplo de categorias na aba Satélites e responsividade das Configurações.
- [ ] Exportar LOGs/CAT completos (histórico e rotações), preservando dados sensíveis e evidências diagnósticas.
- [ ] Avaliar isoladamente, com critérios de segurança e rádio real, bloqueio de escritas CAT durante TX, orientação invertida MAIN/SUB e ISS mesma banda/SPLIT.

### Critério de liberação
- [ ] Não encerrar sem teste/evidência por sistema, versão e hardware quando aplicável. CI verde, distribuição e OTA não substituem homologação CAT em rádio físico.

---

## v1.4.0 — SDR, waterfall, FT-817/rigctld e telemetria (05/11/2026)

- [x] RTL-SDR embutido para RX: detecção, Doppler digital em tempo real, FM/USB/LSB/CW, áudio, gravação AOS→LOS.
- [x] Waterfall no painel acoplável com zoom, marcas e clique para sintonizar.
- [x] FT-817/818/857/897 (split A/B, sem PTT) e Hamlib rigctld; RX e TX em equipamentos separados.
- [x] Telemetria por pipeline: AFSK 1200 interno, SoundModem/KISS, satnogs-decoders, CSV, SatNOGS (SiDS).
- [x] Ideias do SatDump incorporadas: pipelines e gravação agendada. Futuro: imagens meteorológicas, IQ offline, SoapySDR.
- [ ] Homologar com RTL-SDR, FT-817 e SoundModem reais.

## v1.5.0 — RTL-SDR plug and play, CAT automático e passagens com qualidade (06/11/2026)

- [x] P0 RTL-SDR não reconhecido: buffers ctypes corretos; S/N com falha não descarta o dongle; Zadig só em erro de driver.
- [x] Diagnóstico e preparação: Windows (PnP + libwdi wdi-simple embarcado, interface 0, um UAC, tarefa no instalador); Linux (udev + blacklist via pkexec).
- [x] CAT autodetectado: varredura de portas/velocidades (TS-2000 ID019; FT-817 com validação dupla), cancelável, sem PTT.
- [x] Qualidade da passagem em estrelas (quality.py) com tooltip e ordenação; janela configurável (6 h–7 dias).
- [x] Popup do satélite (mapa, seletor, catálogo) com cache offline; popup de boas-vindas com convite e botão Fechar.
- [ ] Validar com RTL-SDR real (inclusive V4) no Windows 10/11 e Ubuntu; FT-817 real na varredura. (TS-2000: CAT homologado em 06/11/2026.)

## v1.6.0 — OTA corrigido, display LCD, passagens e SDR (06/11/2026)

- [x] **P0 OTA não conclui:** app encerra o mapa (QtWebEngine) e sai com `os._exit`; `apply-update.ps1` espera a árvore de processos e encerra só `QtWebEngineProcess.exe` da pasta do Sat Tool; Setup `/SILENT /SP- /CLOSEAPPLICATIONS /LOG` com `/DIR=`; `AppMutex` + `CloseApplicationsFilter`; resultado exibido no próximo início; relançamento sempre.
- [x] Contagem OTA: um único GET por atualização via `/downloads/sat-tool/` → `download.php` (+1); testes no app.
- [x] Passagens: AOS "Hoje/Amanhã/DD/MM/AA HH:MM", TCA/LOS só horário com "(+1)", tooltips local/UTC; larguras distribuídas; só estrelas cheias amarelas.
- [x] Clique direito: avisos 30 min / 30 s / ambos / remover, qualquer satélite, sino na linha, salvos no settings.json, removidos após LOS.
- [x] Display LCD âmbar de matriz de pontos (temas âmbar/verde/azul) no lugar dos cartões; parâmetros CAT (S-meter, potência, SWR, PRE/ATT, NB/NR, TX); tecla A/B (MAIN↔SUB, SA P3 com readback); modo Somente RX (CAT com SAT ON/OFF ou SDR).
- [x] Mapa: trajetória passada visível (padrão "Ambos" com migração única), linhas com passo de 30 s e corte na linha de data.
- [x] Layout: divisor Passagens/Telemetria persistente; altura/flutuação do painel SDR lembradas; aba Operação rola em telas baixas.
- [x] SDR não religa sozinho após desligar; botões "Painel SDR" e "Receptor: LIGADO/DESLIGADO".
- [x] SDR: squelch por qualidade (FM ruído / SSB-CW SNR) com histerese; áudio contínuo (jitter buffer, decodificação em thread); filtro, velocidade, média, altura e arrasto de filtro no waterfall.
- [x] Telemetria e waterfall destacáveis; APRS decodificado (posição/Maidenhead/distância, mensagem, status, telemetria, clima, Mic-E), detalhe, filtros, exportação JSON, estações no mapa.
- [ ] Homologar em campo: OTA 1.5.0→1.6.0 no Windows (Setup e Portátil), RTL-SDR real, A/B e Somente RX no TS-2000 físico.

## v1.7.0 — modelos de display, rotor G-5400B e OTA automático (06/11/2026)

- [x] Display LCD: pontos em grade inteira de pixels (imagem no tamanho físico da tela), layout TS-2000 (MAIN | SUB), mockup aprovado.
- [x] Tecla A/B: SA P3 com releitura por até ~2 s, mensagem visível quando o rádio não aceita, orientação lida do rádio adotada (troca no painel).
- [x] Fonte do display Normal (padrão) / Negrito; modelos matriz, LED 7 seg., LCD 7 seg., Digital e Clássico em Configurações → Apresentação, com prévia.
- [x] Tempo restante da passagem no display (LOS m:ss, pisca nos 30 s finais; AOS fora da passagem).
- [x] Configurações em abas Apresentação / Estação / Rádio / Rotor / Geral (`open_settings`).
- [x] Detalhes de CAT ocultos por padrão (Detalhes CAT ▸, escolha salva).
- [x] Velocidade radial em km/h (tooltip em m/s; Doppler inalterado).
- [x] Tabela de passagens sem rolagem horizontal; largura mínima = soma das colunas; mapa cede largura.
- [x] Rotor GS-232 (G-5400B + ERC-M pela USB): autodetecção só leitura, perfis, flip, pré-posicionamento, estacionar, PARAR, watchdog, parada ao fechar.
- [x] OTA automático sem perguntar (padrão ligado; adia em operação; nova tentativa em 6 h após falha).
- [x] **Homologado pelo operador em 07/11/2026 (v1.7.0):** "Display ficou perfeito. CAT operacional. Bloco de passagens OK.
  Telemetria orbital em km/h, ok." — display (layout TS-2000/modelos), CAT com o TS-2000, tabela de passagens sem
  rolagem lateral e velocidade radial em km/h aprovados em uso real.
- [x] **Tecla A/B (MAIN↔SUB) homologada pelo operador em 07/11/2026 (v1.7.0):** "Tecla A/B no rádio, troca certo no app"
  — a troca feita no TS-2000 é refletida corretamente no display e no Auto CAT.
- [ ] Rotor G-5400B + ERC-M real (calibração, flip, PARAR): **aguardando cabo** DB15 (ERC-M) ↔ DIN 8 pinos (G-5400B);
  interface já reconhecida como porta serial USB.
- [x] **OTA 1.6.0→1.7.0 no Windows NÃO concluiu (retorno do operador em 07/11/2026) — corrigido na v1.7.1, falta teste real:** "não funcionou redondo, tive que
  baixar e rodar. Acho que tem relação com o final, do driver RTL". Instalação manual da v1.7.0 funcionou.
  Investigar na próxima versão:
  - coletar `%TEMP%\PT2VHF-Sat-Tool-setup.log` (log do Inno com `/LOG`) e o resultado da tentativa;
  - etapa final do driver RTL-SDR (`wdi-simple.exe`, tarefa `rtlsdr` com `Check: not WizardSilent`, UAC/admin com
    `PrivilegesRequired=lowest`, espera de até 60 s `-o 60000`): confirmar que nunca roda nem trava em atualização
    silenciosa; se o operador marcou a tarefa antes, o Inno lembra a escolha — garantir que o OTA a ignore
    (ex.: parâmetro `/TASKS=` sem `rtlsdr` ou `/MERGETASKS="!rtlsdr"`) e que o driver só seja instalado pelo
    botão do painel SDR quando faltar;
  - registrar no app o motivo exato (código de saída, última etapa do log) e oferecer o link de download manual;
  - teste de atualização real 1.7.0→1.7.x com e sem RTL-SDR conectado e com a tarefa do driver marcada antes.

## v1.7.2 — rotor automático, contagens no display e nova abertura (12/11/2026)

- [x] Gauges de direção (0–360°) e elevação (0–90°) do rotor em tempo real, real × alvo.
- [x] Botão ROTOR no topo (liga/desliga o controlador); "Painel SDR" → "SDR".
- [x] Rastreamento automático com o rotor conectado e o satélite acima do horizonte; botão RASTREANDO/PARADO.
- [x] Contagem LOS/AOS em segmentos no display; ícone <> troca MAIN e SUB.
- [x] Janela de AOS só com contagem regressiva, fechando sozinha.
- [x] Abertura com o banner "Powered by www.PT2VHF.com" (7 ferramentas), 10 s com contagem e fechamento automático.
- [x] Binários com a versão no nome (EXE instalado, portátil, Linux e macOS); instalador remove EXEs antigos.
- [x] Correções: rotor aparecia DESCONECTADO conectado; tecla RX ONLY não indicava o estado.
- [x] Leitura AZ 140° EL 175° do controlador (interpretada como flip → 320°/5°): **direção correta, confirmado pelo operador em 02/12/2026**.
- Detalhes de cada item em "Pendentes" (marcados **Feito (1.7.2)**).

## v1.7.1 — estilos de rádio, rotores, aparência, idiomas e acesso pela rede (11/11/2026)

- [x] **OTA:** `apply-update.ps1` roda o Setup com `/MERGETASKS="!rtlsdr"` e `/OTA` (o driver RTL-SDR nunca roda em
  atualização), nova tentativa em código 1/5, erro com o significado do código e as últimas linhas do log, link de
  download manual no aviso. Falta o teste real 1.7.0→1.7.1 no Windows (com e sem RTL-SDR, tarefa marcada antes).
- [x] **Porta COM** ocupada/ausente/sem permissão com título e orientação claros, atalho para Configurações; detalhe no log.
- [x] **Configurações com campos do tamanho do conteúdo** (`form_sizing.fit_settings`): menus pela opção mais longa,
  indicativo 12, lat/lon 12, locator 10 (com `maxLength`), grades alinhadas com sobra à direita.
- [x] **Display:** teclas TIPO (F6) e LUZ (F7), 6 cores (âmbar, verde, azul, branco, vermelho, laranja), menu do clique
  direito, **display destacável** (F8 / duplo clique) com tela cheia (F11), sempre visível, sem bordas, monitor e
  posição lembrados (volta ao principal se o monitor sumir).
- [x] **Estilos de rádios reais** (sem logotipos, só o nome do estilo na lista): IC-706MKIIG (verde/âmbar, teclas soft
  F-1, band scope), IC-7100 (matriz branca, barra de status invertida, abas), FT-897/857 (backlight colorido, linha
  A/B/C/F), IC-910H (MAIN em cima/SUB embaixo, medidor por banda), FT-991A e IC-9700 (TFT com escopo e waterfall).
  Escopo com a FFT real do RTL-SDR (sem segundo fluxo de IQ), marcador do canal, span do painel SDR, clique
  sintoniza, "SDR DESLIGADO" sem receptor; LUZ restrita às cores de cada estilo.
- [x] **Configurações → Rotores** (conexão, limites e calibração do norte, ajustes de rastreamento, ajuste manual e
  teste curto, log) e **faixa ROTOR** abaixo do display: bússola real × alvo com arco de EL, AZ/EL, chips de estado,
  Rastrear/Estacionar/PARAR/Configurar…, seletor do rotor ativo, Esc/F12 = PARAR; linha verde da antena no mapa.
- [x] **Aba Aparência** (absorve Apresentação): temas escuro, claro, alto contraste e noturno vermelho; destaque,
  brilho, contraste, saturação, fonte; checagem WCAG; display e mapa acompanham o brilho; restaurar padrão.
- [x] **Idioma no topo** com bandeira e nome nativo, 10 idiomas (pt-BR, en, es, fr, de, it, ja, pl, nl, zh-Hans),
  catálogo em `sat_tool/locales/`, troca na hora, padrão = idioma do sistema; teste de cobertura das strings visíveis.
- [x] **Acesso pela rede** como no APRS Client (ver item em Pendentes).
- [x] **Bug:** painel SDR fechado voltava sozinho (ver item em Pendentes).
- [x] **Rotor em tempo real com 2 gauges** (direção 0–360° e elevação 0–90°, real × alvo; ver item em Pendentes).
- [ ] Homologar em campo: OTA 1.7.0→1.7.1, rotor G-5400B/ERC-M real (calibração, flip, PARAR), display destacado com
  2 monitores e DPI diferentes, RTL-SDR real no escopo do display, acesso de celular/notebook pela LAN e regra de
  firewall no Windows, fontes CJK no Windows/macOS.

## v1.9.6 — LUČA-1 marcado por padrão (22/11/2026)

- LUČA-1 (RS90S, NORAD 67287) nos satélites padrão e somado uma vez às seleções existentes.
- Continuam pendentes por depender do operador: homologação em campo (docs/homologacao-campo.md), inclusive o
  rotor pelo rotctld (1.9.5) e os CAT ICOM/Yaesu (1.9.4).

## v1.9.4 — CAT ICOM/Yaesu para satélite, ícone ROTOR e LUČA-1 (22/11/2026)

- CAT ICOM MAIN/SUB (IC-9700/910/9100/820/821/970), Yaesu FT-847 (modo SAT) e Yaesu CAT texto (FT-991/991A…).
- Ícone ROTOR abre/esconde o bloco; ATIVAR/DESATIVAR CONTROLE dentro do bloco.
- TLE Alpha-5: a fonte R4UAB (com o LUČA-1) não cai mais inteira.
- OTA: teste do CI com o programa real, atualizador encerra app travado, aviso na abertura seguinte.
- Continuam pendentes por depender do operador: log do OTA se repetir, fotos para
  novos estilos de display e homologação em campo (docs/homologacao-campo.md).

## v1.9.2 — modos do rotor, moldura de rádio e configurações salvas (19/11/2026)

- Rotor AUTOMÁTICO / MANUAL / DESLIGADO com setas manuais junto dos gauges (detalhes no item em Pendentes).
- Moldura de rádio realista com etiqueta do operador (item "Display com moldura…").
- **Correção encontrada ao fazer a versão:** configurações do rotor (porta, perfil, limites, estacionamento…), do tema
  (Configurações → Aparência), do display destacado (monitor, posição, tela cheia) e do painel SDR oculto eram
  descartadas ao reabrir o programa, porque o carregador só aceitava chaves conhecidas. Agora ficam salvas
  (tests/test_v192_rotor_modes.py::test_newer_settings_survive_reopening).
- Continuam pendentes por depender do operador: mais estilos de rádio (FT-847, IC-705, TS-790, FT-817/818: fotos de
  referência e mockup), "SAT Tool fechando do nada" (aguardando o log), LUČA-1 (confirmar no programa) e os testes
  com equipamento real (ERC-M sem cabo, ICOM/Kenwood, WiSpDDE, 2 monitores).

## Pendentes

- [x] **Gravador do áudio do SDR, com salvar e compartilhar** — **feito na 1.11.0** (pedido do operador em 29/12/2026: "um gravador para
  gravar o áudio do SDR e permitir salvar e compartilhar"; registrado no backlog do Windows e do Android).
  - Já existe: o painel SDR tem o áudio do RTL-SDR embutido e a opção "Gravar passagens automaticamente (AOS→LOS, WAV)",
    com IQ do canal opcional (`sdr_record`, `sdr_record_iq`; `PassRecorder` em `sat_tool/sdr.py`, WAV 48 kHz mono em
    `<pasta de configuração>/gravacoes`). Não há botão para gravar na hora, nem lista das gravações.
  - Falta: botão Gravar/Parar manual no painel SDR (a qualquer momento, não só na passagem), indicação de gravando com
    tempo e tamanho; lista das gravações com tocar, renomear, apagar, "Salvar como…" (escolher pasta) e
    compartilhar (abrir a pasta com o arquivo selecionado e copiar o arquivo para a área de transferência, para colar
    em e-mail/WhatsApp Web/Discord); opção de salvar em MP3/OGG menor além do WAV. Textos nos 10 idiomas.
- [x] **Elevação atual e tempo restante da passagem bem claros** — **feito na 1.11.0** (pedido do operador em 29/12/2026: "informar com
  clareza qual a elevação corrente e quanto tempo restante da passagem"; registrado no Windows e no Android).
  - Hoje: a elevação atual aparece na linha "Elevação" do quadro TELEMETRIA ORBITAL e como etiqueta "EL +34°" no
    display LCD; a contagem para o LOS aparece no display (e em "LOS em …" no texto acessível); a linha
    "AOS · TCA · LOS · Elevação máxima" mostra horários e a elevação **máxima**, não a atual.
  - Falta: durante a passagem, um destaque grande e único com a elevação atual (subindo/descendo) e "Faltam mm:ss para
    o LOS", visível sem procurar no display ou na telemetria (cor pelo tempo que resta); o mesmo no painel Web.

- **Escolher satélites pelo tipo de operação (FM, SSB, CW etc.)** (registrado em 13/12/2026, pedido do operador:
  "escolher satélite com base no seu tipo de operação, como FM, SSB, CW, etc..."; só registrar, implementar na próxima
  versão pedida)
  - [x] Filtro por modo na aba Satélites (e na escolha da tela principal): FM, SSB (USB/LSB, transponder linear), CW,
    dados (AFSK/BPSK/FSK/GMSK), SSTV, APRS, com múltipla seleção, usando os transmissores do SatNOGS e os do satélite manual.
  - [x] "Marcar todos deste modo" para montar a lista de rastreio de uma vez; respeitar a escolha salva.
  - [x] Hoje já existe a sugestão automática por `radio_modes`/`radio_bands` (Configurações → Rádio) via
    `choose_satellites`/`capability`; reaproveitar essa classificação em vez de criar outra.
  - **Feito (1.10.4)**, ver a seção v1.10.4 no topo.

- **Entrada manual de satélite (nome, TLE, tudo manual)** (registrado em 12/12/2026, pedido do operador: "Faz uma
  entrada manual de satélite, entra com o nome, TLE Tudo manual pra um satélite. Isso é útil quando o satélite é muito
  novo (lançamento recente)"; só registrar, implementar na próxima versão pedida)
  - [x] Tela para cadastrar um satélite à mão: nome, NORAD (opcional ou provisório) e as duas linhas do TLE coladas,
    com validação (formato, checksum, época) e prévia da próxima passagem.
  - [x] Frequências e modos manuais (subida/descida, modo, CTCSS) para o Doppler/CAT, sem depender do SatNOGS.
  - [x] Satélite manual aparece marcado na lista e nas passagens, salvo nas configurações; editar e apagar; aviso quando
    a época do TLE estiver velha. Se depois a CelesTrak/SatNOGS passarem a ter o mesmo NORAD, oferecer trocar pelo oficial.
  - **Feito (1.10.1)** (pedido do operador em 12/12/2026: "implemente o backlog, suba no site e gere o vídeo"): botão
    "Satélite manual…" na aba Satélites (`sat_tool/manual_sat_dialog.py`); `sat_tool/manual_sats.py` confere o TLE
    (2/3 linhas, 69 caracteres, checksum, mesmo catálogo, Alpha-5) e guarda em `manual_satellites.json`; categoria
    `manual` aparece com qualquer filtro; frequências viram transmissor no formato do SatNOGS em `load_transmitters`
    (vem primeiro); ao salvar, o NORAD é marcado na seleção. A troca pelo oficial é automática: TLE oficial com época
    mais nova vence e o nome manual vira apelido de busca. A "prévia da próxima passagem" ficou como resumo da órbita
    (época, idade, inclinação, período). Teste tests/test_v1101_manual_satellite.py.

- **OTA falhava com "código 1" quando havia mais de uma cópia aberta** (relato do operador em 14/12/2026, OTA
  1.9.8 → 1.9.9: "Instalador terminou com codigo 1 (o instalador nao iniciou; o programa pode ainda estar aberto)",
  log do Inno "Defaulting to Cancel for suppressed message box ... is currently running" e "Got EAbort exception").
  - [x] Causa: até a 1.9.8 dava para abrir várias cópias; cada cópia fez OTA e abriu o seu atualizador (o log mostra
    dois PIDs em cada rodada), que espera só o próprio PID. A cópia que sobrava segurava o AppMutex e o Setup em
    /SILENT /SUPPRESSMSGBOXES respondia Cancelar. Cada falha reabria duas cópias antigas, que tentavam de novo.
  - **Feito (1.10.2)**: `InitializeSetup` do `installer/setup.iss` (roda antes da checagem do AppMutex), só no OTA:
    se o AppMutex continuar presente após 15 s, fecha as cópias `PT2VHF-Sat-Tool*` (nunca `*Setup*`) com
    CloseMainWindow e, após 20 s, à força. Vale também para o OTA a partir das versões antigas. `apply-update.ps1`:
    mutex `PT2VHF_Sat_Tool_Updater`, um atualizador por vez (o segundo sai sem instalar nem reabrir). O CI mostrou que
    um segundo Setup simultâneo nem inicia (mesmo /LOG aberto pelo primeiro) e termina com código 1.
    CI: passo "OTA com outra cópia aberta e dois atualizadores ao mesmo tempo"; teste tests/test_v1102_ota_multiple_copies.py.
- **Tela Apoie o projeto igual à do APRS Client** (pedido do operador em 25/12/2026: "aproveite a parte de doação do
  app de aprs e use igual, mostrando o qrcode em cima e o coffee embaixo").
  - **Feito (1.10.2)**: `sat_tool/support_dialog.py` refeito no layout do APRS Client v2.0.10: imagem fixa do Pix
    (marca + QR Code + chave, `sat_tool/support_pix_image.py`, mesmo PNG do APRS) com o beneficiário esperado e o
    aviso; embaixo, "Outras formas de contribuir" com Buy Me a Coffee e GitHub Sponsors. Saíram os valores sugeridos,
    o Pix Copia e Cola gerado e o salvar QR. Traduções dos textos novos vindas do APRS Client.

- **Assinatura dos binários Windows pela SignPath Foundation (plano OSS gratuito)** (registrado em 07/12/2026; pedido do
  operador: "assinar os binários Windows deste projeto com o plano gratuito da SignPath Foundation, como fiz no APRS Client")
  - [x] CI preparado: etapas de assinatura no `windows.yml` (EXE do programa e Portátil antes do Inno Setup; depois o
    Setup), puladas sem os segredos `SIGNPATH_API_TOKEN`/`SIGNPATH_ORGANIZATION_ID` e em pull request; metadados de
    produto/versão nos EXEs (`scripts/make_version_info.py`, `VersionInfo*` no `setup.iss`); configuração de artefato em
    `.signpath/artifact-configuration.xml`; testes em `tests/test_signpath_ci.py`.
  - [x] "Code signing policy" no README e na página /sat do site (PR no PT2VHF-Site).
  - [x] Privacidade (condição "Respect user privacy"): o indicativo vai para www.pt2vhf.com (`update.php?call=`) **ligado
    por padrão** e a consulta de versão a cada 15 min também. A SignPath exige a) política de privacidade publicada,
    b) mostrada durante a instalação (ex.: `InfoBeforeFile` no Inno Setup) e c) opção no instalador para desligar
    (ex.: tarefa "Informar meu indicativo à lista de usuários" que grava `share_callsign`). Hoje só há a opção em Configurações.
  - [x] Página de política de privacidade do SAT Tool no site (a `privacidade.html` atual é só do APRS Client).
  - [x] Driver RTL-SDR: o `wdi-simple --stealth-cert` instala um certificado autoassinado no repositório confiável do
    Windows; deixar isso explícito na tarefa do instalador (condição "Announce system changes").
  - **Feito (1.10.0):** `InfoBeforeFile=privacidade.txt` (pt/en) no instalador; tarefa "Privacidade: Informar meu
    indicativo à lista de usuários" (`sharecallsign`, marcada) grava `installer-choices.json` ao lado do EXE só em
    instalação manual (o OTA não grava); `config.py` aplica `share_callsign` uma vez por instalação (id novo a cada
    Setup) e depois vale Configurações → Geral; a tarefa do RTL-SDR diz que instala um certificado autoassinado nos
    certificados confiáveis do Windows; página www.pt2vhf.com/privacidade-sat e link na política de assinatura do /sat.
    Teste tests/test_v1100_privacy_installer.py.
  - [ ] MFA no GitHub e na SignPath para todos da equipe.
  - [ ] Enviar signpath.org/apply (depois do merge do PR do site) e, aprovado, configurar app.signpath.io e os segredos.
  - [ ] Primeira versão assinada: aprovar os dois pedidos de assinatura por release (EXEs e depois Setup) em app.signpath.io.

- **Versão 1.9.9 gerada em 07/12/2026** (pedido do operador: "Gerar 1.9.9 agora"): SO-131 padrão, uma cópia só, tela
  Apoie o projeto (PR #45), UHF a partir de 400 MHz, Windows 7 aposentado, Graphify (PR #44). Pendências de campo
  continuam no roteiro docs/homologacao-campo.md.

- **SO-131 / UNNE-1B / HADES-E2 marcado por padrão** (registrado em 07/12/2026, pedido do operador: "Adicione este
  satélite habilitado por default"; imagem da AMSAT-EA com o repetidor FM)
  - Satélite da AMSAT-EA lançado em 01/10/2026, NORAD **101101** (seis dígitos, 2026-227CP), na CelesTrak como
    "UNNE-1B (HADES-E2)". Repetidor FM sem CTCSS: subida 145,925 MHz, descida 436,888 MHz (memórias Doppler de RX
    436,898/893/888/883/878). O SatNOGS já publica os transmissores (FM voz, AFSK 1200, CW e BPSK 200 em 436,888).
  - Causa de não aparecer marcado: a v1.9.7 procurava o nome exato "HADES-E2", mas o catálogo traz
    "UNNE-1B (HADES-E2)".
  - **Feito (1.9.9):** NORAD 101101 em DEFAULT_SATELLITES
    (`SO131_NORAD`), seleções existentes ganham o SO-131 uma única vez (desmarcar depois é respeitado; a marcação pelo
    nome HADES-E2 fica dada como aplicada), apelidos SO-131/UNNE-1B/HADES-E2 na busca e FM nos candidatos. Teste
    tests/test_so131_default.py.
- **Respostas do operador às perguntas da análise Reversa** (registrado em 02/12/2026; só registrar, implementar na
  próxima versão pedida)
  - [x] Rotor AZ 140° EL 175°: o flip para 320° / 5° estava na **direção correta**. Nada a mudar no `rotor.py`; marcar
    como confirmado o item pendente da v1.7.2.
  - [x] Faixa UHF: a banda de 70 cm começa em **400 MHz**. Alinhar `profile.freq_band` (hoje 430–450 MHz) e
    `transponder.BANDS` (hoje 420–450 MHz) para 400–450 MHz, com teste (ex.: downlink em 401/437 MHz cai em UHF).
  - [x] **Bloquear a segunda cópia do programa:** ao abrir de novo, não iniciar outra instância e trazer a janela já
    aberta para a frente (hoje `app.py: main` cria o mutex mas não impede). Evita disputa de portas seriais, SDR e da
    porta 8094 do painel web. Cuidar do OTA: o atualizador precisa conseguir abrir a versão nova depois que a antiga
    fechar.
  - [x] **Aposentar o Windows 7:** distribuir só Windows 10/11 x64. Remover o ramo Win7-x86/PySide2 (código,
    `requirements-win7.txt`, instalador, scripts de build, README e textos) sem afetar Linux/macOS.
  - **Feito (1.9.9):** UHF 400–450 MHz em `profile.freq_band` e `transponder.BANDS`; uma cópia só por
    `sat_tool/single_instance.py` (canal local QLocalServer por usuário: a segunda cópia avisa a primeira, que volta
    para a frente, e sai; a cópia antiga larga o canal ao sair do laço de eventos, antes do OTA abrir a nova; o
    fallback de 15 s do atualizador continua); Windows 7 fora do código (PySide2 removido de qt_compat e dos módulos),
    `requirements-win7.txt`, instalador (AppId legado), workflow, Gerar-Instalador, README e Sobre. Testes
    tests/test_v199_single_instance_uhf.py.

- **Achados da análise Reversa (27/11/2026)** (registrado em 27/11/2026; operador pediu "gere nova versão completa"
  após rodar o /reversa; specs em `_reversa_sdd/`, detalhes em `_reversa_sdd/gaps.md`)
  - [x] A1 · SDR: o gravador é pego sob o lock mas escrito fora dele em `SdrReceiver._process`; parar a gravação no meio
    de um `write()` pode derrubar a thread de recepção (o SDR para depois de gravar uma passagem).
  - [x] A2 · FT-817/818: se a leitura inicial falha em `FT817.connect`, a porta fica aberta e a próxima tentativa acusa
    "porta em uso".
  - [x] A3 · rigctld: falha na leitura inicial deixa o socket aberto; timeout no meio de uma resposta deixa bytes no
    buffer e as respostas seguintes saem defasadas.
  - [x] A4 · `settings.json` com JSON quebrado impede o programa de abrir: abrir com os padrões e guardar uma cópia do
    arquivo ruim.
  - [x] A5 · Painel web em modo só localhost não confere o cabeçalho `Host` (DNS rebinding poderia ler `/api/status`;
    controles continuam com PIN).
  - [x] A6 · User-Agent do catálogo fixo em `PT2VHF-Sat-Tool/1.3.0`: usar a versão real.
  - [x] A7 · Telemetria sem rede tenta o SatNOGS a cada quadro (até 15 s por quadro): lembrar a falha por um tempo.
  - [x] A8 · `.reversa/config.user.toml` (arquivo pessoal do Reversa) versionado: tirar do Git e pôr no `.gitignore`.
  - **Feito (1.9.8):** os oito itens acima, com testes em tests/test_v198_reversa_fixes.py (configuração corrompida vira
    `settings.corrompido-<data>.json` e o programa abre com os padrões; gravação do SDR sob o mesmo lock de parar; FT-817 e
    rigctld liberam porta/socket na falha e o rigctld reabre a conexão depois de um timeout; Host conferido no painel
    só-localhost (421); User-Agent com a versão real; telemetria sem rede tenta de novo só após 10 min; config.user.toml
    fora do Git).
  - Perguntas ao operador (respondidas em 02/12/2026, ver o primeiro item): leitura AZ 140° EL 175° do rotor; faixa UHF 420 vs 430 MHz; bloquear
    segunda instância do programa; edição Windows 7 ainda suportada? (`_reversa_sdd/questions.md`)

- **Atualizar frequências demorava horas ("SatNOGS: 14 de 12535 satélites", 6h40)** (registrado em 22/11/2026, relato do operador)
  - Causa: o botão consultava o SatNOGS um satélite por vez para o catálogo inteiro (~12.500 requisições com pausa de
    0,4 s); o SatNOGS também recusa consultas em sequência (provável causa da falha no NORAD 27848).
  - **Feito (1.9.7):** `refresh_all_transmitters` baixa /api/transmitters/ inteiro numa consulta (pedido do operador:
    "baixar todos localmente"), agrupa por NORAD e grava tx_<norad>.json só de quem tem transmissor. Teste
    tests/test_v197_satnogs_bulk.py.
- **IO-86 não aparecia na lista de satélites** (registrado em 22/11/2026, relato do operador)
  - Satélites padrão fora dos grupos da CelesTrak entram pelo NORAD na categoria "defaults", que não existe no filtro de
    categorias: ficavam fora da aba Satélites. **Feito (1.9.7):** marcados e "defaults" aparecem com qualquer filtro; se a
    CelesTrak não tiver a órbita do NORAD, o programa usa o TLE do SatNOGS.
- **Ativos por padrão: ISS, SO-50, HADES-E2, além dos que já estão** (operador, 22/11/2026; antes "ativo por padrão"
  para o LUČA-1, publicado na 1.9.6). **Feito (1.9.7):** ISS e SO-50 já eram padrão; LUČA-1 já entrou na 1.9.6 (apelidos
  LUCA-1/LUČA-1/RS90S na busca); HADES-E2 em DEFAULT_SATELLITE_NAMES, achado pelo nome (HADES-E2/HADES E2) no catálogo
  baixado, porque o NORAD não pôde ser conferido daqui. Instalações existentes recebem a marcação uma vez.
- **Versão 1.9.7 publicada em 22/11/2026** (frequências SatNOGS numa consulta, IO-86 na lista, HADES-E2 padrão).

- **Rotor via Hamlib rotctld** (registrado em 22/11/2026, aprovado pelo operador; só registrar, sem implementar agora)
  - Hoje o rotor só fala GS-232A/B nativo pela serial. Pedido: opção de protocolo "Hamlib rotctld" por TCP
    (padrão 127.0.0.1:4533), para que qualquer rotor suportado pelo Hamlib funcione.
  - Modelo: a opção RIGCTLD do RX/TX em sat_tool/rigs.py. Comandos rotctld: `P az el` (posicionar), `p` (ler posição),
    `S` (parar), `K` (estacionar); manter PARAR (Esc/F12), limites, flip e modos AUTOMÁTICO/MANUAL/DESLIGADO.
  - **Feito (1.9.5):** Configurações → Rotores → Protocolo → "Hamlib rotctld (TCP)" e "Endereço do rotctld" (padrão
    127.0.0.1:4533, salvo). sat_tool/rotor.py `RotctldRotor` com a mesma interface do GS-232: `p` lê a posição, `P az el`
    move, `S` para; estacionar usa a posição do perfil. "Testar rotctld" só lê a posição. Resposta `RPRT -n` vira erro
    visível no log/faixa. Teste tests/test_v195_rotctld.py (rotctld falso por TCP). Falta homologar com rotor real.

- **CAT para ICOM e Yaesu** (registrado em 21/11/2026, pedido do operador: "implemente CAT para icom e yaesu")
  - Já existiam: ICOM CI-V (1.9.0, 18 modelos) e Yaesu FT-817/818/857/897 (1.4.0).
  - **Feito (1.9.4):**
    - ICOM IC-9700, IC-910, IC-9100, IC-820, IC-821 e IC-970 com RX e TX no mesmo rádio: **SUB = RX (downlink), MAIN =
      TX (uplink)**, e modo satélite ligado por CI-V (16 5A) no IC-9700/910/9100. Antes o driver usava split VFO A/B,
      que nesses rádios não cruza 145/435 MHz. O Doppler do RX continua durante o TX (full duplex). Os demais ICOM
      seguem com o split.
    - **Yaesu FT-847** (novo): modo SAT nativo, CAT ON antes de tudo, downlink pelos comandos SAT RX e uplink pelos
      SAT TX; sozinho (só RX ou só TX) usa o VFO principal. 8N2, 4800/9600/57600.
    - **Yaesu CAT texto** (novo): FT-991/991A, FTDX10, FTDX101, FT-710, FT-891 — FA/FB de 9 dígitos, MD0, leitura do
      TX para não mexer durante o câmbio. Mesmo rádio: RX no VFO-A, TX no VFO-B; o modo do VFO-B é ajustado trocando
      A/B (SV) só quando muda; o SPLIT é ligado pelo operador no rádio.
    - Nenhum deles aciona PTT. Testes com rádios simulados: tests/test_v194_cat_icom_yaesu.py.
  - Pendente: homologar com os rádios reais (docs/homologacao-campo.md, item 3). FT-736R continua só pelo rigctld.

- **BUG · OTA 1.9.2 → 1.9.3: baixou, fechou o programa e não instalou nem abriu o novo** (registrado em 21/11/2026, relato do operador)
  - O atualizador (scripts/apply-update.ps1) não mudou da 1.9.1 para cá e grava cada etapa; mesmo em falha ele reabre
    o programa. Como nada abriu, ou o atualizador não chegou a rodar, ou parou antes do fim, ou o programa novo abriu
    e fechou logo em seguida.
  - Diferença do teste do CI: lá o "programa" é um script falso; no uso real é o Sat Tool, que pode demorar a sair
    (ex.: RTL-SDR ligado, leitura contínua da 1.9.1) — nesse caso o atualizador espera 90 s + 15 s e só então reabre.
  - Aguardando do operador: %TEMP%\PT2VHF-Sat-Tool-update-helper.log, %TEMP%\PT2VHF-Sat-Tool-setup.log,
    %TEMP%\PT2VHF-Sat-Tool-update-error.txt (se existir); edição (Setup ou Portátil); se o RTL-SDR estava ligado;
    e qual versão aparece em Sobre ao abrir o programa agora.
  - **Feito (1.9.4), sem o log:** o CI agora atualiza o **programa real instalado** (o próprio Sat Tool aplica o
    Setup pelo caminho do OTA e o teste exige que a versão nova reabra e continue aberta); se o app antigo travar ao
    fechar, o atualizador o encerra e instala (antes desistia); se a atualização não terminar, a abertura seguinte
    avisa com as últimas linhas do log do atualizador (tests/test_v194_ota_pending.py).
  - **Reproduzido no CI em 22/11/2026** pelo teste com o programa real: o app fechou e o atualizador não registrou
    nenhuma linha (o mesmo Setup, lançado por script, instalou e reabriu). Causa provável: o app (sem console) abria o
    powershell.exe como DETACHED_PROCESS e sem entrada/saída válidas, e ele saía antes de rodar o script. Correção:
    console oculto (CREATE_NO_WINDOW), entrada/saída redirecionadas para %TEMP%\PT2VHF-Sat-Tool-update-helper.out e
    PID do atualizador no events.log do diagnóstico.
  - Atenção: quem está na 1.9.3 ou anterior usa o atualizador da própria versão instalada; a melhoria vale a partir
    das atualizações feitas já na 1.9.4. Pendente: o log do operador, se a falha se repetir.

- **BUG · Ícone ROTOR abre o bloco do rotor, mas o 2º clique não o esconde** (registrado em 21/11/2026, relato do operador)
  - Causa: o ícone só alternava a conexão. Sem cabo (conexão falhando) ou desconectado, o 2º clique tentava conectar
    de novo e o bloco continuava aberto, porque o rotor seguia habilitado. Além disso, conectar armava o AUTOMÁTICO,
    contrariando "o rotor começa em DESLIGADO".
  - **Pedido do operador (21/11/2026):** "clicar abre e esconde o bloco. Uma vez dentro do bloco, adicione um botão
    ativar/desativar controle do rotor."
  - **Feito (1.9.4):** o ícone ROTOR do topo só abre e esconde o bloco (a cor
    continua mostrando o estado: vermelho desligado, âmbar conectando, verde conectado); aberto/fechado fica salvo.
    Dentro do bloco, botão **ATIVAR CONTROLE** (habilita e conecta) / **DESATIVAR CONTROLE** (modo DESLIGADO, para e
    desconecta, sem esconder o bloco). Conectar mantém o modo escolhido (não arma mais o AUTOMÁTICO). Habilitar o
    rotor em Configurações → Rotores abre o bloco. Teste
    tests/test_v172_top_buttons.py::test_rotor_icon_shows_and_hides_block_control_button_inside.

- **Roteiro de homologação em campo** (registrado em 21/11/2026, pedido "faça o que puder e eu depois irei indicar o
  que funcionou de fato"): docs/homologacao-campo.md reúne os testes que dependem do equipamento real (OTA, rotor
  ERC-M, CAT ICOM/Kenwood, WiSpDDE, RTL-SDR, escala da tela, 2 monitores, painel Web, idiomas, LUČA-1). Aguardando o
  retorno do operador item a item.

- **TLE em segundo plano totalmente transparente** (registrado em 13/11/2026)
  - Pedido: "baixar os TLEs em background, sem mostrar na tela ao iniciar, de forma transparente".
  - **Feito (1.9.0):** o download da abertura não escreve mais nada na linha de resumo (nem progresso,
    nem o aviso de cache recente, nem falha); tudo vai só para o log. O botão manual continua com a janela de progresso.
- **Tirar o aviso "OMM em cache há 0.1 h; aguarde o intervalo de 2 h"** (registrado em 13/11/2026)
  - **Feito (1.9.0):** o aviso não aparece mais na linha de resumo (nem na abertura nem no botão manual);
    fica só no log.
- **Bug: ao atualizar, baixa e fecha o programa; nada mais acontece** (registrado em 13/11/2026)
  - Contexto: OTA 1.7.2 → 1.8.0, o primeiro em que o EXE instalado tem a versão no nome. O atualizador da 1.7.2
    deixa o Setup (/OTA) reabrir o programa e não reabre nada quando o Setup termina bem.
  - **Feito (1.9.0):** o atualizador grava cada etapa em %TEMP%\\PT2VHF-Sat-Tool-update-helper.log e,
    se em 15 s nenhum EXE do programa estiver rodando na pasta, abre o mais novo. CI do Windows simula o OTA
    (atualizador + Setup /OTA) e falha se o programa não reabrir.
  - Pendente: edição usada pelo Alex (Setup/Portátil) e os arquivos de resultado/log do %TEMP%.
- **Revisar todas as traduções: muitos textos em idioma errado** (registrado em 13/11/2026)
  - Causa: só os textos fixos da abertura eram traduzidos; tudo que o programa escreve depois (estados, dicas,
    mensagens, tabelas, menus, mapa, foto) ficava em português.
  - **Feito (1.9.0):** tradutor central (sat_tool/i18n_runtime.py) intercepta setText/setToolTip/
    mensagens/menus/tabelas e traduz pelo catálogo novo locales/dynamic (815 trechos × 9 idiomas, com modelos
    "{}" para valores); troca de idioma retraduz janelas já abertas. Mapa, foto do satélite, menu do rastro e
    rosa dos ventos do rotor (L/O → E/W, O/W em alemão/holandês) também seguem o idioma. 24 textos que só
    existiam em 5 idiomas ganharam japonês, polonês, holandês e chinês. Testes em tests/test_v181_i18n_dynamic.py.
- **Novas fontes de TLE: AMSAT nasabare.txt e R4UAB satonline.txt** (registrado em 13/11/2026)
  - Pedido do Alex e do PU2MUS ("o CelesTrak não contempla todos os satélites russos"); inclui poder escolher
    o fornecedor de TLE.
  - **Feito (1.9.0):** https://www.amsat.org/amsat/ftp/keps/current/nasabare.txt e
    https://www.r4uab.ru/satonline.txt entram como categorias AMSAT e R4UAB (ligadas por padrão; instalações
    antigas recebem uma única vez). Cada fonte pode ser ligada/desligada em Configurações → categorias orbitais
    e no filtro do catálogo. O TLE vira campos OMM; no mesmo NORAD vence a época mais nova, o nome da CelesTrak
    fica e o das outras fontes vira apelido de busca. Testes em tests/test_v181_tle_sources.py.
- **Satélite novo de SSTV LUČA-1 (RS90S), ainda fora do CelesTrak** (registrado em 13/11/2026)
  - Aparece pelas fontes AMSAT/R4UAB assim que uma delas o publicar (o ambiente de desenvolvimento não acessa
    esses sites para conferir). Pendente: confirmar no programa e, se o Alex quiser, deixá-lo marcado por padrão.
  - **Conferido em 21/11/2026:** o LUČA-1 está no satonline.txt da R4UAB (LUCA-1 (RS90S), NORAD 67287), mas **não
    aparecia no programa por um defeito**: a R4UAB passou a publicar satélites com catálogo acima de 99999 no
    formato Alpha-5 ("A0084" = 100084, ex.: RASSVET-3) e o leitor de TLE quebrava nessa linha, derrubando a fonte
    R4UAB inteira a cada atualização. **Corrigido (1.9.4):** leitor aceita
    Alpha-5 e pula linha inválida sem perder o resto (376 satélites lidos do arquivo real). Teste
    tests/test_v194_tle_alpha5.py.
  - **Decisão do operador (22/11/2026): "LUČA-1 vem marcado por padrão".** A fazer na próxima versão: incluir o NORAD
    67287 (LUČA-1 / RS90S) nos satélites padrão (sat_tool/config.py, DEFAULT_SATELLITES) para instalações novas e
    somá-lo uma única vez às seleções existentes, sem desmarcar nada (migração como a dos padrões da v1.3.16);
    desmarcar depois não é revertido. Teste da migração.
  - **Feito (1.9.6):** NORAD 67287 em DEFAULT_SATELLITES; seleções existentes ganham o LUČA-1 uma única vez
    (luca1_default_v196_migrated); seleção automática preservada. Teste tests/test_v196_luca1_default.py.
- **Botão PREVER: passagens das próximas 24 h de todos os satélites selecionados** (registrado em 13/11/2026)
  - Pedido do PU2MUS: lista única das passagens de 24 h, com elevação mínima configurável, sem ter que
    consultar satélite por satélite. **Feito (1.9.0):** botão PREVER ao lado de "Mostrar no mapa": 1 a 72 h,
    elevação mínima, CSV, duplo clique seleciona o satélite (sat_tool/forecast.py).
- **Rádios ICOM (IC-746 e outros) e mais modelos Kenwood além do TS-2000** (registrado em 13/11/2026)
  - Pedido do PU2MUS. Exemplo de CAT do IC-746 (CI-V) para 50.950 USB:
    `FE FE xx E0 05 00 00 95 50 FD` (frequência, BCD invertido) e `FE FE xx E0 26 00 01 01 01 FD` (modo/filtro),
    onde xx é o endereço CI-V do rádio. **Feito (1.9.0):** drivers ICOM CI-V (18 modelos com endereço de
    fábrica, eco do barramento descartado, split no mesmo rádio) e Kenwood CAT texto (FA/FB/MD/FR/FT/IF) em
    Equipamentos RX/TX, sem PTT. Falta testar com rádio real.
- **Avaliar integração com WiSpDDE** (registrado em 13/11/2026)
  - Sugestão do PU2MUS: o WiSpDDE controla CAT de vários rádios e SDRplay via DDE, o que evitaria escrever um
    driver por rádio. **Feito (1.9.0):** servidor DDE (Orbitron · Tracking · TrackingData, formato da
    especificação do Orbitron) em Equipamentos RX/TX; no WiSpDDE: Receive DDE from Orbitron. Só Windows; o CI
    do Windows testa uma conversa DDE real. Falta testar com o WiSpDDE.
- **SSTV: receber e decodificar com Doppler, salvar a imagem e transmitir imagens** (registrado em 13/11/2026)
  - Pedido do Alex: decodificar SSTV recebido (RTL-SDR ou áudio do rádio) com correção de Doppler durante a
    passagem, salvar a imagem e também enviar imagens em SSTV (TX pelo rádio, com PTT). Liga-se ao LUČA-1 e
    às passagens de SSTV da ISS. **Feito (1.9.0):** aba SSTV (sat_tool/sstv.py e sstv_panel.py), 14 modos,
    VIS automático, correção de inclinação e de desvio de tom, PNG automático, transmissão por VOX.
- **Rotor: modo AUTOMÁTICO / MANUAL / DESLIGADO junto dos gauges, com botões de ajuste manual** (registrado em 14/11/2026)
  - Pedido do operador: "onde tem os gauges de elevação e azimute, botão automático/manual. Quando manual, botões para
    ajuste de azimute e elevação manual, clicando nos botões. Automático irá acompanhar o satélite corrente. Botão
    automático, manual e desligado."
  - Na faixa do rotor (ao lado dos gauges de direção 0–360° e elevação 0–90° da v1.7.2), um seletor de **3 estados**
    (botões tipo rádio, o ativo destacado): **AUTOMÁTICO**, **MANUAL**, **DESLIGADO**. Substitui/unifica o botão
    RASTREANDO/PARADO atual.
    - **AUTOMÁTICO:** acompanha o **satélite corrente** (pré-posição, rastreio com flip quando preciso, estacionar no
      LOS), como o rastreio automático da v1.7.2.
    - **MANUAL:** aparecem botões de ajuste ao lado dos gauges — **◀ / ▶ azimute** e **▲ / ▼ elevação** — cada clique
      move um passo (passo selecionável 1° / 5° / 10°; segurar repete); o alvo manual aparece nos gauges junto da
      posição real; respeita limites mecânicos (360/450°, 90/180°) e a tolerância; sair do automático não move a
      antena até o operador clicar.
    - **DESLIGADO:** nenhum comando de movimento é enviado (envia PARAR uma vez ao entrar); a leitura da posição pode
      continuar se o controlador estiver conectado, para os gauges mostrarem onde a antena está.
  - **PARAR** continua sempre visível e funciona em qualquer modo (Esc/F12); se pressionado em AUTOMÁTICO, passa a
    MANUAL (não volta a mover sozinho).
  - **Ao abrir o programa o rotor sempre começa em DESLIGADO** (confirmado pelo operador, 14/11/2026); o operador
    escolhe AUTOMÁTICO ou MANUAL a cada sessão. (O passo do ajuste manual 1°/5°/10° fica salvo.)
  - Testes: troca de modo sem movimento indesejado, passos e limites no manual, automático seguindo o satélite no
    simulador GS-232, desligado sem comandos de movimento, PARAR em todos os modos.
  - **Feito (1.9.2):** botões AUTOMÁTICO / MANUAL / DESLIGADO acima da bússola; em MANUAL as setas ▲ ◀ ▶ ▼ e o passo
    1°/5°/10° (salvo) aparecem ao lado dos gauges, segurar repete, limites mecânicos respeitados; DESLIGADO não envia
    movimento (nem estacionar) e os gauges seguem lendo a posição; PARAR (Esc/F12) em qualquer modo, em AUTOMÁTICO
    passa a MANUAL; sempre DESLIGADO ao abrir. Testes em tests/test_v192_rotor_modes.py.

- **Tela principal sem rolagem em resoluções menores (PU2MUS)** (registrado em 18/11/2026)
  - Relato: "os problemas de resolução continuam, é necessário rolar a tela para as informações mais importantes":
    mapa-múndi, lista de passagens e telemetria. A réplica do painel do rádio é boa porque mostra as frequências mudando.
  - Situação atual (1366×768): o display ocupa ~190 px, o mapa fica sem altura e a telemetria sai da tela (barra de rolagem).
  - Decisão do operador (18/11): manter o layout atual e fazer ajuste proporcional (mockups descartados).
  - Feito (1.9.3): sat_tool/ui_scale.py. Antes de abrir, o programa mede a altura útil da tela (Windows) e
    reduz tudo na mesma proporção com QT_SCALE_FACTOR (fontes, display, botões, mapa), entre 80 % e 100 %;
    a aba Operação precisa de ~880 px a 100 %. Em 1366×768 com barra de tarefas: 82 %, sem rolagem.
    Se a janela maximizada ainda rolar (outros sistemas, fonte diferente), guarda o fator que cabe e usa na próxima
    abertura. Configurações → Tema → "Escala da interface": Automática / 100 / 95 / 90 / 85 / 80 % (vale ao reabrir).
    A janela abre maximizada quando a tela é menor que o tamanho padrão. Teste tests/test_v192_ui_scale.py.
- **Splash como parte do programa, não uma segunda janela** (registrado em 15/11/2026, pedido do operador)
  - O banner "Powered by www.PT2VHF.com" abria num QDialog próprio (barra de título, parecia outro aplicativo por cima).
  - Feito (1.9.3): camada dentro da janela principal, com fundo escurecido e o cartão no centro; acompanha
    a janela ao redimensionar, não bloqueia o programa e fecha sozinha em 10 s (ou Fechar, Esc, clique fora).
- **Versão 1.9.5 publicada em 22/11/2026** (pedido "gere nova versão com o backlog resolvido")
  - Rotor pelo Hamlib rotctld e displays FT-847, FT-817/818, TS-790 e IC-705 a partir das fotos do operador.
- **Versão 1.9.3 publicada em 21/11/2026** (pedido "gere versão nova com o backlog resolvido")
  - Ajuste proporcional da tela (PU2MUS), abertura dentro da janela e debug RX mais robusto.
- **Versão 1.9.1 publicada em 14/11/2026** (pedido "gere uma versão completa para windows e publique no site")
  - Correção do OTA, áudio RX contínuo, debug do áudio RX e AFSK sem reinício.
- **RX: interrupção do áudio a cada 2 segundos** (registrado em 14/11/2026, relato do operador)
  - Feito (1.9.1): debug do áudio RX em arquivo. Painel SDR → Equipamentos RX/TX → "Debug do áudio RX"
    (fica ligado entre sessões). Arquivo %LOCALAPPDATA%\PT2VHF\SatTool\diagnostics\rx-audio-debug.log, também no
    "Baixar log completo (ZIP)". Resumo por segundo (blocos do RTL-SDR, tempos de leitura/processamento, leituras
    da placa de som e maior intervalo, nível do buffer, falhas, ajustes, descartes, atraso da interface, estado da
    saída) e eventos na hora: falta de áudio, resintonia, leitura lenta, interface travada com a pilha da thread principal.
  - Gravação do operador (14/11): ruído com cortes de ~150–250 ms a cada ~2,4 s (0,74 / 3,65 / 6,03 / 8,41 / 10,88 s).
  - Causa (1.9.1): leitura síncrona do RTL-SDR (read_samples). O dongle só entrega amostras durante a chamada; enquanto
    o bloco de 0,1 s é demodulado (~12 ms) as amostras se perdem, então o áudio sai ~11 % mais lento que o tempo real.
    O buffer de 300 ms esvazia em ~2,4 s, falta áudio e ele espera reabastecer (o corte). Bate com a gravação.
  - Correção (1.9.1): leitura assíncrona contínua do librtlsdr (15 buffers USB) numa thread própria; a demodulação
    pega os blocos de uma fila. rtl_tcp continua síncrono (o TCP guarda os dados). De quebra: o demodulador AFSK
    deixou de ser recriado a cada 250 ms. O debug fica para confirmar no equipamento real.
- **SAT Tool fechando do nada** (registrado em 14/11/2026, relato do operador, provavelmente na 1.9.0)
  - Aguardando o log: aba "LOGs / CAT" → "Baixar log completo (ZIP)" depois de reabrir, ou a pasta
    %LOCALAPPDATA%\PT2VHF\SatTool\diagnostics (native-crash.log e events.log, com as versões .previous).
  - **Resolvido** (confirmado pelo operador em 17/11/2026), sem precisar dos logs.
- **OTA: baixa, fecha o app e nada mais acontece** (registrado em 14/11/2026, relato do operador ao atualizar para 1.9.0)
  - Causa: o atualizador (apply-update.ps1) é aberto pelo app, portanto é filho dele; ao listar a árvore de
    processos do app para esperar o fechamento, ele se incluía, esperava a si mesmo 90 s e se encerrava com
    Stop-Process antes de rodar o Setup. O CI não pegava porque abria o atualizador fora da árvore do processo falso.
  - Correção (1.9.1): o atualizador se exclui da árvore; o CI abre o atualizador como filho do "app" e roda também
    o atualizador da 1.9.0 para comprovar o defeito (CI 14/11: o da 1.9.0 parou em "app encerrado; restantes: …" sem instalar;
    o corrigido instalou e reabriu o programa). A prova foi retirada do CI depois.
  - Quem está na 1.9.0 ou anterior precisa instalar a 1.9.1 manualmente uma vez (o atualizador que roda é o da versão instalada).
- **Versão 1.9.0 publicada em 14/11/2026** (pedido "Gere nova versão completa com tudo do backlog resolvido")
  - Itens "Feito (1.9.0)": fontes TLE AMSAT/R4UAB, LUČA-1, PREVER, ICOM/Kenwood, WiSpDDE, SSTV RX/TX, traduções.
  - Ficou para a próxima: rotor AUTOMÁTICO/MANUAL/DESLIGADO (registrado depois do fechamento).
- **Versão 1.8.0 publicada em 13/11/2026** (registrado em 12/11/2026)
  - Pedido do operador: "próxima versão deverá ser 1.0", corrigido em seguida para "1.8".
  - Os itens marcados "Feito (1.8.0)" entram nela; a troca de número acontece quando o operador pedir o lançamento.
- **Usuários do app por indicativo no site (ranking por país)** (registrado em 13/11/2026)
  - Pedido do operador: ao checar versão nova, registrar o indicativo de quem usa o app; na página do Sat Tool no site,
    ranking de indicativos por país e a lista de cada país (como no APRS World). Decisão do operador: ligado por
    padrão, junto com a consulta de versão, enviando só o indicativo; o país é descoberto no site pelo prefixo.
  - **Feito no app (1.8.0):** `update.php?product=sat&call=<INDICATIVO>` (maiúsculas, barra como %2F, validado no
    app). Não envia se a opção "Informar meu indicativo…" (Configurações → Atualizações, ligada por padrão) estiver
    desmarcada ou se a estação não tiver lat/lon (evita mandar o indicativo de exemplo). Teste
    `tests/test_v180_callsign_users.py`.
  - Site (repositório alexpmr/PT2VHF-Site, outra thread): gravar e deduplicar, país pela tabela DXCC, ranking e lista
    na página /sat, e aviso na política de privacidade.
- **AOS no display com segundos** (registrado em 12/11/2026)
  - Pedido do operador: "no painel, indicação de aos, adicione segundos também. XXh:xxm:xxs".
  - **Feito (1.8.0):** acima de 1 h a contagem do display passa de "1H05" para "01:05:42" (horas:minutos:segundos),
    na contagem grande em segmentos e nas etiquetas AOS/LOS de todos os modelos; abaixo de 1 h continua "5:42".
    Teste em `tests/test_v170_display_rotor_ota.py`.
  - Ajuste pedido em seguida: "deixe o H, M e S com a metade do tamanho dos números". **Feito (1.8.0):** a contagem
    grande (matriz, LED/LCD 7 seg. e Digital) mostra 01H05M42S (abaixo de 1 h, 05M42S) com as letras na metade da
    altura, alinhadas embaixo; na matriz as letras são de pontos, nos 7 segmentos são letras sólidas (segmentos não
    formam "M"). As etiquetas pequenas (Clássico e estilos de rádio) seguem 01:05:42.
    Teste em `tests/test_v172_display_countdown.py`.

- **Medidor de CPU e RAM** (registrado em 12/11/2026)
  - Pedido do operador: "adicione um medidor de uso de memória e cpu", como o do PT2VHF APRS Client, na barra do topo.
  - **Feito (1.8.0):** bloco compacto à esquerda de CAT/SDR/ROTOR com "CPU x,x%" e "RAM nnn MB" do próprio programa,
    cada um com uma barrinha (verde, âmbar acima de 60%, vermelha acima de 85%); atualiza a cada 2 s. CPU em % da
    máquina toda; a barra da RAM é a fração da memória física. `sat_tool/resource_meter.py` usa psutil (adicionado aos
    requirements) e, sem ele, a biblioteca padrão. Teste `tests/test_v180_resource_meter.py`.

- **Menus e campos do tamanho do conteúdo na tela principal** (registrado em 12/11/2026)
  - Pedido do operador: "ajuste o tamanho dos menus pulldown e campos de inserção, para o tamanho suficiente para mostrar
    a informação" (print: Satélite e Serviço/modo esticados na linha toda).
  - **Feito (1.8.0):** Satélite e Serviço/modo acompanham o texto escolhido (reajustam ao trocar a opção, a lista, a
    fonte ou o tema); a lista aberta fica larga o bastante para a opção mais longa; sobra fica à direita. Na aba
    Satélites, pesquisa (48 caracteres), Categorias e botões de ação com a largura do conteúdo. As Configurações já
    eram assim desde a 1.7.1. Teste `tests/test_v180_sizing_top_buttons.py`.

- **Botões CAT, SDR e ROTOR com tamanhos diferentes** (registrado em 12/11/2026)
  - **Feito (1.8.0):** os três com a mesma largura e altura (`TOP_BUTTON_WIDTH`) e o mesmo estilo base
    (`top_button_style`, só as cores mudam com o estado); seletor de idioma e relógio UTC na mesma altura. Mesmo teste.

- **Pacote .deb para Ubuntu/Linux Mint** (registrado em 12/11/2026)
  - Pedido do operador: "versão .deb Linux ubuntu/mint".
  - **Feito (1.8.0):** o job Linux gera também `PT2VHF-Sat-Tool-v<versão>-Linux-x64.deb` (`scripts/build_deb.py`,
    amd64, glibc 2.35+: Ubuntu 22.04+ / Mint 21+). Instala em `/opt/pt2vhf-sat-tool`, comando `pt2vhf-sat-tool`,
    atalho no menu (categoria Radioamador), ícone, regra udev do RTL-SDR (sem root) e bloqueio do driver
    dvb_usb_rtl28xxu; dependências do Qt declaradas (o apt instala o que faltar). Configurações seguem em
    `~/.config/PT2VHF/SatTool`. O CI instala o .deb com `apt`, roda o autoteste pelo comando do sistema e remove;
    a validação da release e a publicação no site (updates.json, edição "Linux — .deb") incluem o arquivo.
    Instalação: `sudo apt install ./PT2VHF-Sat-Tool-v<versão>-Linux-x64.deb`. Teste `tests/test_v173_deb_package.py`.
  - Atenção: a página de downloads do site precisa exibir a nova edição `linux-deb` (contador `linux-deb-x64`).

- **TLE atualizado em segundo plano ao abrir** (registrado em 12/11/2026)
  - Pedido do operador: "ao abrir, atualizar o tle em background, enquanto o usuário usa o app".
  - Antes: na abertura, se o cache tivesse mais que o intervalo configurado (4 h), abria a janela modal "Atualização
    TLE / OMM", que travava o uso até terminar.
  - **Feito (1.8.0):** 1,5 s depois de abrir, o app baixa os TLE/OMM em segundo plano, sem janela; o progresso aparece
    na linha de resumo ("Atualizando TLE em segundo plano… 3/7") e o catálogo é recarregado ao final, mantendo o satélite
    selecionado. Cache com menos de 2 h é reaproveitado (limite de download do CelesTrak). O botão manual nas
    Configurações continua com a janela de progresso. Teste `tests/test_v172_tle_background.py`.

- **Abertura com o banner "Powered by www.PT2VHF.com"** (registrado em 12/11/2026)
  - Pedido do operador: usar o banner da rede PT2VHF na abertura, no lugar da janela "Feito por radioamadores, para
    radioamadores".
  - **Feito (1.7.2):** a janela de boas-vindas mostra o banner (`assets/branding/welcome-banner.jpg`, incluído nos
    builds Windows/Linux/macOS), clicável para www.PT2VHF.com, com o link e o botão Fechar embaixo. Se o arquivo faltar,
    volta ao título antigo. Banner trocado em 12/11 pela versão com sete ferramentas (inclui Prop Tool). Fica 10 s
    na tela, com contagem regressiva discreta (⏱ 10 s e barra laranja) ao lado do Fechar, e fecha sozinha ao final.
    Teste `tests/test_v172_welcome_banner.py`.

- **Display: ícone <> para trocar MAIN e SUB** (registrado em 12/11/2026)
  - Pedido do operador: "algum ícone tipo <> para trocar o main pelo sub e vice-versa".
  - **Feito (1.7.2):** ícone "<>" no topo do display, centralizado entre MAIN e SUB (modelos matriz, LED/LCD 7 seg.
    e Digital). O clique faz a mesma troca da tecla A/B, que continua disponível; o divisor central começa abaixo
    do ícone e as etiquetas do lado SUB recuam para não encostar nele. Teste `tests/test_v172_swap_icon.py`.

- **BUG · Tecla RX ONLY do display parecia sempre ligada** (registrado em 12/11/2026, v1.7.1)
  - Relato: "o botão rx only no display não altera quando eu clico. Fica como se estivesse sempre em rx only".
  - Causa: o clique alternava o modo, mas a tecla era desenhada igual nos dois estados (no modelo matriz, sempre
    cheia, com aparência de indicador aceso); só o lado SUB mudava para "TX OFF", que também aparecia quando o
    satélite não tem uplink.
  - **Corrigido (1.7.2):** a tecla RX ONLY fica preenchida só com o modo ligado e com contorno quando desligado, em
    todos os modelos (matriz, 7 seg., Digital, Clássico e estilos de rádio). O lado SUB mostra "TX OFF" com RX ONLY
    ligado e "SEM TX" quando o satélite não tem uplink. Teste `tests/test_v172_rx_only_key.py`.

- **Display: contagem da passagem em segmentos** (registrado em 12/11/2026)
  - Pedido do operador: "no display, coloque um contador de quanto tempo ainda resta disponível de passagem,
    usando o mesmo layout em segmentos de LCD".
  - **Implementado (1.7.2):** nos modelos matriz, LED 7 seg., LCD 7 seg. e Digital (layout TS-2000), contagem
    grande nos mesmos dígitos do display, à direita da frequência MAIN, com etiqueta **LOS** durante a passagem
    (pisca nos últimos 30 s) e **AOS** antes dela; a etiqueta pequena "LOS m:ss" da linha de baixo sai. Os dígitos
    de frequência encolhem o necessário. 7 segmentos ganharam ":" e "H" (acima de 1 h: 1H05).
    Estilos de rádio (IC-706 etc.) e Clássico mantêm a contagem em texto. Teste `tests/test_v172_display_countdown.py`;
    imagem `docs/backlog/display-contagem-passagem.png`.

- **Rotor rastreia sozinho; botão RASTREANDO/PARADO** (registrado em 12/11/2026)
  - Pedido do operador: "tire o botão rastrear passagem. Ele deverá rastrear assim que o sat selecionado estiver
    acima do horizonte com o rotor conectado. Troque o botão Parar, indicando verde Rastreando e vermelho Parado".
  - **Implementado (1.7.2):** sem "Rastrear passagem". Com o rotor conectado, segue o satélite selecionado acima do
    horizonte (mantém o pré-posicionamento antes do AOS configurado em Rotores e estaciona uma vez no LOS).
    O antigo PARAR virou o estado: verde **RASTREANDO** / vermelho **PARADO**. Clique, Esc/F12, Estacionar ou
    controlador sem resposta param o rotor e pausam o automático; clicar em PARADO (pausado) retoma; conectar
    arma de novo. Controle pela rede: "Rastreamento automático". Textos nos 10 idiomas.
  - [ ] Homologar com o G-5400B/ERC-M real.

- **BUG · Rotor conectado aparece DESCONECTADO e os gauges não mexem** (registrado em 12/11/2026, v1.7.1)
  - Relato (captura: "Yaesu G-5400B via COM17", AZ 140° EL 175°, chip DESCONECTADO, gauges AZ 320° EL 5°).
  - Causa: conectar com "Habilitar controle de rotor" desmarcado salvava o rotor como desabilitado, o que agendava o
    fechamento da porta logo depois de abrir; a leitura a cada segundo também exige rotor habilitado. Ficava só a
    primeira leitura.
  - **Corrigido (1.7.2):** conectar habilita o rotor; ao conectar a faixa mostra PARADO e a posição na hora.
    O número grande agora mostra a mesma direção dos gauges (para onde a antena aponta); a leitura do controlador
    (até 450°/180°) fica no tooltip e em Configurações → Rotores. EL 175° é lida como flip (antena virada por cima:
    AZ 140+180 = 320°, EL 180−175 = 5°). Teste em `tests/test_v172_top_buttons.py`.
  - [x] Confirmar com o operador para onde a antena apontava fisicamente com a leitura AZ 140° EL 175° — **direção correta (02/12/2026)**.

- **Janela do AOS só com contagem regressiva** (registrado em 12/11/2026)
  - Pedido do operador: "quando um sat entrou em visada, apareceu uma janela perguntando se queria fazer. Troque
    para uma contagem regressiva do início e feche quando terminar".
  - **Implementado (1.7.2):** a janela do alarme AOS não tem mais botões (Ir para Operação/Silenciar/Fechar); só o
    satélite, a contagem grande m:ss até o AOS e o horário. Fecha sozinha no AOS (com o som do início) e não abre
    se o AOS já passou (aviso agendado atrasado). Teste `tests/test_v172_aos_countdown.py`.

- **Botão ROTOR no topo (liga/desliga o controlador) e "Painel SDR" → "SDR"** (registrado em 12/11/2026)
  - Pedido do operador (com captura do topo): "adicione um botão que liga e desliga o controlador de rotor, como
    no CAT e SDR. Troque Painel SDR por apenas SDR".
  - **Implementado (próxima versão, 1.7.2):** botão **ROTOR** à direita de CAT e SDR, mesma largura e cores
    (vermelho desligado, âmbar conectando, verde conectado), tooltip com a porta; clique conecta/desconecta o
    controlador na porta de Configurações → Rotores (sem porta, pede para escolher/Detectar). Ligar pelo topo
    também ativa o rotor (faixa ROTOR aparece). Desligar para o rastreamento antes de fechar a porta.
    Botão "Painel SDR" agora se chama **SDR** (mesma função: mostra/oculta o painel; cor = receptor ligado).
    Teste `tests/test_v172_top_buttons.py`; capturas em `docs/backlog/topo-cat-sdr-rotor.png`.
  - [ ] Conferir com o G-5400B/ERC-M real (aguardando cabo).

- **Nomes dos binários com a versão** (registrado em 12/11/2026)
  - Pedido do operador: "nomes dos binários devem conter a versão para não serem iguais em todas as versões".
  - Antes: os pacotes da Release/site já tinham a versão, mas o EXE instalado era sempre `PT2VHF-Sat-Tool.exe`,
    o OTA do portátil copiava a versão nova por cima do nome antigo (ex.: arquivo `...-v1.7.0-...-Portable.exe`
    com a 1.7.1 dentro) e o executável do Linux/macOS também tinha nome fixo.
  - **Implementado (próxima versão, 1.7.2):**
    - Setup: EXE instalado `PT2VHF-Sat-Tool-v<versão>.exe` (`DestName`), `[InstallDelete]` remove o nome antigo
      e os de versões anteriores, atalhos/ícone de desinstalação apontam para o novo; no OTA (`/OTA`) o próprio
      Setup abre o EXE novo, porque o atualizador da versão anterior reabriria o caminho antigo.
    - `apply-update.ps1`: depois de Setup bem-sucedido não reabre (o instalador já abriu); em falha reabre o EXE
      antigo ou o `PT2VHF-Sat-Tool*.exe` mais recente da pasta.
    - Portátil: ao iniciar, o EXE se renomeia para `PT2VHF-Sat-Tool-v<versão>-<variante>-Portable.exe` quando o
      nome tem outra versão (Windows permite renomear EXE em execução); `data/` ao lado não muda.
    - Linux: pasta e executável `PT2VHF-Sat-Tool-v<versão>`; macOS: `PT2VHF-Sat-Tool-v<versão>.app` no .dmg.
    - CI instala o Setup em pasta temporária com EXEs antigos simulados e exige só o EXE com a versão.
    - Teste `tests/test_v172_versioned_binaries.py`.
  - Atalhos criados à mão para o EXE portátil precisam ser refeitos a cada versão (o nome muda).
  - [ ] Homologar OTA real 1.7.1→1.7.2 (Setup e Portátil) no Windows: programa reabre sozinho com o nome novo.

- **Rotor: indicação visual da direção e da inclinação em tempo real com 2 gauges** (registrado em 11/11/2026)
  - Pedido do operador: "indicação visual da direção e inclinação do rotor em tempo real com 2 gauges, um de
    direção e outro de elevação".
  - **Implementado na v1.7.1** (entrou antes da publicação): `RotorCompass` virou o conjunto de dois
    gauges separados: **DIREÇÃO** (mostrador 0–360° com N/L/S/O, traços a cada 10°) e **ELEVAÇÃO** (quadrante
    0–90° com escala a cada 5°, números 30/60). Cada um tem ponteiro verde da posição real, ponteiro amarelo
    tracejado do alvo do satélite e o valor "AZ 215°" / "EL 32°" em caixa abaixo do mostrador (os ponteiros
    nunca cobrem o número). Atualização a cada leitura C2 (1 s). Aparecem na faixa ROTOR (tamanho 76) e em
    Configurações → Rotores → Ajuste manual (tamanho 110). Tooltip traduzido nos 10 idiomas.
    Imagem: `docs/backlog/rotor-gauges-direcao-elevacao.png`. Teste `tests/test_v172_rotor_gauges.py`.
  - [ ] Conferir com o G-5400B real (aguardando cabo) que os ponteiros acompanham o movimento.

- **BUG · Painel SDR volta a aparecer segundos depois de desligado** (registrado em 11/11/2026, v1.7.0)
  - Relato do operador: "desligo o painel SDR e ele volta a aparecer uns segundos depois".
  - Causa: a detecção do RTL-SDR roda a cada 5 s e, com o RTL-SDR escolhido para RX, reabria o painel
    sempre que o encontrava oculto (a condição dependia só da lista de dongles já perguntados, vazia nesse caso).
  - **Corrigido na v1.7.1:** o painel abre sozinho no máximo uma vez por sessão e nunca depois que o operador o
    fecha (botão "Painel SDR" ou X); a escolha fica salva (`sdr_dock_user_hidden`) até ele abrir de novo.
    Teste `tests/test_v171_sdr_dock_stays_hidden.py`. Falta confirmar no Windows com o RTL-SDR real.

- **Configurações → "Rotores": tudo de configuração e ajustes de rotor** (registrado em 07/11/2026; definição final do — **implementado na v1.7.1**; falta homologar com o rotor real
  operador no mesmo dia — **sem aba principal separada**)
  - A sub-aba atual Configurações → "Rotor" é renomeada para **"Rotores"** e reúne **toda a configuração e todos os
    ajustes**:
    - **conexão**: porta COM/autodetecção só leitura, velocidade, protocolo (GS-232A/B hoje; futuros Hamlib rotctld,
      EasyComm, SPID Rot2Prog), vários controladores/perfis (G-5400B, G-5500, genérico 360/90), conectar/desconectar
      e status;
    - **limites e calibração**: azimute 360/450°, elevação 90/180° (flip), correção do norte, batente, **calibração
      guiada** 0°/fim de curso com leitura ao vivo (C2), teste de movimento curto supervisionado;
    - **ajustes de rastreamento**: tolerância, intervalo mínimo entre comandos, pré-posição antes do AOS,
      estacionamento (AZ/EL), máscara de horizonte do rotor, preferência normal/flip;
    - **ajuste manual/teste**: ir para AZ/EL digitado, setas/jog, estacionar, **PARAR** sempre visível, bússola e
      indicador de elevação para conferir a posição real enquanto ajusta;
    - **log do rotor** (TX/RX GS-232, falhas, watchdog) e diagnóstico.
  - **Controles na página principal (aprovado pelo operador, 07/11/2026)** — aparecem **só quando há rotor ativado**
    (habilitado em Configurações → Rotores); sem rotor, nada ocupa espaço na tela:
    - mini-bússola com a posição real (AZ/EL) × alvo do satélite e indicador de flip;
    - **Rastrear passagem** (liga/desliga), **Estacionar** e **PARAR** (vermelho, sempre visível enquanto o rotor
      estiver ativo; também atalho de teclado Esc/F12 com confirmação desnecessária);
    - status em uma linha: conectado/desconectado, modo do plano (normal/flip/reposiciona), "pré-posicionando",
      "rastreando", "estacionado", erro do controlador;
    - atalho "Configurar rotores…" para Configurações → Rotores.
    - Com vários rotores/controladores configurados, um seletor compacto do rotor ativo.
    - **Mockup (07/11/2026):** `docs/backlog/tela-principal-rotor-mockup.png` — faixa ROTOR entre o display e o mapa
      (mini-bússola real × alvo, arco de elevação, AZ/EL grandes, status RASTREANDO/MODO FLIP, plano AOS→LOS,
      Rastrear/Estacionar/PARAR/Configurar…, seletor do rotor ativo), "ROT az/el" no display e linha verde no mapa
      com a direção da antena; sem rotor ativado a faixa some. **Aprovado pelo operador (07/11/2026): "Ficou ótimo".**
  - Testes: migração das configurações atuais do rotor sem perda; PARAR acessível; simulador GS-232 na calibração e
    no ajuste manual.

- **Destacar só o display para outro monitor** (registrado em 07/11/2026) — **implementado na v1.7.1**; falta testar com 2 monitores reais
  - Botão/tecla "Destacar display" (e menu de contexto do display): abre **só o display** (com ou sem a moldura do
    painel realista) numa janela própria, que pode ser arrastada para **outro monitor**; voltar ao lugar com o mesmo
    botão ou fechando a janela (mesmo padrão do waterfall/telemetria destacáveis do painel SDR).
  - Janela redimensionável mantendo a proporção (dígitos crescem nítidos), opção **tela cheia** (F11/duplo clique),
    **sempre visível** (on top) e sem bordas; lembra monitor, posição, tamanho e modo entre sessões; se o monitor
    salvo não existir mais, volta para o principal.
  - O display destacado continua funcional (A/B, RX ONLY, TIPO, LUZ, contagem LOS) e sincronizado com a janela
    principal; teste com 1 e 2 monitores e DPI diferentes em cada um.

- **Display com moldura de rádio e etiqueta de marca/modelo (como um rádio real)** (registrado em 07/11/2026) — **mockup v2 (painel realista) aprovado pelo operador em 07/11/2026 ("Gostei deste mockup")**; **implementado na v1.9.2**
  - Pedido do operador: mostrar marca e modelo no display, como num rádio real. **Decisão:** não reproduzir logotipos
    (marcas registradas; não sugerir produto oficial/endossado num programa distribuído). Em vez disso, **moldura de
    rádio opcional** ao redor do display, com **etiqueta preenchida pelo operador** em Configurações (texto livre:
    marca e modelo do seu rádio, indicativo, frase), em fonte neutra; padrão vazio.
  - Moldura: painel metálico escuro, dial decorativo e fileira de teclas (MODE, A/B, SAT, RX ONLY, TIPO, LUZ — as
    funcionais clicáveis); opção de ocultar a moldura e usar só o display. Mockup:
    `docs/backlog/display-moldura-etiqueta-mockup.png` (A: etiqueta "TS-2000" digitada pelo operador; B: indicativo
    "PT2VHF" com LCD 7 seg.; C: etiqueta vazia com LED 7 seg.) — **aguardando aprovação do operador**.
  - Operador pediu mais realismo (07/11/2026) → mockup v2 `docs/backlog/display-painel-realista-mockup.png`:
    painel metálico escovado com parafusos e sombra, LCD rebaixado com sombra interna e reflexo de vidro, botão de
    sintonia MAIN serrilhado com covinha, knobs AF/RF/SQL, MULTI/CH e SUB, teclas de borracha com LEDs e legendas
    secundárias (MAIN↔SUB, TRACE, DOPPLER…), PWR, PHONES/MIC e grade de alto-falante; etiqueta do operador
    (TS-2000 / PT2VHF / vazia). Elementos decorativos sem função ficam inertes; teclas com função são clicáveis.
  - Correção observada no mockup: no modelo matriz de pontos com display largo o texto "SWR 1.2" do lado SUB é
    cortado na borda — medir o texto e reduzir/ajustar a barra PO.
  - **Feito (1.9.2):** Configurações → Aparência → "Moldura de rádio (painel realista)" com "Etiqueta da moldura"
    (até 24 caracteres) e "Subtítulo da moldura" (até 40), texto livre, sem logotipos. Painel metálico escovado com
    parafusos, LCD rebaixado com reflexo, PWR, AF·SQL, dial MAIN e teclas A/B (MAIN↔SUB), RX ONLY, TIPO (display) e
    LUZ (dimmer) clicáveis, LEDs CAT LINK / AUTO DOPPLER / SAT TRACE pelo estado real. Vale para todos os modelos de
    display, na janela principal, na prévia e no display destacado (sat_tool/lcd_bezel.py). "SWR 1.2" não é mais
    cortado. Moldura no formato de cada rádio (706 compacto, 7100 inclinado) continua dependendo de referências.

- **Displays inspirados em rádios VHF/UHF (144/440 MHz, FM e SSB) de Yaesu, Icom e Kenwood** (registrado em 07/11/2026) — **6 estilos implementados na v1.7.1** (IC-706MKIIG, IC-7100, FT-897/857, IC-910H, FT-991A, IC-9700); FT-847, FT-817/818, TS-790 e IC-705 feitos a partir das fotos do operador (22/11/2026, v1.9.5); o painel metálico (moldura) segue o item da moldura
  - **Feito (1.9.5):** "Estilo FT-847": LCD azul-claro com segmentos azuis, medidor S/Po/ALC à esquerda, MAIN
    com a letra do VFO e SUB alinhado à direita na mesma linha, faixa "── SATELLITE ──" sob o SUB, etiquetas de modo
    (backlight só azul). "Estilo FT-817/818": LCD pequeno âmbar/laranja, VFOa e ícones à esquerda, modo no canto,
    frequência à direita com medidor embaixo e linha [A] [B] [C] F com as teclas do app. "Estilo TS-790": VFD com
    dígitos ciano, medidor SIGNAL/RF laranja à esquerda e janela "SUB RX DISPLAY" em vermelho à direita. "Estilo IC-705":
    tela preta com frequência branca grande, VFO A/B, medidor S/Po azul e vermelho e "SPECTRUM SCOPE" com o RTL-SDR.
    Teste tests/test_v195_ft847_ft817_displays.py.
  - **Aprovado pelo operador (07/11/2026):** o painel realista (`docs/backlog/display-painel-realista-mockup.png`)
    é a base; os estilos dos rádios reais entram como modelos de display **dentro desse painel**.
  - Pesquisa inicial (manuais/fabricantes, 07/11/2026) — características a reproduzir:
    - **FT-857/FT-897:** LCD multifunção com retroiluminação de cor selecionável (FT-857: 32 cores; FT-897: cor por
      faixa, ARTS, grupo de memória ou fixa), ajuste de brilho/contraste, linha de 3 teclas multifunção A/B/C com
      legendas no próprio display (tecla F alterna o conjunto).
    - **IC-910H (e IC-821H):** display multifunção com banda **MAIN em cima e SUB embaixo** (MAIN = TX/RX, SUB só RX),
      medidores por banda — base para um modelo "duas linhas".
    - **IC-9700:** tela colorida TFT 4,3" touch, bandas MAIN/SUB, **espectro/waterfall em tempo real** (±500 kHz) com
      sintonia pelo toque — modelo "TFT com escopo" (pode usar o waterfall do SDR quando houver RTL-SDR).
    - **TS-790:** LCD com display de sub-receptor iluminado por lâmpadas (calor/âmbar suave) — confirmar o visual do
      display principal por foto/manual antes do mockup.
    - **IC-706MKIIG (pedido do operador, 07/11/2026):** frente destacável/remotável; LCD grande com nomes de memória
      alfanuméricos (9 caracteres), **legendas das teclas soft no próprio display** e **band scope simples** no LCD;
      retroiluminação alta/baixa/desligada; **backlight verde ou âmbar** (confirmado pelo operador, 07/11/2026) — tecla LUZ alterna as duas.
    - **IC-7100 (pedido do operador, 07/11/2026):** controlador inclinado com **LCD de matriz de pontos touch**
      (~48,6 × 75,9 mm, resistivo), funções de band scope, gráfico de SWR e decodificador RTTY na tela; é também o
      menu de configuração. **Backlight somente branco** (confirmado pelo operador, 07/11/2026) — tecla LUZ só ajusta brilho.
    - **Mockup IC-706MKIIG (verde/âmbar) e IC-7100 (branco)** no painel aprovado (07/11/2026):
      `docs/backlog/display-ic706-ic7100-mockup.png` — 706: 7 segmentos, medidor S/Po com escala impressa, ícones
      fixos (FM, SAT, TONE, P.AMP…), nome de memória e LOS em matriz, band scope simples, legendas das teclas soft
      no LCD; 7100: tudo em matriz de pontos com fundo branco, barra de status, MAIN grande e SUB menor, scope e
      abas de menu touch.
    - **Retorno do operador (07/11/2026):** ficar **mais parecido com o real**, mantendo os comandos específicos do
      Sat Tool. Próxima rodada de mockups:
      - reproduzir com fidelidade a **disposição real** de cada display (posição e proporção da frequência,
        medidor, ícones, linha de memória/soft keys, fonte dos dígitos, espessura dos segmentos, cor de fundo e
        contraste reais do backlight), a partir de **fotos de referência** (do operador ou de manuais) — sem
        logotipos;
      - os comandos do app entram **no lugar das funções equivalentes do rádio**, com o mesmo visual das
        legendas originais: teclas soft/menu do LCD → A/B (MAIN↔SUB), SAT/TRACE, RX ONLY, TIPO, LUZ, AUTO
        (Doppler), CAT, ROTOR/PARAR, SCOPE (waterfall do SDR); ícones do LCD → SAT, AUTO, CAT, ROTOR, DOP, LOS;
        área de memória → nome do satélite + LOS m:ss;
      - o painel/moldura acompanha o formato do rádio (frente compacta do 706, controlador inclinado do 7100) em
        vez do mesmo painel para todos;
      - entregar mockup para aprovação antes de implementar.
      - **Mockup v2 entregue (07/11/2026):** `docs/backlog/display-ic706-ic7100-realista-v2.png` — 706: frente
        compacta e larga, LCD baixo com medidor S/Po no topo, coluna de ícones (FM/SAT/AUTO/VFO A), frequência
        7 seg. com dígitos menores, área de memória (satélite, LOS, TX), página F-1 com legendas sobre F1/F2/F3
        (A/B, SAT, RX ONLY), teclas FUNC/MODE/AUTO/ROTOR/SCOPE/MENU, AF·RF/SQL concêntrico, M-CH, LOCK/TS;
        7100: controlador inclinado (trapézio), LCD de matriz branco com barra de status invertida, medidor S,
        VFO A grande, SUB/TX, abas touch, teclas A/B·SAT·RX ONLY·POWER à esquerda e MENU/AUTO/CAT/ROTOR/TIPO/LUZ
        sob o LCD. Aproximação sem fotos de referência — refinar com fotos do operador. **Aprovado pelo operador
        (07/11/2026): "Ficou bom".**
      - **Mockup de outros modelos (07/11/2026):** `docs/backlog/display-outros-modelos-mockup.png` — estilo
        FT-897/857 (LCD com backlight colorido, 32 cores no 857; linha multifunção A/B/C → A/B, SAT, RX ONLY; teclas
        A/B/C/F), FT-991A (TFT colorido touch com escopo/waterfall do RTL-SDR, abas A/B…MENU), IC-910H (LCD âmbar
        MAIN em cima/SUB embaixo com S-meter por banda, teclas SATELLITE, MAIN/SUB…), IC-9700 (TFT 4,3" MAIN/SUB,
        escopo e waterfall, abas touch). Mesmos comandos do app em todos. **Aprovado pelo operador (07/11/2026):
        "Gostei".**
      - **Escopo/waterfall integrados ao SDR (pedido do operador, 07/11/2026):** nos modelos com tela de escopo
        (estilo FT-991A, IC-9700 e o band scope simples do IC-706MKIIG/IC-7100), o espectro e o waterfall do
        display mostram **os dados reais do RTL-SDR** (mesma FFT do painel SDR, sem segundo fluxo de IQ):
        - centro = frequência de RX corrigida pelo Doppler; marcador vermelho no canal; span conforme o zoom do
          painel SDR (±25/±50/±100 kHz) e alterável pela aba SCOPE;
        - clique/toque no escopo sintoniza (mesma regra do clique no waterfall do painel SDR); filtro do canal
          desenhado como faixa sombreada;
        - velocidade, média, faixa dB e paleta seguem as configurações do waterfall do SDR; atualização limitada à
          taxa da tela para não pesar a CPU;
        - sem RTL-SDR ligado: escopo mostra "SDR desligado" (ou o espectro simulado nunca é usado), sem travar o
          display; ao ligar o receptor, passa a mostrar sozinho;
        - funciona também no display destacado em outro monitor.
    - **FT-847, FT-991A, IC-705, TS-2000:** levantar referências visuais (fotos/manuais) antes dos mockups.
  - Fontes: manuais FT-857/FT-897 (rigpix.com/yaesu/ft857_manual.pdf, rigpix.com/yaesu/ft897_manual.pdf),
    IC-910H (rigpix.com/icom/ic910h_manual.pdf), IC-9700 (icomamerica.com/lineup/products/IC-9700/),
    TS-790 (kenwood.com/i/products/info/amateur/ts790.html; m1abk.blogspot.com/2016/10/ts-790-repair.html),
    IC-706MKIIG (universal-radio.com/catalog/hamhf/3450.html; manualshive IC-706MKIIG p.53),
    IC-7100 (icomamerica.com/lineup/products/IC-7100USA/; manualslib IC-7100 Basic Manual p.11).
  - Novos modelos selecionáveis em Configurações (Tipo de display), além dos atuais (matriz Normal/Negrito, LED 7 seg.,
    LCD 7 seg., Digital, Clássico); complementa o item "teclas TIPO/LUZ e modelos simulando rádios reais".
  - Candidatos (rádios que operam 144/440 em FM e SSB, comuns em satélite): **Yaesu** FT-897/857, FT-817/818,
    FT-991A, FT-847, FT-736R; **Icom** IC-9700, IC-910H, IC-821H, IC-705, IC-7100; **Kenwood** TS-790 (o TS-2000 já é
    a base do layout atual). Escolher com o operador quais entram primeiro (sugestão: FT-897, IC-9700, IC-910H, TS-790).
  - Cada modelo reproduz o **estilo visual** do display (tipo de LCD/cores, disposição dos dígitos, S-meter,
    ícones/indicadores), mantendo as mesmas informações e teclas do Sat Tool (MAIN/SUB, A/B, RX ONLY, TIPO, LUZ,
    LOS m:ss). Sem logotipos nem marcas desenhadas no display; o nome do modelo aparece apenas na lista de
    seleção como referência de estilo (ex.: "Estilo FT-897").
  - **Mockup de cada modelo para aprovação do operador antes de implementar**; renderizadores vetoriais/pixel-perfect
    como os atuais (nítidos em qualquer DPI), com teste de renderização e teclas clicáveis.

- **Seletor de idioma no menu superior (como no PT2VHF APRS Client) + revisão e tradução completa** (registrado em 07/11/2026) — **implementado na v1.7.1**; mensagens de status geradas em tempo de execução (ex.: "Atualizando elementos orbitais…", estados do rotor) ainda só em português
  - Referência enviada pelo operador: menu suspenso no topo da janela, com **bandeira + nome nativo**, igual ao APRS
    Client: Português (Brasil), English, Español, Français, Deutsch, Italiano, 日本語, Polski, Nederlands, 简体中文.
  - Hoje o Sat Tool tem o idioma só em Configurações e `sat_tool/i18n.py` cobre **6 idiomas** (pt-BR, en, es, fr, de,
    it) com ~440 linhas de tradução parcial (muitos textos ainda só em português). Acrescentar **ja, pl, nl e zh-Hans**
    (10 idiomas) e manter o seletor das Configurações sincronizado com o do topo.
  - **Revisar e traduzir tudo**: abas, blocos, botões, tooltips, menus de contexto, diálogos/QMessageBox, mensagens
    de status e de erro, display (indicadores curtos: SAT/AUTO/LOS etc. permanecem como siglas de rádio),
    Configurações (todas as abas), painel SDR/Telemetria/APRS, rotor, avisos de passagem (Hoje/Amanhã já
    traduzidos), popups do satélite e de boas-vindas, painel Web; datas/números no formato do idioma.
  - Troca de idioma **na hora**, sem reiniciar, salva em `settings.json`; padrão = idioma do sistema quando suportado,
    senão pt-BR. Fontes com suporte a japonês/chinês no Windows/Linux/macOS (sem caracteres "tofu").
  - Teste automatizado de cobertura: nenhuma string visível da interface sem tradução nos 10 idiomas; capturas de
    tela por idioma sem textos cortados (alemão/polonês mais longos).

- **Configurações → aba "Aparência": tema do programa (cores, brilho etc.) + configuração do display** (registrado em 07/11/2026) — **implementado na v1.7.1**
  - Nova aba **Aparência** (substitui/absorve a aba "Apresentação" da v1.7.0): a configuração do display
    (tipo, fonte, cor do backlight, prévia ao vivo) é **movida para dentro dela**, junto com idioma/formato de
    frequência e mapa/trajetória que hoje estão em Apresentação.
  - **Ajuste de tema do programa:** temas prontos (escuro atual, escuro alto contraste, claro, noturno vermelho para
    preservar visão noturna) e ajustes finos — cor de destaque, cor de fundo/painéis, **brilho**, **contraste**,
    saturação e tamanho da fonte da interface; prévia ao vivo e botão "Restaurar padrão".
  - Aplicar na hora em toda a janela (folha de estilo gerada a partir do tema), no painel SDR, janelas destacadas e
    diálogos; mapa e display podem acompanhar o brilho (opcional). Salvar em `settings.json`.
  - Garantir legibilidade: contraste mínimo de texto (WCAG AA) checado ao ajustar, sem cores que escondam
    alertas (CAT, PARAR do rotor, avisos de passagem).
  - Testes: troca de tema/brilho sem reiniciar, persistência, restaurar padrão, contraste mínimo, nenhuma
    configuração perdida ao mover o display para a aba Aparência.

- **Acesso pela web de outro computador, como no PT2VHF APRS Client** (registrado em 07/11/2026) — **implementado na v1.7.1** (sem QR code; atualização por polling de 1,5 s)
  - Situação atual (v1.3.18+): painel Web **somente leitura** (mapa, frequências, CAT, telemetria, passagens),
    localhost e LAN opt-in com chave temporária na URL. Ampliar para o mesmo modelo do APRS Client
    (`pt2vhf_aprs/local_server.py`, `lan_access.py`, `web.py`):
  - **Configurações → Geral → Acesso pela rede:** ligar/desligar LAN, porta TCP, lista de **todos os IPv4 da LAN**
    (`lan_ipv4_candidates`) com o endereço pronto para copiar/QR code, botão **"Liberar no firewall do Windows"**
    (regra de entrada só para a porta, perfil privado, com UAC — `request_windows_firewall_rule`), e diagnóstico
    (servidor escutando, regra de firewall presente, último acesso remoto com IP/horário e **navegador remoto ativo
    agora** via heartbeat — `lan_diagnostics`, `note_remote_request`, `mark_remote_web_presence`).
  - **Interface Web completa** no navegador do outro computador (desktop e celular): mapa com trajetória,
    **display do rádio** (mesmos modelos), tabela de passagens com contagem, telemetria orbital, painel SDR/
    telemetria decodificada (APRS), estado do CAT e do rotor; atualização ao vivo (SSE/WebSocket ou polling curto).
  - **Controles remotos opcionais**, desligados por padrão e habilitados explicitamente ("Permitir controle pela
    rede"): selecionar satélite/transponder, Auto CAT liga/desliga, A/B e RX ONLY, rastreamento do rotor e
    **PARAR** do rotor. **Nunca PTT/TX.** Ações exigem sessão autenticada (chave/PIN da estação), registram IP no
    log e respeitam as mesmas travas de segurança da janela local.
  - Segurança: só rede privada (recusar IPs públicos), sem encaminhamento para a Internet, aviso de HTTP sem
    criptografia na LAN, chave renovável, opção de expirar sessões; localhost sempre disponível.
  - Testes: acesso de outro IP da LAN (simulado), firewall (mock), presença remota, recusa de IP público,
    controles bloqueados quando desabilitados, nenhuma rota de PTT.

- **Configurações: menus e campos do tamanho do conteúdo (não esticados na largura toda)** (registrado em 07/11/2026) — **implementado na v1.7.1**
  - Hoje os menus suspensos (ex.: Apresentação → Tipo de display, Fonte, Cor) e os campos de texto/número
    (ex.: Estação → Indicativo, Latitude, Longitude, Altitude, Elevação mínima, Grid Locator; Rotor; Rádio) ocupam
    a largura inteira da janela — um campo de indicativo comporta mais de 300 caracteres.
  - Dimensionar cada controle pelo conteúdo esperado, medido pela fonte/DPI: menus pela opção mais longa + seta;
    indicativo ~12 caracteres; latitude/longitude ~12; locator 10; altitude/elevação/ângulos/segundos/baud/porta
    COM pela maior entrada válida; nomes/URLs/caminhos podem continuar mais largos (com limite).
  - Grade de formulário alinhada (rótulo à esquerda, campo logo ao lado, sobra à direita), sem `stretch` nos
    campos; vale para todas as abas (Apresentação, Estação, Rádio, Rotor, Geral) e diálogos.
  - Limitar também o tamanho de entrada onde fizer sentido (`maxLength`: indicativo, locator).
  - Testes: larguras máximas por tipo de campo em 1366×768 e 1920×1080, DPI 100–200% e idiomas; nada cortado.

- **Display: teclas para alternar o tipo e a cor do backlight; novos modelos simulando rádios reais** (registrado em 07/11/2026) — **implementado na v1.7.1** (TIPO/LUZ, 6 cores e os estilos de rádio acima; VFD e HT de duas linhas não feitos)
  - **Tecla "TIPO"** no próprio display (ao lado de A/B e RX ONLY): cada clique passa para o próximo modelo
    (matriz → LED 7 seg. → LCD 7 seg. → Digital → Clássico → novos modelos…); menu de contexto (clique direito)
    com a lista para escolher direto. Salva a escolha (mesma configuração de Apresentação → Tipo de display).
  - **Tecla "LUZ" (backlight)**: alterna a cor da retroiluminação — âmbar, verde, azul e outras (ex.: branco,
    vermelho, laranja), como a seleção de cor de display de rádios reais; quando o modelo não usa backlight
    (LED/Digital), troca a cor dos segmentos/realce. Salva a escolha; também disponível em Apresentação.
  - Ambas as teclas com tooltip e atalho de teclado; aplicam na hora, sem reiniciar, inclusive no display destacado
    e na prévia das Configurações.
  - **Novos modelos simulando rádios reais** (visual inspirado, sem logotipos, marcas ou nomes de fabricantes na
    tela): por exemplo LCD monocromático com segmentos e ícones fixos de transceptor HF/VHF clássico; LCD
    negativo (texto claro sobre fundo escuro azul/âmbar) de rádios móveis; tela colorida com bandas MAIN/SUB em
    painéis e S-meter analógico (ponteiro); VFD verde-azulado (fluorescente) de rádios antigos; display de
    duas linhas estilo HT/portátil. Cada um com o mesmo estado (`LcdState`), teclas A/B / RX ONLY / TIPO / LUZ
    e o layout MAIN | SUB. Gerar **mockup para aprovação do operador** antes de implementar cada modelo.
  - Testes: ciclo da tecla TIPO e da LUZ (persistência, limites, modelos sem backlight), renderização de todos os
    modelos em larguras/DPI diferentes com teclas clicáveis.


## Detalhamento dos itens resolvidos na v1.7.0

- **Configurações reorganizadas em abas: Apresentação, Estação e Rádio; escolha do tipo de display** (registrado em 06/11/2026)
  - **Aba "Apresentação"** (nova): opção **"Tipo de display"** com os modelos disponíveis — por ora os **dois atuais**:
    (1) display da v1.6.0 (estilo FT-891: RX grande em cima, TX embaixo) e (2) display **estilo TS-2000** (MAIN e
    SUB na mesma linha, mockup aprovado em `docs/backlog/lcd-mockup-ts2000-*.png`). Prever **novos modelos** que o
    operador vai encomendar (arquitetura de "skins"/renderizadores plugáveis, cada um com nome, prévia e as mesmas
    informações de estado). Agrupar aqui as opções visuais: tema âmbar/verde/azul, fonte Normal/Negrito,
    prévia ao vivo do display escolhido. Padrão: estilo TS-2000 com fonte Normal (confirmar com o operador).
  - **Modelos aprovados pelo operador (06/11/2026)** — todos selecionáveis em Apresentação → "Tipo de display",
    com o mesmo layout TS-2000 (MAIN e SUB lado a lado, dígito de 1 Hz menor, S-meter/PO-SWR, indicadores
    incluindo "LOS m:ss", teclas A/B e RX ONLY, estados normal / A/B com ON AIR / Somente RX com TX OFF):
    1. **Matriz de pontos âmbar** — fonte Normal ou Negrito (`docs/backlog/lcd-mockup-ts2000-normal.png`,
       `docs/backlog/lcd-mockup-ts2000-negrito.png`); temas âmbar/verde/azul.
    2. **LED de 7 segmentos âmbar** — fundo escuro fumê, segmentos acesos com brilho suave, apagados quase invisíveis.
    3. **LCD de 7 segmentos âmbar** — segmentos escuros sobre retroiluminação âmbar, apagados levemente visíveis
       (visual do próprio TS-2000).
    4. **Digital (TFT colorido)** — números lisos em fundo azul-escuro, RX verde / TX vermelho, barras em cores
       (verde/amarelo/vermelho), "MHz" e ON AIR em vermelho.
    5. **Clássico v1.6.0** (FT-891, RX em cima / TX embaixo), mantido por compatibilidade.
    Referência dos modelos 2–4: `docs/backlog/display-mockup-led-lcd-digital.png`. Segmentos desenhados por
    polígonos vetoriais (nítidos em qualquer DPI), mesma fonte de estado (`LcdState`) para todos os modelos, e a
    tecla A/B / RX ONLY clicável em todos. Novos modelos encomendados entram como renderizadores adicionais.
  - **Aba "Estação"**: mover para cá as configurações da estação (indicativo, localização/coordenadas, locator,
    altitude, fuso etc.), hoje espalhadas em outras abas.
  - **Aba "Rádio"**: mover para cá os blocos de conexão rádio-CAT (porta/autodetecção, fabricante/modelo, velocidade,
    Auto CAT, diagnóstico, papéis RX/TX, FT-817/rigctld) — e, quando implementado, o rotor pode ficar ao lado.
  - Preservar todos os valores salvos (`settings.json`) e atalhos existentes para as configurações (ex.: botão CAT do
    topo abre direto a aba Rádio); responsividade/DPI das abas conforme itens anteriores.
  - Testes: troca de display aplicada na hora sem reiniciar e persistida; nenhuma configuração perdida após migrar
    de abas; navegação por teclado.

- **Display LCD: tempo restante da passagem corrente** (registrado em 06/11/2026)
  - Durante a passagem (satélite selecionado acima do horizonte), mostrar no display o **tempo restante até o LOS**,
    atualizado a cada segundo, ex.: "LOS 342S" (abaixo de 10 min) ou "LOS 5:42" — mesma fonte de matriz de pontos,
    na linha de indicadores (junto de VIS/EL), seguindo o mockup aprovado e a opção de fonte Normal/Negrito.
  - Fora da passagem: mostrar a contagem até o próximo AOS ("AOS 12:30" / "AOS 1H05") ou nada, sem confundir
    com o LOS; nos últimos 30 s, indicador invertido/piscando discreto.
  - Usar o mesmo LOS da tabela de passagens (fonte única); recalcular ao trocar de satélite, estação ou TLE.
  - Testes: contagem correta em passagem em curso, troca de satélite durante a passagem, transição LOS → próximo
    AOS e relógio do sistema.

- **Controle de rotor Yaesu G-5400B via interface ERC-M (DF9GR, Easy Rotor Control) pela USB** (registrado em 06/11/2026)
  - Equipamento do operador: **G-5400B** (az/el) + **ERC-M by DF9GR** (interface modular 2 eixos; DC 12–14 V,
    USB, RS232, LAN; cabo DB15 → mini-DIN para o controle externo do rotor). Fotos em 05/11/2026.
  - **Ligação somente por USB:** testado pelo operador — a interface é **reconhecida como porta serial (COM)**.
    Usar o protocolo **Yaesu GS-232B (com opção GS-232A)** emulado pelo ERC, direto pela COM, sem exigir Hamlib;
    `rotctld` (Hamlib) como alternativa opcional por TCP.
  - **Configurações → Rotor:** habilitar (desligado por padrão), porta COM (lista + autodetecção sem mover o
    rotor, só leitura de posição `C2`), velocidade, protocolo GS-232A/B, perfil **G-5400B** com limites (elevação
    0–180°, azimute conforme o batente — confirmar no manual), offset/calibração de norte, posição de
    estacionamento, tolerância (ex.: 3–5°) e intervalo mínimo entre comandos (motor lento, sem liga/desliga a cada
    segundo). Não confundir com as portas CAT (a varredura CAT não deve aceitar o ERC).
  - **Leitura contínua** da posição real (az/el) exibida no display/telemetria e no mapa (marca da antena ao lado do
    satélite), com erro de apontamento.
  - **Rastreamento por passagem**, ativado explicitamente pelo operador (botão/menu da passagem): pré-posicionar no
    azimute do AOS minutos antes; acompanhar durante a passagem coordenado com o Auto CAT/Doppler; estacionar no
    LOS. **Modo flip** (el 0–180°) para passagens que cruzam o batente: az+180° e el 180−el, evitando giro completo.
  - **Segurança:** botão **PARAR** sempre visível (GS-232 `S`); nenhum movimento por simples seleção de satélite;
    watchdog que para o rotor em perda de comunicação, erro ou fechamento do programa; respeitar limites
    mecânicos e horizon mask; log auditável dos comandos.
  - Testes: simulador GS-232 (leitura, movimento, stop, timeout), cálculo de flip e limites, passagens sobre o
    norte/sul, e homologação com o G-5400B + ERC-M reais.

- **OTA automático, sem perguntar, assim que houver versão nova (opção em Configurações; ligado por padrão)** (registrado em 06/11/2026)
  - Nova opção em Configurações: **"Atualizar automaticamente"** (Sim/Não), **Sim por padrão** em instalações novas e
    nas existentes ao migrar (salva em `settings.json`).
  - Com "Sim": ao detectar versão nova em `https://www.pt2vhf.com/update.php?product=sat` (início e verificação
    periódica), baixar em segundo plano, conferir SHA-256 e aplicar **sem o popup "Atualizar agora/Depois"**;
    com "Não": manter o fluxo atual (popup + botão do topo).
  - Segurança operacional: **não interromper operação em curso** — adiar a aplicação durante passagem visível
    com CAT/SDR ativo, TX/PTT, gravação ou telemetria em andamento; aplicar no próximo intervalo livre ou ao fechar
    o programa. Aviso discreto (bandeja/barra de status) "Atualizando para vX.Y.Z…" e resultado no próximo início.
  - Windows (Setup e Portátil) aplica sozinho; Linux/macOS: baixar e avisar (sem instalador automático), salvo
    implementação futura.
  - Contagem no site continua **uma vez por download** (`download.php`); falha no download/validação não repete em
    laço (backoff) e nunca bloqueia o uso do programa.
  - Testes: padrão ligado, opção desligada mantém o popup, adiamento durante passagem/TX, um único download por
    versão, migração de configurações antigas.

- **Telemetria orbital: velocidade radial em km/h** (registrado em 06/11/2026)
  - Hoje o campo "Velocidade radial" é exibido em **m/s** (`'radial_m_s': f"{...:+.1f} m/s"`). Passar a mostrar em
    **km/h** (×3,6), com sinal (+ afastando / − aproximando) e separador de milhar conforme o idioma,
    ex.: "−24.480 km/h"; tooltip com o valor em m/s e a explicação do sinal.
  - Apenas exibição: o cálculo Doppler continua usando `radial_m_s` internamente, sem alteração.
  - Mesmo formato no painel Web/LAN e na exportação, mantendo a chave numérica original para compatibilidade.
  - Testes: conversão e formatação (positivo, negativo, zero) e Doppler inalterado.

- **Informações de CAT na parte inferior da aba Operação: ocultas por padrão** (registrado em 06/11/2026)
  - O bloco inferior ("RÁDIO REAL (CAT) · FA/FB/FC/MD", status do Auto CAT e botão "Diagnosticar comunicação
    CAT") fica **recolhido por padrão** para não poluir a tela; o display LCD e o botão CAT do topo continuam
    mostrando o essencial.
  - Mostrar/ocultar por um controle discreto (seta "Detalhes CAT ▸/▾" ou menu de contexto do display), com a
    escolha salva em `settings.json`; o espaço liberado vai para passagens/mapa.
  - Erros e bloqueios importantes de CAT (porta indisponível, SAT OFF, CTRL em SUB) continuam visíveis mesmo com
    o bloco oculto (aviso no display/botão CAT ou tooltip), e o diagnóstico segue acessível.
  - Testes: padrão oculto em instalação nova, persistência da escolha, alerta de erro visível com o bloco oculto.

- **Bloco "Passagens do satélite selecionado": sempre justificado, sem barra de rolagem horizontal** (registrado em 06/11/2026)
  - A tabela deve ocupar exatamente a largura do bloco (colunas justificadas/fixas), **sem barra de rolagem
    inferior**, e mostrar **sempre todos os campos** (AOS, TCA, LOS, Duração, Máx °, Qualidade, Modos) sem cortar
    nem elipsar textos.
  - A largura mínima do bloco passa a ser a soma das larguras necessárias às colunas (medida pela fonte/DPI);
    se faltar espaço, **o mapa cede largura** (splitter/layout horizontal com prioridade para a tabela), em vez de
    a tabela ganhar rolagem horizontal (`ScrollBarAlwaysOff` na horizontal).
  - Recalcular ao redimensionar a janela, mudar idioma/fonte/DPI e ao abrir/fechar/destacar o painel SDR;
    rolagem vertical continua permitida quando houver muitas passagens.
  - Testes: 1280×720, 1366×768 e 1920×1080, normal/maximizada, DPI 100–200%, nomes de modos longos; verificar
    ausência da barra horizontal e todas as colunas visíveis por inteiro.

- **Display LCD (v1.6.0): pixels defeituosos, tecla A/B sem efeito e layout das frequências** (registrado em 06/11/2026)
  - **Pixels defeituosos:** a matriz de pontos apresenta pontos falhos/irregulares. Revisar a fonte 5×7 (glifos com
    pontos faltando ou sobrando), o arredondamento das posições dos pontos (usar grade inteira, sem acumular
    frações por escala/DPI) e o antialiasing; conferir em DPI 100/125/150/200% e nos temas âmbar/verde/azul.
  - **Clicar para inverter TX↔RX não funcionou:** a tecla A/B (MAIN↔SUB) não teve efeito no uso real. Verificar se o
    clique chega ao `swap_clicked` (área clicável da tecla), as condições que bloqueiam a troca (CAT conectado,
    SAT ON, sem PTT) e a mensagem mostrada quando bloqueada; conferir o comando `SA` (P3) e o readback no
    TS-2000 físico; o display deve refletir a orientação real lida do rádio. Sem CAT, inverter ao menos a
    exibição/atribuição RX/TX do display.
  - **Layout como o display do TS-2000:** mostrar as **duas frequências na mesma linha**, lado a lado
    (MAIN à esquerda, SUB à direita, cada uma com o rótulo RX/TX e modo), e não uma embaixo da outra; manter
    S-meter/elevação e indicadores (SAT, AUTO, Doppler, potência, SWR) em linha abaixo; tamanho dos dígitos
    legível nas duas frequências, sem cortar em 1366×768.
  - **Mockup aprovado pelo operador (06/11/2026):** `docs/backlog/lcd-mockup-ts2000-normal.png` e
    `docs/backlog/lcd-mockup-ts2000-negrito.png` — MAIN à esquerda e SUB à direita na mesma linha (etiquetas
    MAIN/SUB + RX/TX + modo), dígito de 1 Hz menor, S-meter sob o lado RX e PO/SWR sob o lado TX, linha de
    indicadores (SAT, CAT, AUTO, DOP, VIS, EL, MAIN<>SUB, TX ON) e teclas A/B e RX ONLY à direita; Somente RX
    mostra "TX OFF" e frequência apagada; em telas estreitas os dígitos diminuem mantendo a disposição.
    Pontos sempre em grade inteira de pixels (causa provável dos "pixels defeituosos": posições fracionárias),
    pontos grandes com só 1 px físico de separação e pontos apagados mais claros.
  - **Fonte do display configurável em Configurações** (registrado em 06/11/2026): opção "Fonte do display"
    com **Normal** (traço de 1 ponto, mockup "normal") e **Negrito** (traço de 2 pontos, matriz 6×7, mockup
    "negrito"); **Normal por padrão**; salva em `settings.json`, aplicada na hora sem reiniciar; vale também
    para o display destacado e os temas âmbar/verde/azul.
  - Testes: renderização sem pontos falhos (comparação de imagem/grade), clique na tecla A/B com CAT simulado
    (SA P3 + readback) e caso bloqueado com aviso, layout lado a lado em larguras pequenas e grandes.

## Detalhamento dos itens resolvidos na v1.6.0 (e anteriores)

- **Clique direito numa passagem: agendar avisos (30 min e 30 s antes)** (registrado em 06/11/2026)
  - Menu de contexto na linha da tabela de passagens: "Avisar 30 minutos antes", "Avisar 30 segundos antes",
    "Avisar nos dois" e "Remover avisos desta passagem" (antecedências editáveis no próprio menu/diálogo).
  - Funciona para **qualquer satélite/passagem da lista**, não só o satélite selecionado, e com o programa minimizado.
  - Aviso de 30 min: notificação discreta (popup não modal + bandeja do sistema) com satélite, AOS, Máx °,
    duração, qualidade e botão "Selecionar satélite".
  - Aviso de 30 s: reutiliza o popup de contagem regressiva com som do AOS (v1.3.18), sem roubar foco.
  - Linha com aviso agendado ganha ícone de sino; avisos salvos em `settings.json` (sobrevivem a reiniciar)
    e removidos automaticamente após o LOS; se a órbita for recalculada e o AOS mudar, o aviso acompanha a
    nova previsão da mesma passagem.
  - Testes: agendar/remover, disparo único por passagem, persistência após reiniciar, passagem já iniciada.

- **Tabela de passagens: AOS como "hoje/amanhã/DD/MM/AA" + hora; TCA e LOS só com horário** (registrado em 06/11/2026)
  - AOS: "Hoje 16:32", "Amanhã 05:52" ou "DD/MM/AA HH:MM" para as demais datas (fuso local); TCA e LOS: só
    "HH:MM" (sem data repetida). Se a passagem cruzar a meia-noite, LOS mostra "HH:MM (+1)".
  - Cabeçalhos "AOS", "TCA", "LOS" (o "local" vai para o tooltip), liberando largura para as demais colunas
    (complementa o item da largura otimizada das colunas).
  - Tooltip de cada célula com data/hora completas local e UTC; ordenação continua pela data real.
  - Mesmo formato no popup do satélite (próxima passagem) e no painel Web; textos "Hoje/Amanhã" traduzidos
    nos idiomas da interface.
  - Testes com datas de hoje, amanhã, depois de amanhã e passagem cruzando meia-noite.

- **Confirmar que cada OTA conta um download no site** (registrado em 06/11/2026)
  - Desenho atual (análise do código): o updater baixa `https://www.pt2vhf.com/downloads/sat-tool/<arquivo>` com
    um único `GET` sem `Range` nem `HEAD` prévio; o `.htaccess` reescreve para `download.php?product=sat&file=…`,
    que **conta +1 por GET** na categoria do arquivo (win-setup-x64, win-portable-x64…) e serve o EXE remontado.
    Teste local (servidor PHP) da v1.5.0 já mostrou o contador subindo. Linux/macOS: o aviso abre a página e o
    download pelo botão da tabela também passa pelo `download.php`.
  - A confirmar em produção (www.pt2vhf.com): ler `download.php?mode=stats` antes/depois de um OTA real do
    Windows (Setup e Portátil) e verificar +1 exatamente.
  - Riscos a cobrir: download interrompido e repetido pelo app conta de novo (aceitável? marcar retentativas com
    um parâmetro para não recontar); antivírus/proxy que fazem pré-busca (HEAD/GET extra); falha do contador
    nunca pode bloquear a atualização.
  - Teste automatizado no site: GET pelo caminho `/downloads/sat-tool/…` conta 1; HEAD/Range contam 0; e no
    app: o updater faz exatamente um GET por atualização.

- **P0 · OTA não conclui: baixa, fecha o programa, começa a instalar e não termina** (registrado em 06/11/2026)
  - Fluxo atual: `updater.download_update` (SHA-256 ok) → `launch_staged_update` copia `apply-update.ps1` para o
    temp e o executa → espera o PID do app sair → `Start-Process Setup.exe /SILENT /SUPPRESSMSGBOXES /NORESTART -Wait`
    → reabre o app. Erros vão para `%TEMP%\PT2VHF-Sat-Tool-update-error.txt` (pedir ao operador).
  - Hipóteses a verificar:
    - processos filhos ainda vivos após fechar o app (**QtWebEngineProcess.exe** do mapa, PowerShell/serial)
      travando arquivos em `_internal`; o script só espera o PID principal e o Inno (`CloseApplications=yes`
      com `/SUPPRESSMSGBOXES`) falha ou fica aguardando;
    - `PrivilegesRequired=lowest`: instalação antiga em "Arquivos de Programas" (admin) × atualização por
      usuário em outro diretório, ou UAC escondido atrás de janelas em modo silencioso;
    - tarefas novas do instalador (driver RTL-SDR via wdi-simple, `RequireAdministrator`) disparando em
      atualização — já protegidas por `Check: not WizardSilent`, confirmar;
    - antivírus bloqueando o Setup baixado no temp; código de saída do Setup não registrado.
  - Correções:
    - esperar também os processos filhos (árvore do PID) e aguardar arquivos destravados antes do Setup;
    - Setup com `/VERYSILENT /SP- /CLOSEAPPLICATIONS /LOG="%TEMP%\PT2VHF-Sat-Tool-setup.log"` e o mesmo diretório da
      instalação atual (`/DIR=`), registrando o código de saída;
    - janela pequena de progresso ("Atualizando PT2VHF Sat Tool…") em vez de tudo oculto, com mensagem final
      de sucesso/erro e link para baixar manualmente em www.pt2vhf.com/sat;
    - relançar o app sempre (mesmo em erro) e mostrar no próximo início o resultado da última atualização;
    - portátil: mesma espera da árvore de processos antes de substituir o EXE.
  - Teste: atualização simulada de versão N para N+1 em Windows 10/11 (instalação por usuário e por máquina),
    com o mapa aberto, verificando conclusão, relançamento e logs.
  - **Causa confirmada (06/11/2026):** `docs/backlog/ota-processos-abertos-qtwebengine.png` — instalando à mão, o
    Setup v1.5.0 lista "PT2VHF-Sat-Tool" e **dois "QtWebEngine internal process"** ainda usando os arquivos.
    Em modo silencioso esse aviso fica oculto e a instalação não conclui.
    - Ao fechar o app: encerrar de forma ordenada o mapa (QWebEngineView/página: `setPage(None)`, `deleteLater`,
      perfil fechado), SDR, KISS, web LAN, timers e threads; garantir saída do processo (fallback com `os._exit`
      após timeout) e que nenhum `QtWebEngineProcess.exe` sobreviva.
    - `apply-update.ps1`: esperar a árvore de processos e, se após o prazo restarem `QtWebEngineProcess.exe`
      **da pasta do Sat Tool**, encerrá-los antes do Setup (nunca processos de outros programas).
    - Inno Setup: `AppMutex` do app (detectar instância aberta) e `CloseApplicationsFilter=*.exe,*.dll,*.pak,*.dat`
      para listar/fechar também os processos do QtWebEngine; em atualização silenciosa, fechar automaticamente.
    - Verificar também a instalação manual: "Automatically close the applications" deve concluir sem erro.

- **Tabela de passagens: distribuir a largura das colunas de forma otimizada** (registrado em 06/11/2026)
  - Imagem: `docs/backlog/passagens-largura-colunas.png` — AOS/TCA/LOS/Duração/Máx ° espremidas à esquerda e
    a coluna "Modos" ocupando todo o resto, com muito espaço vazio.
  - Distribuir a largura disponível entre todas as colunas: AOS/TCA/LOS com a mesma largura, Duração/Máx °/
    Qualidade proporcionais ao conteúdo, Modos com largura limitada ao texto (sem esticar sozinha); o espaço
    que sobrar é repartido proporcionalmente (texto centralizado), sem rolagem horizontal.
  - Recalcular ao redimensionar a janela/divisor, ao mudar de satélite (modos mais longos) e com DPI 100–200 %;
    em painel estreito, abreviar cabeçalhos ("AOS", "TCA", "LOS") antes de cortar dados; tooltip com o texto completo.
  - Mesmo critério para a coluna Qualidade (estrelas cheias) e no painel Web.
  - Teste de layout: nenhuma coluna com espaço vazio > X % da largura e nenhuma célula cortada em 1280–1920 px.

- **Estrelas de qualidade: só estrelas cheias amarelas** (registrado em 06/11/2026)
  - Hoje `PassQuality.label` mostra cheias + vazias ("★★★☆☆"). Mostrar **apenas estrelas cheias amarelas**:
    1 a 5 "★" conforme a nota (quanto melhor, mais estrelas), sem "☆".
  - Alinhar à esquerda/centro de forma que a quantidade seja fácil de comparar entre linhas; manter o tooltip
    com os motivos e "Qualidade N/5".
  - Aplicar igual na tabela de passagens, no popup do satélite e no painel Web.
  - Ajustar testes que esperam "★★★★★"/"☆".

- **Modo "Somente RX"** (registrado em 06/11/2026)
  - Opção (seletor no display/aba Operação e em Equipamentos RX/TX) para operar só em recepção — escuta,
    telemetria, beacons, SSTV/APRS da ISS — sem nenhum uplink.
  - Com "Somente RX": o display mostra **apenas a frequência de RX** do satélite, com Doppler, no modo do
    canal/transponder escolhido (FM, USB/LSB, CW, dados/AFSK/GMSK → modo de recepção adequado); a linha de TX,
    o par linear e indicadores de TX somem; a lista de serviços inclui também canais só de downlink
    (beacons/telemetria) e prioriza-os.
  - RX por **SDR** (receptor embutido, waterfall e decodificação conforme o pipeline) ou por **CAT** (TS-2000,
    FT-817/818, rigctld): no CAT, sintoniza só a banda/VFO de recepção, **sem ativar SAT, sem escrever FB/uplink
    e sem PTT**; no TS-2000 funciona inclusive com SAT OFF (só FA/MAIN).
  - Auto CAT/Doppler continuam valendo para o RX; a escolha fica salva e é indicada no topo ("RX ONLY").
  - Testes: rádio simulado confirmando que nenhum comando de TX/uplink é enviado; SDR acompanhando o
    downlink; troca entre modos RX/TX e Somente RX sem perder o satélite/canal.

- **Linha da trajetória passada ("Passado reconstruído") não aparece mais no mapa** (registrado em 06/11/2026)
  - Imagem: `docs/backlog/orbita-sem-passado-v1.4.png` (ISS; só aparecem as linhas tracejadas "Futuro
    previsto"; a linha contínua "Passado reconstruído" da legenda sumiu nas últimas versões).
  - Pistas: padrão `trail_direction = "Futuro"` em `config.py` (com "Futuro" o passado não é calculado em
    `track_period_bounds`); verificar se uma versão recente trocou o padrão/ migrou a preferência do operador,
    se `track_past` chega vazio ao `updateOrbit`, e se a linha é desenhada mas fica invisível
    (`.track-history` com opacidade .62 por baixo do tracejado).
  - Correção: padrão **"Ambos"** (passado contínuo + futuro tracejado), sem sobrescrever escolha explícita
    salva; legenda só mostra os itens realmente desenhados; passado com cor/espessura distinguível do futuro.
  - Junto do item "Revisar as linhas das órbitas no mapa"; teste com payload real (passado e futuro não vazios).

- **Display LCD: parâmetros do rádio lidos via CAT (sinal, SWR, potência etc.)** (registrado em 06/11/2026; complementa o display âmbar)
  - Mostrar no display, como no painel de um rádio, o que o TS-2000 informa por CAT — **somente leitura**,
    sem alterar ajustes e sem PTT:
    - **S-meter** MAIN e SUB (`SM0;`/`SM1;`) em barra segmentada com escala S1–S9/+20/+40/+60;
    - em transmissão: **potência de saída / SWR / ALC / COMP** (`RM;` com o medidor selecionado, `PC;` ajuste
      de potência), destacando SWR alto;
    - estado TX/RX (`IF;`), SAT ON/OFF e TRACE, VFO/memória, modo por banda (`MD;`);
    - ajustes úteis: AF/RF gain (`AG;`, `RG;`), squelch (`SQ;`), pré-amplificador (`PA;`), atenuador (`RA;`),
      NB/NR, largura de filtro (`FW;`), IF shift, AGC, tom/CTCSS quando disponível.
  - Atualização sem prejudicar o Auto CAT homologado: leituras extras em baixa prioridade e cadência menor
    (ex.: S-meter 2–4 Hz, demais a cada 2–5 s), nunca intercaladas com as escritas FA/FB do Doppler;
    sem leitura recente, o campo mostra "—" (não valor antigo).
  - FT-817/818 e rigctld: mostrar o que cada protocolo oferecer (FT-817: S-meter em RX e
    potência/SWR/ALC em TX pelos comandos de leitura de status; rigctld: `l STRENGTH`, `l SWR`,
    `l RFPOWER`); SDR: nível do sinal do próprio SDR.
  - Escolher no display quais indicadores aparecem (compacto × completo).
  - Testes com rádio simulado respondendo cada comando e com falhas parciais; validação no TS-2000 físico.

- **Display LCD: botão para inverter TX/RX (MAIN/SUB)** (registrado em 06/11/2026; complementa o item do display âmbar)
  - Botão no próprio display (estilo tecla "A/B" do FT-891) que troca os papéis: qual banda do TS-2000 recebe
    (MAIN/FA) e qual transmite (SUB/FB), e o que o display mostra em cada linha.
  - Uso: satélites cujo uplink/downlink ficam invertidos em relação ao padrão do rádio, troca rápida de banda
    sem reconfigurar o transponder, e o caso já registrado de "orientação invertida MAIN/SUB".
  - TS-2000: aplicar com os comandos de banda/VFO do modo SAT só com SAT ON e somente fora de transmissão;
    confirmar por readback FA/FB; nunca acionar PTT. Rádios sem modo SAT (FT-817/rigctld): trocar os
    equipamentos/VFOs de RX e TX. SDR: só o rótulo/papel (o SDR continua sendo RX).
  - Estado visível no display (etiqueta invertida "MAIN↔SUB"), persistido por satélite, com tooltip e
    confirmação na primeira vez; o Auto CAT continua corrigindo o Doppler nas bandas trocadas.
  - Testes com rádio simulado (comandos e readback) e validação física no TS-2000.

- **Revisar as linhas das órbitas no mapa** (registrado em 06/11/2026; aguardando captura do operador com o problema observado)
  - Conferir no mapa vetorial (`map.html`, `ground_track_between`, `track_cache`, `footprint`):
    - quebra na linha de data (±180°): sem traços atravessando o mapa inteiro nem lacunas;
    - suavidade: amostragem suficiente (hoje até 220 pontos por trecho) para curvas sem "quinas", inclusive em 24 h;
    - passado × futuro: cores/estilos coerentes com a legenda, trecho contínuo no ponto atual do satélite,
      sem sobreposição confusa quando "Ambos" ou períodos longos (várias voltas);
    - período da trajetória (Configurações → Mapa e trajetória) respeitado após trocar de satélite e no zoom;
    - cobertura (footprint) perto dos polos e cruzando ±180°;
    - atualização: linhas recalculadas ao trocar satélite/estação, sem ficar a órbita do satélite anterior.
  - Opções a avaliar: marcar AOS/LOS da próxima passagem sobre a linha, setas de sentido, espessura/cores mais
    legíveis no tema escuro.
  - Validar com capturas de ISS (51,6°), satélite polar (SO-50/AO-91) e AO-7, em 2 h, 10 h e 24 h.

- **Telemetria e waterfall em janelas destacáveis; conteúdo dos pacotes APRS decodificado** (registrado em 06/11/2026)
  - **Telemetria** e **waterfall** podem ser abertos cada um em **janela própria (popup destacável)**,
    redimensionável, movível para outro monitor, sempre-no-topo opcional; posição/tamanho lembrados;
    "reacoplar" devolve ao painel SDR. Independentes entre si (dá para ver os dois lado a lado).
  - **Conteúdo dos pacotes APRS** (ISS/digipeaters, SO-50 não; satélites com APRS/AX.25): além da linha TNC2,
    mostrar os campos decodificados de forma legível:
    - origem/destino/caminho (digipeater usado, ex.: ARISS, RS0ISS*), horário UTC/local;
    - posição (lat/lon, Maidenhead, distância e azimute até a sua estação) e símbolo APRS;
    - mensagem/destinatário/ID e ACK, status, objeto/item, telemetria APRS (T#… valores/canais),
      clima, Mic-E, comentário;
    - opção de mostrar no mapa as estações ouvidas via satélite (marcadores com o indicativo).
  - Painel de detalhe ao selecionar um pacote (campos + hex + texto bruto) e filtros (só APRS, só o satélite
    atual, por indicativo); exportação CSV/JSON mantendo o log atual.
  - Reaproveitar o parser APRS do PT2VHF APRS Client (aprslib) quando possível.
  - Testes com quadros APRS reais (posição sem/compressa, Mic-E, mensagem, telemetria) e GUI destacada.

- **Frequências num "LCD de rádio" âmbar, de matriz de pontos (estilo Yaesu FT-891)** (registrado em 06/11/2026)
  - Referência: `docs/backlog/referencia-lcd-ft891.webp` (painel do FT-891: frequência grande em pixels,
    linha secundária menor, rótulos invertidos "A"/"USB", barra de S-meter e menu de teclas).
  - Substituir os blocos "RX / DOWNLINK" e "TX / UPLINK" (Satélite · Frequências) por um **display LCD
    simulado**: fundo âmbar com leve gradiente/retroiluminação, pixels escuros, **fonte de matriz de pontos
    (bitmap), não de 7 segmentos**, com a grade de pixels levemente visível.
  - Layout inspirado no FT-891:
    - linha principal grande: **RX (downlink)** com etiqueta invertida "RX" e o modo (FM/USB/LSB/CW);
    - linha secundária menor: **TX (uplink)** com etiqueta "TX" e modo;
    - barra estilo S-meter mostrando **elevação** (ou nível do SDR/S-meter do CAT quando disponível);
    - linha inferior com indicadores invertidos: Doppler (±Hz), SAT, CAT/SDR, AUTO, visível/abaixo do horizonte.
  - Dígitos com casas de 10 Hz como no rádio (ex.: 435.637.71), separadores de MHz/kHz, dígito de 1 Hz menor.
  - Implementação: widget Qt próprio (QPainter) com fonte bitmap embutida (sem dependência externa), escala
    nítida por DPI, mantendo os mesmos dados/atualização de hoje; texto acessível no tooltip; tema alternativo
    (âmbar padrão, opcional verde/azul) nas Configurações.
  - Compacto: altura menor que os dois cartões atuais (ajuda nos itens de espaço da aba Operação).
  - Validar captura em 1366×768 e 1920×1080, DPI 100–200 %, e leitura a distância.

- **SDR religa sozinho depois de desligado** (registrado em 06/11/2026, v1.5.0)
  - Relato: desligo o SDR (botão "SDR") e, ao clicar de novo no mapa, ele volta a ligar.
  - Causa provável: `SdrPanel.detect()` roda a cada 5 s e, com `rx_device == "SDR"` e `sdr_autostart`,
    chama `start_sdr()` sempre que o receptor não está rodando — não distingue "parado pelo operador"
    de "ainda não iniciado". (O clique no mapa provavelmente só coincide com o ciclo de detecção.)
  - Correção: desligar pelo botão grava a intenção (`sdr_user_stopped`, persistida até o operador religar);
    a detecção periódica só inicia automaticamente na abertura do programa ou quando o dongle é
    reconectado, nunca depois de um desligamento manual; tooltip do botão SDR mostra "desligado pelo
    operador · clique para ligar".
  - Teste: parar o receptor, rodar vários ciclos de detecção e cliques/seleções no mapa → continua parado.
  - **Novo relato (06/11/2026):** desligo o SDR e, ao clicar no botão **"SDR" do topo** (mostrar/ocultar o
    painel), ele liga de novo. Mesma causa (autostart na detecção periódica) e mais um problema de interface:
    há **dois botões chamados "SDR"** com funções diferentes — o do topo mostra/oculta o painel e o do painel
    liga/desliga o receptor.
    - Mostrar/ocultar o painel **nunca** altera o estado do receptor (teste dedicado).
    - Diferenciar os botões: topo "Painel SDR" (ícone de painel, mostra se o receptor está ligado pela cor) e,
      no painel, "Receptor: LIGADO/DESLIGADO" com cor e texto explícitos.

- **Passagens e telemetria "encavaladas", sem como aumentar a altura dos blocos** (registrado em 06/11/2026, v1.5.0)
  - Na coluna direita da aba Operação, "Passagens do satélite selecionado" e "Telemetria orbital" disputam a
    altura (agravado pela barra Janela/Ordenar e pela coluna Qualidade da v1.5.0) e o painel SDR acoplável
    reduz ainda mais; linhas e textos se sobrepõem e não há divisor para redimensionar.
  - Colocar os dois blocos num **QSplitter vertical** com alça visível, altura mínima calculada pela fonte
    (cabeçalho + ≥3 linhas de passagens; 5 linhas de telemetria) e proporção lembrada entre sessões.
  - Barra Janela/Ordenar compacta (na linha do título) para não roubar altura; rolagem interna quando faltar espaço,
    nunca sobreposição.
  - Opção de recolher a telemetria (ou a lista) com um clique e de destacar a lista de passagens em janela própria.
  - Validar com capturas em 1280×720, 1366×768 e 1920×1080, com e sem o painel SDR aberto, DPI 100–150 %.
  - **Confirmado pelo operador (06/11/2026):** com o painel SDR minimizado/oculto as passagens ficam corretas;
    o problema é a altura tomada pelo dock SDR. Além do divisor: dock SDR com altura inicial menor e lembrada,
    opção de abrir o SDR como janela flutuante ou em aba própria, e altura mínima da coluna direita
    respeitada antes de o dock crescer.

- **SDR: squelch sem efeito, áudio entrecortado; ajustes do waterfall** (registrado em 06/11/2026, v1.5.0)
  - **Squelch não funciona.** Hoje compara a potência média do canal (`level_db`, bloco de 0,1 s) com o
    controle de -120 a 0 dB. Em FM a potência quase não muda entre ruído e sinal (limitador), e a escala
    não corresponde ao que o medidor mostra. Corrigir:
    - FM: squelch por ruído (energia acima de ~5 kHz no áudio demodulado / SNR), como nos rádios;
    - SSB/CW: squelch por SNR do canal em relação ao piso de ruído estimado no waterfall;
    - controle em escala relativa (0–100 % ou dB acima do ruído) com marca do nível atual no medidor,
      histerese e abertura/fechamento suaves (sem picotar a cada bloco).
  - **Áudio entrecortado.** Hipóteses a verificar com RTL-SDR real: drenagem do áudio no timer da GUI
    (40 ms) concorrendo com waterfall/mapa/tick; fila limitada (`deque(maxlen=50)`) descartando blocos;
    buffer do QAudioSink pequeno; diferença de relógio entre o RTL-SDR e a placa de som (deriva de ppm);
    decodificador AFSK em Python na thread de recepção.
    - Correção: buffer circular com jitter buffer (~250–400 ms) alimentando o QAudioSink em modo pull
      (sem depender do timer da GUI), reamostragem adaptativa para compensar a deriva, contador de
      underrun/overrun no diagnóstico e decodificação em thread separada.
  - **Waterfall:** controles de **velocidade** (linhas por segundo / média), **altura na tela**
    (divisor arrastável entre controles e waterfall, lembrado entre sessões) e **largura da banda**
    exibida e do **filtro de recepção** (arrastar as bordas do filtro no waterfall ou seletor por modo:
    FM 6–16 kHz, SSB 1,8–3,6 kHz, CW 200–1000 Hz).
  - Testes: squelch abre/fecha com sinal sintético e ruído; áudio contínuo por 10 min sem underrun com
    fonte simulada e GUI ocupada; validação com RTL-SDR real.

- **Aviso sonoro de AOS 10 s antes, com contagem regressiva em popup** (registrado em 05/11/2026)
  - Hoje existe o alerta "Avisar 30 segundos antes da entrada do satélite selecionado"
    (Configurações; diálogo "Alerta de aproximação — AOS" com `QApplication.beep()`).
  - Novo comportamento: 10 s antes do AOS abrir um popup não modal com contagem regressiva
    10 → 0 atualizada a cada segundo (satélite, AOS local, azimute de entrada, Máx °) e um
    bipe por segundo, com som distinto no AOS; fechar sozinho alguns segundos depois do AOS.
  - Som audível em Windows, Linux e macOS (`QApplication.beep` pode ficar mudo: avaliar
    QSoundEffect/WAV embutido); botão "Silenciar" no popup e opção de antecedência
    (padrão 10 s) e de som nas Configurações; não roubar foco nem disparar duas vezes por passagem.

- **Passagens 36 h — remover a coluna Satélite (redundante)** (registrado em 05/11/2026)
  - Imagem: `docs/backlog/passagens-coluna-satelite-redundante-v1.3.16.png`.
  - A tabela só lista passagens do satélite escolhido no seletor "Satélite" do topo; repetir o nome
    em cada linha gasta largura e força quebras ("RS-44 & BREEZE-KM R/B" em três linhas).
  - Colunas: AOS, TCA, LOS, Duração (item acima), Máx °, Modos; o nome pode ir no título do painel
    ("PASSAGENS · RS-44 · 36 H") ou no tooltip. Manter duplo clique na linha funcionando.
  - Ajustar testes que verificam 6 colunas / coluna 0 elástica.

- **Topo da aba Operação — reduzir espaço desperdiçado** (registrado em 05/11/2026)
  - Indicador CAT: trocar o botão largo "● RÁDIO DESCONECTADO / ! CAT DESCONECTADO / ERRO" por um
    ícone compacto "CAT" em verde (conectado) ou vermelho (desconectado/erro), mantendo o clique para
    conectar/desconectar e o detalhe no tooltip.
  - "DATA/HORA UTC": fonte menor (hoje 17 px, negrito, largura mínima 235 px).
  - Bloco SATÉLITE · FREQUÊNCIAS: RX/DOWNLINK e TX/UPLINK com fonte menor e menos altura,
    liberando espaço vertical para mapa e passagens.
  - Validar com captura de tela em 1366×768 e 1920×1080.

- **Passagens 36 h — coluna com a duração da janela (LOS − AOS)** (registrado em 05/11/2026)
  - Nova coluna "Duração" na tabela "Passagens do satélite selecionado · 36 h", entre LOS e Máx °,
    no formato mm:ss (ou h:mm:ss se passar de 1 h), calculada de `los - aos` de cada passagem.
  - Tooltip e alinhamento iguais às demais colunas de horário; incluir no teste de layout.

- **Passagens 36 h — fontes "colapsadas" após a v1.3.16** (registrado em 05/11/2026)
  - Com as colunas Satélite/Modos em `Stretch` e datas em uma linha, o texto da tabela ficou
    comprimido/cortado (cabeçalhos AOS/TCA/LOS e células com fonte apertada).
  - Revisar tamanho da fonte, altura das linhas (`resizeRowsToContents`), padding das células e
    largura mínima das colunas de horário para o texto não ficar espremido nem cortado em
    janelas normais; validar com captura de tela em 1366×768 e 1920×1080.
  - Reforço (05/11/2026, monitor pequeno): `docs/backlog/fontes-colapsadas-monitor-pequeno-v1.3.16.png`.
    - Cabeçalhos "AOS/TCA/LOS local" cortados na segunda linha (altura fixa de 36 px no cabeçalho).
    - Nome "RS-44 & BREEZE-KM R/B" quebrando em três linhas e Modos "CW/FM/SSB" em duas.
    - Telemetria orbital: valores (−52,4°, 230,2°, +1726,9 m/s…) cortados na vertical — linhas
      com altura menor que a fonte; também afeta a aba inteira em resoluções baixas.
    - Ajustar alturas mínimas pelo `fontMetrics` em vez de valores fixos; testar em 1280×720 e 1366×768.

## v1.3.16 — backlog resolvido + Linux e macOS (04/11/2026)

- **ISS, SO-50, IO-86, AO-7, FO-29, RS-44 e SONATE-2 habilitados por padrão, inclusive em instalações existentes** (concluído na v1.3.16; registrado em 04/11/2026)
  - Lista padrão: ISS 25544, SO-50 27607, IO-86 40931, AO-7 7530, FO-29 24278, RS-44 44909, SONATE-2 59112.
  - Conferir o NORAD do RS-44: `sat_tool/profile.py` (CANDIDATES) usa 44881, mas o RS-44 é 44909; corrigir se confirmado.
  - A v1.3.15 só aplica o padrão (25544, 27607, 40931) quando não há `satellite_selection` salvo;
    quem já tinha seleção (ou `None` = automático) não vê os três marcados.
  - Migração única na primeira abertura da nova versão: acrescentar os sete à seleção existente
    (sem remover nenhum satélite escolhido) e converter `None` em lista com os sete + sugestões atuais;
    registrar a migração para não reaplicar se o operador desmarcar depois.
  - "Restaurar seleção automática" deve voltar a incluir os sete.
  - Conferir que os sete estão no catálogo OMM baixado (AO-7 e FO-29 são antigos; SONATE-2 é recente e pode não estar no grupo amateur); o que faltar, buscar pelo NORAD.

- **Aviso do novo site no mesmo padrão dos demais projetos** (concluído na v1.3.16; registrado em 28/10/2026)
  - Referência: `docs/backlog/aviso-site-padrao-mesh.png` (aviso do PT2VHF Mesh Analyzer).
  - Título "Downloads no site oficial"; texto "A partir de agora, as novas versões e os instaladores do
    PT2VHF Sat Tool serão distribuídos pelo site oficial."; link clicável www.PT2VHF.com; botão único "Entendi".
  - Substitui o QMessageBox atual ("Novo site oficial PT2VHF", botões Visitar site / Fechar).

- **Painel Passagens do satélite selecionado · 36 h — usar melhor o espaço** (concluído na v1.3.16; registrado em 28/10/2026)
  - Imagem: `docs/backlog/passagens-espaco-v1.3.15.png`.
  - Hoje a tabela fica espremida (colunas estreitas, nomes e datas quebrando em duas linhas, só ~2 linhas visíveis)
    enquanto sobra área vazia à direita da coluna Modos e abaixo da Telemetria orbital.
  - Esticar as colunas até a largura do painel (Satélite e Modos elásticas), dar mais altura à tabela
    aproveitando o espaço livre abaixo da telemetria, e reduzir quebras de linha desnecessárias.

- Novas distribuições: Linux x64 (.tar.gz) e macOS Apple Silicon (.dmg), com aviso de versão nova pelo site.

## v1.3.15 — seleção padrão ISS/IO-86/SO-50 (27/10/2026)

- Padrão `satellite_selection` = 25544, 40931, 27607 (só instalações novas).
- Bloco "Próxima passagem do satélite selecionado" removido da tela.

## v1.3.14 — OTA via www.pt2vhf.com (27/10/2026)

- Atualizador migrado do GitHub Releases para o manifesto `https://www.pt2vhf.com/update.php?product=sat` (schema 1, igual ao APRS Client).
- Aviso do novo site oficial na abertura.
- CI publica Setup/Portable/SHA256 em `downloads/sat-tool/` e atualiza `updates.json` no repositório do site (secret `SITE_DEPLOY_TOKEN`).
- Pendente: confirmar que `update.php` do site aceita `product=sat`.

## v1.3.13 — aviso de nova versão (21/10/2026)

- [x] **Pedido do mantenedor (também no APRS Client, Prop Tool, Mesh Analyzer e venus-8):** ao detectar versão nova, abrir popup perguntando se deseja atualizar, além do botão do topo. "Atualizar agora" = mesmo fluxo do clique no botão de versão (download + SHA-256); "Depois" adia 24 h (`update_prompt_snooze`); não abre sobre outro diálogo nem durante download.
- [ ] Homologar em Windows com release real publicada.

## v1.3.12 — distribuição Windows 10/11 x64 e diagnóstico contínuo Auto CAT (16/10/2026)

- [x] **Pausa Win7:** novos builds de Windows 7 x86 suspensos por solicitação do mantenedor, preservando releases históricas; distribuição somente **Windows 10/11 x64, Setup e Portable .exe**.
- [x] **Auto CAT:** scheduler periódico tenta aplicar a próxima correção FA/FB antes do readback periódico; fluxo de seleção inicial e acompanhamento contínuo preservados, independente do horizonte.
- [x] **Visibilidade de falhas:** log com causas de espera/bloqueio do scheduler, setpoints e confirmações.
- [x] **Passagens compactas:** coluna lateral sem largura mínima arbitrária de 520 px; data/hora em 2 linhas, nomes e modos completos com wrap; tabela com menor altura e scroll.
- [x] **Homologação P0 concluída (06/11/2026, v1.5.0):** testar TS-2000 físico por ≥10 min para confirmar múltiplas correções FA/FB sem segundo clique ou reconexão, preferencialmente com LOGs completos. Não afirmar bug de campo resolvido antes desse teste.

### P0 — Evidência adicional: seleção manual provoca sintonia única (16/10/2026)

- **Relato em TS-2000 físico:** duplo clique no satélite na tabela **Passagens do Satélite Selecionado** ou escolha no campo **Satélite** provoca sinal sonoro no rádio e atualiza suas frequências **uma única vez**, para o instante da seleção. Sem novos cliques, o rádio não acompanha continuamente as correções Doppler observadas.
- **Fluxo confirmado em `sat_tool/app.py`:** `self.pass_table.cellDoubleClicked → select_pass_satellite → sat_combo.setCurrentIndex → arm_cat_tracking → auto_tune_selected_satellite`; `sat_combo.activated → arm_cat_tracking → auto_tune_selected_satellite`. O botão de seleção reexecuta a **sintonia inicial**, diferentemente do scheduler periódico `cat_live_timer → cat_live_tick → track_cat_frequencies`.
- **Hipótese:** caminho de inicialização funcional e caminho periódico interrompido, impedido por pré-condição ou bloqueado por worker/readback pendente. A nota audível **não** é confirmação de sequência contínua de comandos nem de transmissão Morse/PTT; conferir comandos CAT TX e leitura FA/FB com timestamps.
- **Instrumentação exigida:** LOGs/CAT devem identificar sem flood (heartbeat periódico agregado + mudança de estado): tick do scheduler, satélite NORAD, elevação, previsão Doppler RX/TX, leitura real FA/FB e idade, diferença em Hz, `cat_tracking_armed`, `cat_auto_select`, status SAT, `pending_jobs` e motivo de cada *early return* (frequência igual, limiar, intervalo, OMM antigo, sem satélite/posição, falta de uplink, `cat_retry_after`, worker ocupado, geração inválida, porta desconectada). Contabilizar solicitações/confirmados/erros/retries sem inundar COM ou a UI.
- **Aceite:** sem qualquer clique ou reconexão após a sintonia inicial, simular passagem por 10 minutos acima e abaixo do horizonte com no mínimo 10 setpoints divergentes e confirmar sucessivos envios CAT FA/FB + readback; repetir com rádio físico TS-2000, PTT inativo. Distinguir que o patch do PR #18 removeu o bloqueio por horizonte, mas **ainda não teve homologação física** e não prova resolução deste sintoma de seleção única.

---

## P2 — Compactar bloco Passagens do Satélite Selecionado (16/10/2026)

**Issue:** https://github.com/alexpmr/PT2VHF-Sat-Tool/issues/20

- [ ] **Economia horizontal:** reduzir a largura excessiva do bloco **PASSAGENS DO SATÉLITE SELECIONADO · 36 H** sem forçar 520 px arbitrários (`nextpass.setMinimumWidth(520)` atual). Dar às seis colunas (Satélite, AOS local, TCA local, LOS local, Max °, Modos) espaço útil estritamente necessário a cabeçalhos e conteúdos completos; evitar `Stretch` que expande indefinidamente Satélite/Modos.
- [ ] **Economia vertical:** reduzir margens internas, padding, espaços vazios e altura excessiva das linhas/painel; ajustar a participação vertical no painel direito de modo a liberar espaço à telemetria/mapa. Manter a tabela navegável e rolável com muitas passagens.
- [ ] **Preservar 100% da informação:** jamais cortar/elipsar nomes, horários, modos ou elevação; usar quebra de linha e altura dinâmica quando o conteúdo for longo. Tooltip não deve ser a única forma de conhecer o valor completo. Preservar seleção, duplo clique e teclado.
- [ ] **Responsividade e testes:** validar 1366×768 e 1920×1080; janela restaurada/maximizada; DPI 100/125/150/200%; idiomas suportados; zero/uma/muitas passagens e nomes extensos; PySide2 Win7 e PySide6 Win10/11. Comparar dimensões antes/depois e confirmar nenhuma regressão em mapa/telemetria.
- [ ] **Aceite:** ganho mensurável de área útil em ambas as direções **sem esconder nenhuma informação**, sem perdas funcionais. **Status:** pedido registrado, implementação pendente.

## P0/P1 — Auto CAT contínuo, padrão de 2 h, layout e categorias da aba Satélites (16/10/2026)

**Issue:** https://github.com/alexpmr/PT2VHF-Sat-Tool/issues/19

- [x] **P0 | Bug Auto CAT / TS-2000 (resolvido; homologado 06/11/2026):** com Auto CAT ativado, rádio recebe a primeira sintonia Doppler corrigida, mas deixa de acompanhar as mudanças seguintes. Investigar `cat_live_tick`, workers `cat-track`/`cat-readback`, `cat_tracking_armed`, limiar/cadência, readback real FA/FB, slots concorrentes, erros e visibilidade; manter controle contínuo confirmado pelo rádio, sem PTT ou ativação silenciosa de SAT. Regressão prolongada e **teste físico obrigatório**.
- [ ] **P1 | Auto CAT padrão:** exibir habilitado por padrão em novas instalações/perfis e restaurar seleção persistida. Não reativar uma desativação explícita nem sintonizar sem condições seguras (CAT conectado, SAT ON e perfil válido).
- [ ] **P1 | Trajetória futura:** padrão `Trajetória=2 h` e `Direção=Futuro` ao iniciar, **mostrando efetivamente** a trajetória das próximas duas horas no mapa; persistir modificações do operador. Não confundir com tabela de passagens de 36 h.
- [ ] **P2 | Configurações responsivas:** alinhar rótulos e campos; largura útil conforme o valor esperado em Porta COM, fabricante/modelo, baud/stop bits, duração de trajetória, direção `Futuro` e outros controles, sem alongamento exagerado; testar janelas/DPI/idiomas.
- [ ] **P1 | Aba Satélites — dropdown multisseleção:** substituir filtro de categoria única por categorias múltiplas selecionáveis (Amador, Estações, CubeSat, Starlink, OneWeb, Meteorológicos, Científicos, Visuais), com todas/limpar, combinação com pesquisa, persistência e contagens. Respeitar categorias superpostas, seleção/favoritos e distinção entre filtro *visual* e grupos configurados para *download*.
- [ ] **Aceite:** simulação CAT com várias correções sucessivas e readback, recuperação após falha/reconexão, teste físico TS-2000, defaults e persistência, grid responsivo, filtros de múltiplas categorias em catálogos extensos.

**Constatação prévia:** `config.py` já tem `cat_auto_select=True`, `trail_period="2 h"` e `trail_direction="Futuro"`; a aba Satélites já tem `catalog_category` de categoria única. Portanto são **correções de funcionamento/UX**, não recursos integralmente ausentes. Até homologação, não declarar Auto CAT contínuo corrigido.

### Teste físico adicional — Auto CAT só volta a corrigir após reconexão (16/10/2026)

- [x] **P0 | Defeito reproduzido no TS-2000 real (resolvido; homologado 06/11/2026):** com Auto CAT ligado, conectar a porta sintoniza a frequência corrigida; durante a conexão as frequências não acompanham continuamente o Doppler; **desconectar/reconectar** produz um bip no rádio e força nova atualização, que novamente não prossegue de forma contínua. Bip não substitui readback FA/FB e não prova qual VFO atualizou.
- [ ] **Foco de diagnóstico:** comparar o caminho da sintonia inicial/reconexão com o laço contínuo (`cat_live_tick` em 250 ms, `track_cat_frequencies`, `cat-readback`, `cat-track`, `cat-poll`, `cat_tracking_armed`, `pending_jobs`, `last_freqs`, frequência prevista/efetiva FA/FB, limites, stale readback e `cat_retry_after`). Instrumentar todos os *retornos antecipados* do laço com causa e contadores; investigar starvation de escrita por readback/telemetria e erros recuperáveis, **sem supor causa definitiva**.
- [ ] **Aceite reforçado:** conectado continuamente por pelo menos 10 minutos, com correções Doppler acima do limiar, rádio deve receber **múltiplas** atualizações FA/FB com readback confirmado sem qualquer reconexão. Simular serial lenta/readback concorrente, mudança de satélite/transponder e recuperação de erro; finalizar com TS-2000 físico, sem PTT automático.
- [ ] **Coleta de prova:** exportar ZIP de LOGs/CAT durante sessão estática com Doppler mudando e logo após reconectar, contendo timestamps TX/RX SA/FA/FB, jobs e bloqueios; correlacionar previsão Doppler e frequência real.

## v1.3.11 — reconciliação da frequência CAT real com a previsão Doppler (16/10/2026)

- [x] **Relato TS-2000:** painel CAT abaixo do mapa reflete alterações manuais no rádio, mas cartões superiores RX/TX calculados com Doppler não acompanham FA/FB; Auto CAT às vezes sintoniza uma única vez. Constatado no código: o limite para um novo comando comparava a previsão atual só à última frequência solicitada, não à FA/FB realmente lida; telemetria periódica não consultava FA/FB.
- [x] **Heartbeat FA/FB:** nova leitura serial read-only de SA/FA/FB a cada ~1 segundo com rádio ligado e Auto CAT autorizado, por worker independente, sem consultas simultâneas com escritor.
- [x] **Reconciliação:** calcular previsão Doppler orbital atualizada e sintonizar rádio quando diferença prevista versus real lida exceder limite, mesmo se a previsão não mudou desde a última escrita. Preservar trava SAT ON, banda cruzada válida, readback e ausência de PTT.
- [x] **Interface:** exibir diferença Previsto versus Rádio perto dos cartões superiores sem falsificar o cálculo copiando VFO, estado de leitura desatualizada, diferença RX/TX em Hz; sincronismo somente após readback atual.
- [x] **Regressões:** CAT emulado com dial manual e previsão imóvel, rádio já sincronizado sem escrita redundante, heartbeat periódico, leitura vencida e divergência detectada.
- [ ] **Teste físico:** confirmar TS-2000 real, taxa de consultas e atualização FA/FB sob latência serial. Obter LOG CAT se ainda houver atraso.

## v1.3.10 — estação por Grid Locator/navegador, Auto CAT persistente e seleção de satélites (16/10/2026)
- [x] Configurações → Estação: três métodos visíveis: latitude/longitude manuais, conversão Maidenhead Grid Locator (centro WGS-84 da quadrícula), solicitação explícita de localização do navegador incorporado; excluir opções GPS NMEA/COM, IP aproximado e botão de marcação de estação no mapa. A localização gerada somente preenche campos e precisa de Salvar estação.
- [x] Satélites: um clique ou duplo clique alterna favorito/desfavorito sem navegar para Operação; debounce evita que o primeiro clique e o duplo clique revertam duas vezes. Cor amarela com letras pretas permanece.
- [x] CAT: corrigir interrupção definitiva por divergência/readback serial, que deixava apenas a sintonia manual útil. Auto CAT autorizado permanece em execução, reconcilia FA/FB, reinicia modo/satélite após falha recuperável, respeita backoff de 1–8 segundos em caso de falhas, mantém lock serial e proíbe PTT; mudança manual dos campos RX/TX ou modo RX dispara sincronização, sem botão de sintonia.
- [x] Layout: próxima passagem/contador deslocados do banner superior para Telemetria orbital, abaixo do bloco Passagens; tabela Passagens continua responsiva.
- [x] Atualização: não exibir popup de nova versão/changelog; mostrar apenas indicador superior. Salvar preferências não inicia instalação/download (só o clique no botão superior o faz).
- [x] Testes: grade Maidenhead, autorização de browser, clique/duplo clique, sem botão CAT, recuperação de falhas, layout, CI Win7 x86 e Win10/11 x64.
- [ ] Teste físico: confirmar comandos FA/FB contínuos e tempos de resposta em TS-2000 real. Logs de erros/retentativas são importantes para verificar problemas de COM/firmware.
- [ ] Melhorias futuras: proteção de TX ativo e mesma-banda ISS SPLIT separado, se exigido pelo transponder.

## v1.3.9 — Satélites, Passagens e telemetria CAT (16/10/2026)

- [x] **Tabela Passagens:** ajustar colunas para aproveitamento total do painel: horários AOS/TCA/LOS e elevação máxima com largura pelo conteúdo; satélite e modos expandem proporcionalmente; horário/elevação centralizados e sem quebra.
- [x] **Aba Satélites:** eliminar coluna “Selecionado” e seus checkboxes; um clique na linha marca/desmarca o NORAD persistido. Satélites selecionados exibem toda a linha em amarelo com letras pretas, tanto no catálogo filtrado quanto após atualização/reinício. Duplo clique continua abrindo a operação.
- [x] **Baixar/atualizar frequências:** ignorar favoritos/selecionados/filtro e consultar todos os NORAD do catálogo orbital carregado. Conservar confirmação de download extenso, progresso, cancelamento, erros por satélite e cache existente.
- [x] **Cartões RX/TX:** retirar a linha “Doppler ±Hz” de ambos, mantendo modo e frequência corrigida legíveis. Outras telas continuam com cálculo orbital e diagnóstico.
- [x] **Telemetria do TS-2000:** leituras CAT periódicas separadas do loop de Doppler rápido, incluindo modo MAIN (MD), SAT e orientação/CTRL/TRACE/memória (SA), VFO SUB independente (FC), S-meter MAIN/SUB (SM0/SM1), potência **configurada** (PC) e medidor (RM), sempre rotulando ausência/frescura das leituras. Sem PTT.
- [x] **Testes automatizados:** regressão da seleção e escopo global, read-only do rádio, cartões de frequência sem Doppler, QTableWidget responsiva e compatibilidade Qt5/Qt6.
- [ ] **Validação externa:** confirmar no rádio TS-2000 físico a telemetria, latência e atualização sem travar o CAT Doppler; medir tempo real entre sondagens e resposta.

## v1.3.8 — CAT HRD-like e passagens por satélite selecionado (16/10/2026)
- [x] **Sintoma TS-2000:** v1.3.7 sintoniza uma vez mas não acompanha continuamente Doppler, e mudança de satélite/modo pode não refletir no rádio. O laço dependia do tick principal de 1 s (com cálculos e mapa), fazia leitura CAT completa com medidores/FC após cada escrita, sofria concorrência de polling, e mudanças por clique em tabela não rearmavam explicitamente Auto CAT.
- [x] **CAT:** timer autônomo 250 ms, controle independente de desenho/mapa, intervalo CAT configurável desde 0,25 s, comando FA/FB seguido de leitura rápida SA/FA/FB; só reprograma ao ultrapassar limiar configurado, mantendo execução serial e readback. Reduzir polls secundários para cada 8 s durante Auto CAT.
- [x] **Diagnóstico:** faixa de status com diferença entre frequência calculada e real (RX/TX em Hz), tempo do último comando CAT e confirmação do rádio. Nenhuma alteração automática de SAT, PTT ou transmissão.
- [x] **Seleção:** clicar em satélite na tabela ou em passagem rearma CAT com perfil escolhido, respeitando opt-in; preservação de frações do intervalo na configuração.
- [x] **Próxima passagem e lista de 36 h:** usar exclusivamente NORAD selecionado, respeitar modo/frequências selecionadas; contador de AOS/TCA/LOS atualizado no tick 1 s, reconstruir agenda somente quando satélite mudar ou a cada 5 min, sem botão de recálculo; painel lateral de passagens ampliado e textos sem quebra.
- [x] **Regressões:** leitura CAT compacta sem metadados opcionais, pares FA/FB, fonte exclusiva, eventos em passagem/aguardando e atualização automática.
- [ ] **Homologação física:** medir quantas escritas CAT por segundo o TS-2000 realmente confirma, comparando Hz calculado/confirmado e latência. Se a porta a 9600 baud não sustentar 250 ms, preservar fila serial e informar atraso, sem supor que o rádio realmente sintonizou.
- [ ] **Próximos itens:** proteção de transmissão ativa, orientação inversa MAIN TX/SUB RX e perfil ISS mesma banda.

## v1.3.8 — seleção de canal SO-50 FM V/U e diagnóstico CAT (16/10/2026)
- [x] **Relato:** SO-50 foi bloqueado como “transponder na mesma banda”, embora AMSAT confirme uplink 145,850 MHz (VHF/2m) e downlink 436,795 MHz (UHF/70cm). A regra de bandas no código aceita esse par: causa real provavelmente foi seleção automática de outro registro SatNOGS, ainda sem LOG da falha.
- [x] **Correção:** prioridade ao perfil FM SO-50/NORAD 27607 respaldado pela AMSAT, sem remover os demais transponders. Para outros satélites, escolher primeiro um transponder RX/TX crossband quando disponível, evitando canais isolados de telemetria como padrão.
- [x] **Diagnóstico:** se bloquear, exibir o par de frequências efetivamente lido dos campos RX/TX, NORAD e descrição do transponder, com categoria de erro (mesma banda, RX-only, banda CAT desconhecida), gravando também em LOGs.
- [x] **Regressões:** teste com duplicata SatNOGS, telemetria primeiro, outros satélites e proteção CAT sem PTT. Preservar seleção explícita na atualização de frequências em background.
- [ ] **Homologação física:** confirmar SO-50 selecionado no TS-2000 e CAT FA/FB atualizado pelo Doppler, com registro das frequências efetivas quando bloquear.

## v1.3.7 — Auto CAT online contínuo (16/10/2026)
- [x] **Relato TS-2000 após v1.3.6:** sintonia funciona após clicar em “Sintonizar agora”, mas FA/FB não acompanham o Doppler segundo a segundo. Causa: a ação manual efetuava a sintonia inicial sem armar necessariamente o rastreador contínuo; caminhos e estados concorrentes de Doppler.
- [x] **Correção:** remover “Sintonizar agora” da UI; preferir uma única chave Auto CAT, com sintonia inicial e posterior acompanhamento continuamente via QTimer de 1 segundo, com escrita CAT apenas quando a diferença prevista chegar a 1 Hz, readback FA/FB e limite de apenas um job ativo.
- [x] **Conexão persistida:** conexão automática retoma o Auto CAT somente quando a preferência está habilitada e SAT ON está confirmado. Não enviar PTT, nem ativar SAT de forma silenciosa; respeitar orientação, OMM/TLE, perfil crossband, ajustes manuais e erros CAT.
- [x] **Migração:** 2 s/20 Hz padrão v1.3.6 migram para 1 s/1 Hz na primeira abertura da v1.3.7; configurações personalizadas e Auto CAT desabilitado permanecem intactos.
- [x] **Regressões:** casos com dois ciclos de atualização sucessivos, ausência de reescrita na mesma janela, pausa por mudança manual, bloqueio de worker em andamento e sem sintonia quando desabilitado; builds Setup e Portable por arquitetura.
- [ ] **Homologação física:** testar SO-50, CAT COM1/TS-2000 na v1.3.7, inclusive abaixo do horizonte com autorização, para verificar se FA/FB recebem atualizações contínuas e não ficam pausadas sem aviso. Medir atraso efetivo da porta serial e enviar LOGs.
- [ ] **Outros itens:** desligar/rearmar durante TX real, orientação inversa MAIN TX/SUB RX, ISS V/V SPLIT e offset manual Doppler sem brigar com VFO.

## v1.3.6 — resposta CAT serial fragmentada (16/10/2026)
- [x] **Evidência do rádio TS-2000 físico:** LOG v1.3.4 exportado às 00:55 comprova COM1 conectada, sintonia FA/downlink aplicada e uso indevido de FC/uplink corrigido em v1.3.5. A partir de 00:55:08, CAT passa a receber `F` e `A00436799891;` separadamente, `M` e `D4;`, e quadros SA/FC fragmentados, causando timeouts falsos de polling.
- [x] **Parser serial:** recompor fragmentos de leitura até `;`, com timeout e limites fixos, ignorar quadros `?;` sem bloquear a próxima resposta; nunca repetir comandos de escrita.
- [x] **Regressões:** testes de SA/FA/FB/FC/MD fracionados, confirmação de sintonia após fragmentação, resposta incompleta e prevenção de escrita/reenvio PTT.
- [ ] **Homologação em campo:** retestar COM1/TS-2000 com v1.3.6 e enviar novo ZIP de logs. Investigar baud/cabo/interface USB, latência Windows e firmware se respostas continuarem chegando com atraso ou truncamento.
- [ ] **Pendências separadas:** proteção TX-ativo para suspender escritas, orientação inversa MAIN TX/SUB RX, uplink/downlink mesma banda ISS SPLIT e reserva de ajuste manual Doppler.

## v1.3.5 — correção SAT FA/FB e prevenção de disputa VFO (16/10/2026)
- [x] **Documentação CAT oficial conferida:** manual Kenwood TS-2000, apêndice p.135, estabelece FA=downlink SAT e FB=uplink SAT; FC é o VFO independente do sub-receptor. A interpretação FA/FC adotada nas v1.3.3/v1.3.4 foi corrigida.
- [x] **Driver CAT:** leitura periódica de SA/FA/FB/FC/MD; no SAT ON o uplink é obtido de FB e o SUB VFO de FC, com campos distintos. Sintonia inicial e Doppler contínuo escrevem FA/FB e exigem readback; sem PTT, ativação de SAT ou inversão automática.
- [x] **Interface e diagnóstico:** rótulos FA (RX SAT), FB (uplink SAT) e FC (SUB VFO independente), inclusive no popup de diagnóstico; manter falhas de sintonia separadas de conexão física.
- [x] **Proteção manual:** quando o painel do TS-2000 muda FA/FB além do limiar, Auto CAT pausa e informa como retomar, sem disputar os VFOs com o operador.
- [x] **Testes simulados:** distinguir valores FB e FC e confirmar que nenhuma escrita FC ou PTT ocorre na sintonia SAT; testes CI para Windows 7 x86 e Windows 10/11 x64.
- [ ] **Homologação TS-2000 físico:** com SAT ON, SA P3=1 e CTRL MAIN, confirmar que FB corresponde ao uplink mostrado e que a escrita/readback altera corretamente o rádio no SO-50. Validar FW/mode/segurança TX com logs completos; a release permanece pré-lançamento até a confirmação.
- [ ] **Não implementado:** TX ativo bloqueando escrita CAT, orientação inversa MAIN TX/SUB RX, modo SUB avançado, ISS V/V SPLIT, offset manual preservado ao rearmar. Manter separados do escopo v1.3.5.

## v1.3.4 — implementação parcial segura / pendências de campo (16/10/2026)
- [x] **UI e conexão CAT:** indicador no topo vira botão clicável conectar/desconectar; conexão ao abrir com COM salva e preferência habilitada. A conexão inicial é somente leitura, em segundo plano, sem sintonia, SAT ou PTT; falha de sintonia não altera estado de conexão até polling real.
- [x] **Auto CAT padrão:** ON para novos perfis, preservando configurações OFF existentes. Auto CAT contínuo arma exclusivamente após seleção explícita de satélite/transponder e depois atualiza frequência MAIN FA / SUB FC em worker, usando cadência/limiar ajustáveis, readback e proteção para perfis same-band em SAT; a opção CAT fora da visada permanece configurável e habilitada por padrão em perfis novos.
- [x] **Logs persistentes/exportação:** exportação local ZIP via LOGs / CAT contendo `cat-session.log` (RX/TX e eventos escritos pelo aplicativo), até três versões rotacionadas, últimos 4.000 registros da UI e diagnósticos existentes; sem upload. Retenção anterior à criação do journal não pode ser recuperada. Arquivo pode conter dados de estação e coordenadas.
- [x] **Testes automáticos:** novos testes de configurações e preferências, captura de mais de 4.000 linhas em ZIP e proteção de seleção explícita/inicialização; CI Windows 7 x86 e Windows 10/11 x64.
- [ ] **Homologação CAT real ainda crítica:** operador deve confirmar que FA acompanha MAIN e FC acompanha SUB ao girar os dials; que `Sintonizar agora` e Auto CAT escrevem com readback e que o modo correto é programado. Validar porta COM real, baud, erros RX/TX e comportamento SAT ON/OFF; builds não substituem esse teste.
- [ ] **Funcionalidades adiadas por segurança:** inversão MAIN TX / SUB RX (SA P3 invertido), SUB modo não-FM, serviço ISS mesma-banda/SPLIT, consulta de TX ativo para impedir escrita durante transmissão, recuperação controlada de ajustes manuais sem disputa de VFO, replay de versões antigas de logs. **Não afirmar que esses itens estão implementados.**

## [P0] Sintonia CAT falhou não significa rádio desconectado (16/10/2026)
- [x] **Reprodução / bug confirmado na v1.3.3:** com TS-2000 indicado como **CONECTADO** (respostas CAT reais `ID019`, SA/FA/FC/MD já recebidas em diagnósticos), operador escolhe SO-50 e clica **Sintonizar agora**; indicador superior troca indevidamente para **“FALHA DE SINTONIA CAT” / percebido como “falha ao conectar CAT”**. No código `background_error("cat-autotune")` alterava diretamente `cat_indicator` para erro sem consultar o estado da comunicação. A falha na escrita/validação CAT não prova desconexão.
- [x] **Correção do indicador (PR de manutenção):** manter estado da conexão física e falha de sintonia em áreas independentes. Após uma exceção de `cat-autotune`, apresentar **“SINTONIA NÃO APLICADA: [causa real]”** no status persistente e no LOG; realizar `cat-poll` **somente leitura** para confirmar se o rádio ainda responde a SA/FA/FC/MD. Apenas indicar **DESCONECTADO** quando a porta realmente estiver fechada; timeout real de polling aparece separadamente.
- [x] **Teste Qt:** erro de readback mantém indicação CONECTADO e solicita verificação de leitura; conexão fechada marca DESCONECTADO. Não enviar PTT, SAT ou frequências no diagnóstico.
- [ ] **Causa física da sintonia ainda NÃO identificada:** colher **linha exata `Falha cat-autotune: ...`** da aba LOGs/CAT após `Sintonizar agora` na v1.3.3, juntamente com possíveis linhas `TX SA;`, `TX FA...`, `TX FC...`, `TX MD...`, `RX SA...`, `RX FA...`, `RX FC...` e estado SAT ON/OFF. Diferenciar bloqueio pré-comando, timeout de escrita, orientação CTRL MAIN, rádio ignorando escrita, e readback divergente. Restringir próximos testes a CAT, sem PTT.
- [ ] **Estado de entrega:** correção de apresentação preparada em PR; não afirmar que sintonia APP→TS-2000 foi corrigida antes de prova física. Lançamento após CI e esclarecimento da falha real.

## [P0] Auto CAT contínuo — sincronização em tempo real sem botão manual (16/10/2026)
- [ ] **Pedido do operador:** ao selecionar satélite, trocar serviço/transponder ou modo, o TS-2000 conectado deve ser ajustado **automaticamente, em tempo real**, sem clicar em `Sintonizar agora`; atualizar as frequências conforme Doppler durante o rastreio ativo, não apenas uma vez na mudança do dropdown. O botão manual fica somente como ferramenta de diagnóstico/fallback.
- [ ] **Sincronização bidirecional contínua:** polling das frequências e modos reais MAIN/SUB a cada ~1 s, refletindo imediatamente alterações feitas no painel do TS-2000. Quando o controle de rastreio do aplicativo estiver ativo, aplicar ao rádio somente diffs efetivos, com limiar mínimo de Hz e cadência configurável; tratar ajustes manuais do operador como offset intencional (ou oferecer política explícita de pausa/controle), sem disputa de VFO.
- [ ] **Estados explícitos:** `CAT CONECTADO` (leitura validada), `CONTROLE AUTOMÁTICO ATIVO` / `PAUSADO` / `BLOQUEADO: causa`, `SINTONIZANDO`, `SINTONIZADO E CONFIRMADO`, `DIVERGÊNCIA CAT`. Preservar status de conexão se somente escrita de frequências/modos falhar; mostrar erro real e log TX/RX. Nunca presumir sucesso pelo som do rádio, nem confundir previsão orbital com readback real.
- [ ] **Condições de segurança:** sem PTT, TX automático, ativação silenciosa de SAT/TRACE/SPLIT ou inversão MAIN/SUB. Verificar estado real, serviço, banda, modo suportado, órbita válida e consentimento Auto CAT; não escrever sem perfil seguro. Enquanto o rádio estiver transmitindo, **pausar escrita CAT** e retomar após RX confirmado. Fazer serialização de comandos, descarte de seleções obsoletas e recuperação de timeout/reconexão sem congelar a GUI.
- [ ] **Inicialização versus rastreio:** respeitar autoconexão CAT configurada, inicialmente somente leitura; o **controle contínuo fica armado** com Auto CAT habilitado e inicia ao selecionar/transponder explicitamente ou retomar sessão de rastreio previamente autorizada. Oferecer preferência separada de **retomar controle na inicialização**, evitando sintonia inesperada no boot.
- [ ] **Testes de aceitação:** SO-50/FO-29/RS-44 crossband; ISS V/V e RX-only; troca rápida de satélite e modo; delay serial; manopla MAIN/SUB alterada durante rastreio; Doppler fora/dentro de horizonte; modo SUB não suportado; SAT ON/OFF, TX ativo, perda/reconexão CAT, Win7/Win11 e **validação no TS-2000 físico**.
- [ ] **Não implementado:** comportamento solicitado para release futura; não afirmar que v1.3.3 já acompanha o rádio continuamente.

## [P1] CAT TS-2000 — modos SAT, MAIN TX/SUB RX e perfis de bandas (16/10/2026)
- [ ] **Resposta técnica e requisito:** **SAT ON não é necessário para mera leitura CAT ou controle normal dos VFOs**. Para rastreio **crossband** com ajuste simultâneo das frequências de TX/RX pelo PC, preferir SAT ON com orientação adequada. Em serviços **mesma banda** (ex.: ISS APRS V/V), prever configuração SPLIT/VFO/XIT específica, sem aplicar automaticamente comandos SAT crossband. Confirmar capacidades por modelo e perfil.
- [ ] **Orientação selecionável por serviço/estação:** **MAIN RX/downlink + SUB TX/uplink** (SA P3=1) e **MAIN TX/uplink + SUB RX/downlink** (SA P3=0), quando o rádio e o modo permitirem. Indicar claramente `PTT/TX` e `CTRL` separadamente, independentemente da frequência mostrada. A sub-banda TS-2000 só recebe **FM/AM** (e transmite FM); vetar recepção SSB/CW em SUB e modos incompatíveis, sem emitir PTT.
- [ ] **Auditoria crítica do protocolo antes de automatizar inversões:** o manual Kenwood declara que no modo SAT podem ser usados **FA (downlink) e FB (uplink)**, enquanto os comandos CAT gerais descrevem **FC como VFO do sub-receptor**. A v1.3.3 adotou FA/FC sem homologação de escrita física, e diagnósticos reais mostraram FB≠FC. **Não assumir que FA/FC sejam sempre os registradores de uplink SAT efetivo.** Implementar mapa de registradores por SAT OFF/ON + P3 + banda TX/CTRL, apoiado em documentação, consulta de readback e teste físico que verifique qual dial acompanha que comando; separar VFO B, SUB RX e uplink SAT em todas as telas e logs.
- [ ] **Compatibilidade e validação:** modos FM crossband com SO-50 (70 cm RX/2 m TX), orientação invertida onde factível, serviço V/V com SPLIT, transponder linear (SSB no MAIN), alterações manuais via HRD como referência funcional, sem comandos não autorizados de SAT/PTT. Manter orientação, CAT auto, TRACE, SPLIT e preferências por perfil persistentes.
- [ ] **Status:** arquitetura/capacidades pendentes de implementação e validação CAT com TS-2000 físico.

## [P1] LOGs / CAT e SAT — botão Baixar log completo localmente (16/10/2026)
- [ ] **Pedido do operador:** na aba **LOGs / CAT** (incluindo diagnósticos/eventos SAT), colocar botão visível **“Baixar log completo”**. Ao clicar abrir diálogo **Salvar como**, sugerindo `PT2VHF-Sat-Tool-LOGs-AAAA-MM-DD_HH-MM-SS.zip` ou `.txt` UTF-8, para gravar **localmente** no caminho escolhido pelo usuário, sem subir arquivos para servidor.
- [ ] **O log deve ser realmente completo e não apenas o que aparece na tela:** `self.log_view` é um `QPlainTextEdit` limitado a **4.000 linhas** e o `events.log` em disco não persiste atualmente as mensagens `RX ` / `TX ` enviadas pelo CAT (são exibidas diretamente). Implementar **registro persistente de TX/RX CAT em arquivo próprio**, com UTC e hora local, session ID, origem, operação, fase e resposta bruta sem cortar linhas; capturar também SAT, polling, atualização, erro, exceção e app build/OS, preservando logs durante atualizações OTA.
- [ ] **Exportação completa por sessão e retenção:** incluir histórico da sessão, logs rotacionados ainda existentes (ex.: `events.log` / `events.log.previous` e novo `cat.log`/rotações), mensagens de interface quando houver, eventuais erros Python e metadados úteis de versão; juntar em arquivo ZIP estruturado ou texto cronológico, sem duplicar eventos. Rotação configurável por tamanho/dias e retenção para impedir consumo de disco. Nunca prometer recuperar linhas anteriores que não foram persistidas.
- [ ] **Operação robusta:** opção de exportar **sessão atual** ou **todo histórico retido**; informar quantidade de arquivos, linhas e período abrangido; barra de progresso/cancelamento para logs grandes, escrita atômica e popup de sucesso com **“Abrir pasta”** ou erro detalhado. Não congelar Qt; respeitar permissões Win7/Win11 e caminhos UNC.
- [ ] **Privacidade:** informar claramente que o arquivo pode conter indicativo, posições, nomes de portas/servidores e conteúdo de diagnóstico CAT; mascarar senhas/tokens/configurações sensíveis e permitir prévia antes de compartilhar. Nenhum envio automático para GitHub ou serviços externos.
- [ ] **Testes:** exportar com GUI ≤4.000 linhas e histórico em disco maior, logs com RX/TX, rotação, eventos SAT, conteúdo Unicode, ausência de pasta, acesso negado, caminho com acentos, atualizador e mudança de sessão; validação de que ZIP/TXT cobre os registros retidos.
- [ ] **Status:** item documentado; botão e persistência CAT completa ainda não implementados.
## [P1] Auto CAT habilitado por padrão em novas instalações (16/10/2026)
- [ ] **Pedido do operador:** deixar a opção **Auto CAT** (`cat_auto_select`, “Sintonizar TS-2000 ao escolher satélite”) **LIGADA por padrão nas novas instalações e perfis**, em Configurações → Conexão CAT. O indicador deve refletir esse estado já na primeira abertura, sem requerer marcar o checkbox manualmente.
- [ ] **Respeitar escolhas existentes:** configuração já salva com Auto CAT desligado continua desligada ao atualizar; o operador pode ligar/desligar normalmente. Não migrar um `False` explícito para `True` silenciosamente.
- [ ] **Comportamento:** com Auto CAT ligado, conexão confirmada, SAT ON, TLE recente, transponder/frequências válidas e operação segura, selecionar explicitamente um satélite/transponder deve enviar CAT de sintonia (`FA` MAIN RX, `FC` SUB TX e modo MAIN com readback). Não enviar PTT nem ativar SAT automaticamente. No **boot/autoconexão**, manter somente leitura mesmo com Auto CAT ON; não escrever VFOs por restauração de seleção anterior.
- [ ] **Consentimento e clareza:** descrever junto ao checkbox que selecionar um satélite pode alterar frequências do rádio; tornar estado ON evidente e permitir desabilitação imediata. Se houver popup de autorização legado na primeira ativação, decidir migração explícita para padrão ON sem popups a cada inicialização, preservando segurança e transparência.
- [ ] **Testes:** instalação limpa padrão ON, upgrade com ON e OFF explícitos, salvar/desligar/reabrir, Auto CAT ON sem CAT conectado, tentativa com transponder indisponível, seleção SO-50 com CAT válido, autoconexão sem sintonia, sem TX/PTT.
- [ ] **Status:** backlog documentado; não implementado na v1.3.3.

## [P1] Inicialização — conexão CAT automática com rádio previamente configurado (16/10/2026)
- [ ] **Conexão na abertura:** se já existir configuração CAT salva (COM, baud, stop bits, rádio TS-2000) e a preferência estiver ativa, ao abrir o PT2VHF Sat Tool iniciar automaticamente a conexão e leitura inicial do rádio, sem exigir clique. Sem COM salva ou em primeiro acesso, permanecer desconectado e oferecer Configurações → Conexão CAT.
- [ ] **Preferência de autoconexão:** acrescentar `cat_auto_connect_startup` em Configurações → Conexão CAT, **habilitada por padrão** quando há uma COM configurada; permitir desabilitar a autoconexão sem perder porta, baud nem stop bits. Respeitar o valor salvo nas instalações existentes e após atualização OTA.
- [ ] **Não bloquear a inicialização:** iniciar tentativa quando a GUI estiver pronta, em worker/Qt assíncrono serializado com polling; mostrar CONECTANDO… em âmbar e só mostrar CONECTADO após resposta CAT válida `ID;` e estado lido, não apenas porta serial aberta. Preencher frequências CAT reais (MAIN/FA, SUB/FC) e SAT conforme leitura; configurar timeout sem congelar a janela.
- [ ] **Segurança/sem comandos inesperados na abertura:** abertura automática significa **conectar e ler**, jamais ativar SAT, TRACE, mudar modos ou VFOs, ligar Doppler nem enviar PTT. Desacoplar o fluxo `toggle_connection() → auto_tune_selected_satellite()` quando a origem for inicialização automática, mesmo que Auto CAT esteja habilitado: não sintonizar o satélite restaurado até haver **nova seleção explícita** ou comando confirmado do operador.
- [ ] **Falha e nova tentativa:** COM ocupada, dispositivo indisponível, rádio desligado, ID incorreto, timeout ou erro → deixar indicador em DESCONECTADO/ERRO e motivo no LOG; não mostrar popup de erro modal em toda inicialização, não repetir tentativas infinitas; possibilitar reconectar pelo indicador superior.
- [ ] **Testes:** perfil sem COM; COM salva válida/inválida/ocupada; rádio desligado ao iniciar; reinício após OTA; preferência manual OFF preservada; CAT com resposta SA/FA/FC; conexão demorada; janela sem travamento; sem qualquer comando CAT de escrita/PTT durante autoconexão; Windows 7 x86 e Windows 10/11 x64.
- [ ] **Status:** backlog documentado; não implementado na v1.3.3.

## v1.3.2 — diagnóstico da sincronização CAT real (15/10/2026)
- [x] **Leitura CAT real retornou ao topo da Operação:** RX real/FA, TX real/FB, modo MAIN/MD, distinguindo claramente da previsão Doppler. Estado expirado/falha não se confunde com frequência atual.
- [x] **SAT com orientação explícita:** decodificador de resposta `SA;` P1 (SAT), P2 (memória), P3 (direção MAIN/SUB), P4–P7; exibe alerta em SAT ON com MAIN=UPLINK/SUB=DOWNLINK. Sem inversões automáticas ou CAT PTT.
- [x] **Botão Diagnosticar comunicação CAT (somente leitura):** ID/SA/FA/FB/MD independentes, resultados brutos e mensagens de erro preservados nos LOGs / CAT. Qt via worker e serial lock; status persistente.
- [x] **Testes por simulador:** consulta exclusivamente `ID; SA; FA; FB; MD;`, FA/FB real, modo, detecção de orientação reversa e UI do diagnóstico.
- [ ] **Não resolvido sem aparelho:** confirmar no TS-2000 real se as respostas diferem das simuladas, se SA P3 está inverso, se FA/FB seguem as frequências mostradas no display, qual comando de escrita falha, permissões reais de Auto CAT e atualização após comando. O diagnóstico identifica a causa, mas não prova que APP→RÁDIO já funciona.
- [ ] **Homologação SAT e modo SUB** e Windows 7 físico pendentes.

## v1.3.1 — corrigir CAT conectado sem aplicar frequências/modos (15/10/2026)
- [x] **Causa reproduzida em revisão de código:** a v1.3.0 acionava Auto CAT somente no evento `choose_mode`. Conectar o TS-2000 após ter selecionado o satélite ou habilitar Auto CAT com seleção existente **não** iniciava a sintonia; re-selecionar o mesmo satélite também podia ser ignorado pela proteção contra comandos duplicados.
- [x] **Correção v1.3.1:** após conexão CAT válida, autorização Auto CAT ou ativação explícita do modo SAT, tentar sintonizar imediatamente o satélite/transponder selecionado, se houver órbita recente, frequências válidas e MAIN=RX/SUB=TX confirmados pelo driver. Seleções rápidas são coalescidas após concluir a transação anterior. Nada se aplica enquanto desconectado, com SAT OFF ou sem autorização.
- [x] **Usabilidade:** botão `Sintonizar agora` com confirmação explícita; mensagem **persistente** de status/erro de sintonia separada da leitura periódica de telemetria. Indicar quando SAT estiver OFF, OMM vencido ou transponder indisponível, em vez de aparentar sucesso apenas porque a porta COM está aberta.
- [x] **Testes automatizados adicionados:** sequências de disparo, comandos FA/FB/MD e confirmação sem PTT em serial simulada, bloqueio de sintonia quando SAT OFF, canal RX-only preservando a frequência SUB e teste de criação de controles na interface Qt.
- [ ] **Campo:** validar em TS-2000 físico os modos MAIN/SUB, memórias, função SAT, cabo/interface e baud/stop bits; somente o modo MAIN é implementado por CAT no driver atual. **Doppler CAT contínuo** segue dependente de ativação específica e da política de horizonte configurada.

## v1.3.0 — escopo implementado e pendências de campo (15/10/2026)
- [x] **Catálogo:** CelesTrak por oito categorias, cache de 2 h por categoria, deduplicação NORAD e aliases principais (SO-50, FO-29, RS-44, ISS), filtro por categoria, seleção em primeira coluna e limite de 350 linhas renderizadas.
- [x] **Interface:** editor grande fora da página principal e dentro de Configurações; painéis RX/TX num único grupo sem texto de desvio Doppler; atualização a cada segundo permanece; versão junto ao título, relógio UTC em destaque, botão de atualização por status e indicador CAT verde/vermelho/âmbar.
- [x] **CAT:** sintonia de frequências e modo MAIN automaticamente após seleção, apenas se habilitada explicitamente em Configurações e rádio realmente conectado/em SAT; worker serializa acesso e leitura CAT confirma resultado. Sem PTT. Modo SUB/TX ainda exige conferência manual no TS-2000.
- [x] **Alarme AOS:** aviso popup+beep 30 s antes da passagem do satélite selecionado, uma vez por AOS, opções de habilitar/som; elevação mínima da estação rege o horizonte.
- [x] **Progresso:** janela TLE/OMM por categorias e SatNOGS com percentual, quantidades, ETA e tempo decorrido.
- [ ] **Homologação ainda pendente:** TS-2000 físico (incluindo transponder linear, modos MAIN/SUB e off-horizon), Windows 7 SP1 real, notificação com janela minimizada e falhas reais de rede; fonte AMSAT/SatNOGS orbital/Space-Track, integração de rotor, Google Earth/KML e demais itens futuros não implementados nesta release.

## v1.2.0 — interface operacional simplificada e download com progresso (15/10/2026)
- [x] **Implementado em código:** menu suspenso de seleção satélite e serviço no topo da Operação; cartões destacados de frequências RX/TX Doppler com atualização a cada segundo mesmo sem rádio/conexão CAT e abaixo do horizonte, indicando canal RX-only quando aplicável.
- [x] **Implementado em código:** conexão rápida Conectar/Desconectar na página principal, com porta COM/baud/stop bits/SAT-TRACE e telemetria real CAT em Configurações; separação entre previsões orbitais e leituras físicas do rádio.
- [x] **Implementado em código:** direção e período de trajetória em Configurações → Mapa e Trajetória; remoção do botão redundante Marcar estação no mapa da barra do mapa, preservando marcação a partir de Configurações → Estação Terrena.
- [x] **Implementado em código:** busca por nome/NORAD sem acentos em Configurações → Satélites visíveis, com contador e sem mudar satélites ocultos ou sua seleção; progresso modal central de download SatNOGS com percentual, N/M, NORAD, cancelamento cooperativo, contagem de casos sem dados/falhas e resumo.
- [x] **Correção de regressão:** troca de satélite não é mais ignorada por guarda de estado que era atualizada cedo demais; reforçadas as alturas mínimas de cartões CAT reais.
- [x] **Testes adicionados:** verificações de existência e separação desses controles, ações de progresso, troca de satélite e escopo da busca; testes completos Windows dependem da execução do CI.
- [ ] **Homologação pendente:** testes visuais de tamanho mínimo/DPI, conexão e controle físico TS-2000 e Windows 7 em equipamento real; rotor, gráficos de elevação, KML/Google Earth e outros itens amplos do backlog não fazem parte da v1.2.0.

## v1.1.3 — correção de seleção em lote e Doppler fora da visada (14/10/2026)
- [x] **Bug reportado:** na aba Satélites, Marcar todos não apresentava seleção visível e Baixar/atualizar frequências utilizava escopo inicial Selecionado, restringindo indevidamente a atualização a um único satélite; a ação parecia exigir duplo clique no satélite.
- [x] **Correção em código:** seleção explícita e persistente, checkboxes por satélite, marcação/desmarcação global ou filtrada, e download SatNOGS sequencial/cancelável para os Habilitados por padrão, sem acoplamento ao duplo clique.
- [x] **Doppler:** atualização visual RX/TX e offsets em Hz a cada segundo mesmo abaixo do horizonte; CAT autorizado separadamente, bloqueado por padrão fora da visada; opção explícita com confirmação operacional.
- [x] **Testes automatizados criados:** marcação sem frequências prévias, atualização de múltiplos NORADs, Doppler em aproximação/afastamento, persistência da configuração e proteção CAT.
- [ ] **Homologação física:** reproduzir aba Satélites e CAT/Doppler em Windows 7 e Windows 10/11, inclusive com TS-2000 conectado e satélite fora da visada; verificar temporização, comportamento do rádio e limites da API SatNOGS. Uma passagem de CI não encerra esta pendência.

## [P2] Aba Satélites — progresso central do download de frequências (14/10/2026)
- [ ] Ao clicar em **Satélites → Baixar/atualizar frequências**, exibir **janela centralizada sobre a aplicação** com barra de progresso horizontal; não depender apenas do status discreto na página.
- [ ] Mostrar **N de M satélites processados**, percentual, nome e NORAD em processamento e contadores de sucesso, sem dados, falhas e cancelados. O percentual deve medir *itens concluídos / total*, inclusive itens com erro, sem confundir progresso e sucesso.
- [ ] Permitir **Cancelar** de forma cooperativa: parar antes da próxima requisição, aguardar a atual/timeout e preservar o cache já atualizado. Evitar execuções simultâneas.
- [ ] No término, apresentar resumo com **Fechar** e erros detalhados no LOG. Atualizar a interface apenas na thread Qt por sinais, sem congelamento (PySide2/Win7 x86 e PySide6/Win10/11 x64).
- [ ] Testar escopos **Selecionado / Habilitados / Resultados filtrados**, 1 ou muitos satélites, ausência de frequências, timeouts, falhas HTTP e cancelamento; não realizar nenhum comando CAT/PTT.

## [P2] Configurações — pesquisar satélites visíveis na página principal (14/10/2026)
- [ ] Na seção **Configurações → Satélites visíveis na página principal**, adicionar **campo de pesquisa/filtro** imediatamente acima da tabela de satélites, com placeholder `Pesquisar por nome ou NORAD…` e ação **Limpar**.
- [ ] Filtrar **instantaneamente enquanto digita**, sem diferenciar maiúsculas/minúsculas nem acentos, por **nome/indicativo do satélite e NORAD ID**. Opcionalmente permitir modo **FM/SSB/CW** quando houver dados no catálogo; o filtro não depende de download prévio das frequências.
- [ ] O filtro deve **modificar somente as linhas exibidas**, nunca desmarcar, apagar ou mudar a seleção persistida. Ao limpar, todos os satélites reaparecem com seus estados anteriores.
- [ ] Exibir contador `X resultados de Y satélites · Z habilitados` e mensagem explícita quando não houver correspondências.
- [ ] Preservar os comandos existentes **Marcar tudo, Desmarcar tudo e Sugestões automáticas**; se houver intenção de aplicá-los apenas aos resultados filtrados, exigir opção de **escopo explícito**, evitando modificar inadvertidamente a seleção global.
- [ ] Atualização de tabela/filtro não pode desativar Doppler CAT, recalcular operações desnecessariamente ou enviar comandos ao TS-2000. Validar seleção individual, digitação rápida, limpeza do filtro, reinício, Windows 7 e Windows 10/11 e idiomas suportados.

## [P1] Página principal — RX/TX Doppler sempre visíveis, sem rádio e fora da visada (14/10/2026)
- [ ] **Requisito funcional do operador:** ao selecionar qualquer satélite com órbita válida e pelo menos uma frequência de transponder publicada/configurada, **exibir permanentemente na página principal a frequência nominal e a frequência corrigida em tempo real por Doppler**, **independentemente** de conexão CAT com o Kenwood TS-2000, visibilidade RF, AOS/LOS ou elevação negativa. Seleção do satélite não deve depender de duplo clique nem de abertura de outras abas.
- [ ] **Cartões operacionais próprios e sempre visíveis:** apresentar de forma destacada **RX / downlink previsto** e **TX / uplink previsto**, valores completos em MHz, correções separadas com sinal (+/- Hz), nome/NORAD do satélite, transponder/modo e indicação `EM PASSAGEM` ou `FORA DA VISADA`. O painel previsto deve ser visualmente independente dos cartões **RX/TX realmente lidos do rádio (CAT)**. Não trocar previsão por `— MHz` apenas porque o CAT está desconectado.
- [ ] **Atualização periódica incondicional:** usar temporizador de apresentação independente do CAT e da visibilidade, com recálculo mínimo **a cada 1 segundo** enquanto um satélite estiver selecionado (admitir intervalo de exibição configurável, sem depender do intervalo de comandos CAT). Atualizar imediatamente ao trocar satélite, transponder, frequência manual ou coordenadas da estação após salvar, sem aguardar um novo duplo clique.
- [ ] **Integridade do cálculo:** usar estação terrestre efetivamente salva, TLE/OMM adequado, posição/velocidade radial SGP4/Skyfield e frequências nominais imutáveis em Hz para evitar acumulação ou inversão indevida do Doppler. Respeitar diferenças de sinal entre uplink e downlink e o caso **RX-only** (mostrar RX; não inventar TX).
- [ ] **Ausência de dados:** quando não houver frequência configurada/publicada, oferecer ação clara **Selecionar ou baixar frequências**, preservando o satélite atual; quando TLE/OMM estiver ausente/vencido, exibir status específico e orientar atualização, sem apresentar valores antigos como atuais.
- [ ] **Segurança:** cálculo e exibição são **simulação/previsão**, nunca prova de escuta RF. Não executar comandos de sintonia CAT ou PTT para manter a interface atualizada. Controle automático do TS-2000 continua um recurso separado, com confirmação e políticas de visibilidade próprias.
- [ ] **Responsividade e critérios de aceite:** manter ambos os cartões completos e legíveis em tamanhos mínimos de janela, com/sem rádio conectado, satélite acima/abaixo do horizonte, antes/durante/depois de passagem, RX-only, faixas 145/435/1296 MHz, troca rápida de seleção, modos manuais, Windows 7/10/11 e escalas de DPI. Verificar números mudando em tempo real sem clique adicional.
- [ ] **Observação sobre v1.1.3:** já existe prévia Doppler calculada, mas este item exige **exibição operacional principal, permanente, independente dos cartões CAT** — não marcar como concluído apenas por haver cálculo de 1 s em um rótulo secundário.

## [P1] Interface — frequências CAT RX/TX cortadas em janelas menores (14/10/2026)
- [ ] **Reprodução visual:** no painel **RÁDIO / CAT · KENWOOD TS-2000** da página principal, os cartões **RX / DOWNLINK** e **TX / UPLINK** ficam com a linha da frequência ("— MHz" quando desconectado ou frequência real quando conectado) parcialmente ou totalmente **cortada na vertical** em certos tamanhos de janela/resoluções/escalas de DPI. Evidência: captura do operador em 14/10/2026, com os números/placeholder visivelmente encobertos pela borda inferior do cartão.
- [ ] **Ponto de investigação:** `sat_tool/app.py`, cartões `self.cat_rx`/`self.cat_tx`, construídos como `QLabel` com texto em duas linhas, `QHBoxLayout`, `font-size:18px`, `padding:12px` e `wordWrap(True)`; verificar cálculo de `sizeHint`, `minimumSizeHint`, compressão pelo layout e competição por espaço vertical com mapa/painéis vizinhos.
- [ ] **Correção responsiva:** garantir altura mínima real para **rótulo + valor + padding/borda** nos dois cartões, com políticas de tamanho Qt adequadas; impedir clipping vertical e horizontal. Permitir adaptação de fonte/espaçamento ou empilhamento dos cartões quando faltar largura, preservando o **valor completo** (frequência e unidade MHz). Não mascarar o problema apenas escondendo o texto por elipse.
- [ ] **Prioridade de informação:** mostrar primeiro e sempre a frequência CAT de RX e TX. Telemetria secundária pode reduzir espaço/ser recolhida ou entrar em área rolável; o painel central também deve permitir rolagem vertical se a altura disponível for insuficiente, sem encobrir frequências nem comandos de operação.
- [ ] **Critérios de aceite:** testar conectado/desconectado, leituras completas (ex.: `145.825.00 MHz`, `435.000.00 MHz` e faixas 1.296 MHz), janela maximizada/restaurada, dimensões mínimas permitidas, telas 1366×768/1920×1080, DPI 100/125/150/200%, fontes do Windows e Win7/PySide2 vs Win10/11/PySide6. Rótulos, valores e unidades sempre inteiramente legíveis, sem sobreposição ou cortes.
- [ ] **Não alterar** o cálculo Doppler, mapeamento MAIN/SUB, estado CAT ou comandos ao rádio: correção deve ser apenas de layout/apresentação.

## [P1] Página principal — layout de operação simplificado inspirado no HRD Satellite Tracking (15/10/2026)
- [ ] **Referência fornecida pelo operador:** interface de rastreamento do Ham Radio Deluxe (HRD Satellite Tracking), com seleção simples do satélite em menu suspenso, frequência RX/downlink e TX/uplink bem destacadas, modos operacionais fáceis de identificar, mapa orbital amplo e próximas passagens acessíveis sem navegar por várias telas. Objetivo: uso intuitivo também para quem não conhece os detalhes de transponders/CAT.
- [ ] **Aproveitar e reorganizar componentes existentes:** o PT2VHF Sat Tool já possui `sat_combo` (satélite), `mode_combo` (transponder/canal) e previsão Doppler, mas estão pouco evidentes na coluna de configuração e em rótulos secundários. Trazer **Seleção do satélite** (dropdown pesquisável por nome/NORAD, com favoritos/habilitados primeiro) e **Modo / canal publicado** para uma faixa operacional no **topo da página principal**, sempre acessível.
- [ ] **Escolha fácil do transponder:** ao selecionar um satélite, carregar serviços SatNOGS do cache e sugerir **um canal compatível com o perfil de bandas/modos**; apresentar descrições compreensíveis (**Repetidor FM RX/TX**, **Transponder linear SSB/CW, invertido/não invertido**, **Beacon/telemetria, somente RX**). A seleção recomendada deve ser identificada como *sugestão*, sem afirmar que o transponder está ativo ou habilitar TX/CAT automaticamente. Permitir alternar entre os demais serviços ou definir manualmente.
- [ ] **Frequências inconfundíveis:** exibir lado a lado e com alta legibilidade **RX / DOWNLINK** e **TX / UPLINK**, com modo correspondente, frequência nominal, **previsão corrigida por Doppler atualizada a cada segundo e offsets +/- Hz**. Em RX-only, apresentar **TX indisponível — somente recepção** sem inventar uplink. Mostrar unidades MHz no formato configurado.
- [ ] **Independência do rádio e do horizonte:** essa faixa de frequência é **previsão orbital**, funciona sem TS-2000/CAT, inclusive antes do AOS, depois do LOS e abaixo do horizonte. Separar visualmente os campos **CAT lido no rádio** dos valores **previstos/calculados**, sem colocar placeholder `—` na previsão apenas porque o rádio está desconectado.
- [ ] **Hierarquia visual da tela:** acima, **satélite + serviço/modo + RX/TX Doppler**; ao centro, **mapa com trajetória e footprint**; à direita ou painel acessível, **próximas passagens/gráficos de elevação**; controles técnicos avançados (portas COM, baud, STOP, CAT SAT/TRACE, threshold e afins) recolhidos em área específica, mantendo indicadores essenciais de CAT/segurança.
- [ ] **Fluxo básico desejado (até dois passos):** selecionar satélite → escolher o serviço quando houver mais de um. Imediatamente exibir frequências, modos e próxima passagem; o usuário não precisa abrir configurações, descobrir onde ficam dados SatNOGS nem dar duplo clique. Se faltarem frequências, mostrar **Baixar frequências** com mensagem objetiva em vez de campos silenciosamente vazios.
- [ ] **Segurança operacional:** nenhum comando de sintonia CAT, PTT ou alteração de configuração do TS-2000 pode ser disparado somente por trocar satélite/transponder ou pela atualização visual; comandos ao rádio exigem autorização conforme proteções existentes.
- [ ] **Testes e critérios de aceite:** troca rápida por dropdown, preservação do satélite selecionado, diferentes canais FM/SSB/CW e RX-only, CAT desconectado, fora da visada, múltiplas resoluções/escala DPI e Win7/PySide2 / Win10/11/PySide6. Frequências sempre completas e sem recorte; transponder e modos claramente identificados; nenhuma operação de rádio implícita. Não copiar literalmente a identidade visual do HRD: adotar somente o padrão funcional de organização.

## [P1] Operação — reorganizar CAT, mapa e frequências para janelas menores (15/10/2026)
- [ ] **Falha visual reportada em imagens de 15/10/2026:** cartões **RX / DOWNLINK** e **TX / UPLINK** da página principal ficam espremidos, cortando rótulos/valores mesmo em estado CAT desconectado; painéis de próximas passagens e telemetria disputam altura vertical. Corrigir de forma estrutural o dimensionamento Qt (`QLabel`, `QHBoxLayout`, `QSizePolicy`, `minimumHeight`, layout rolável ou redistribuição adaptativa), não apenas diminuindo arbitrariamente as fontes.
- [ ] **Frequências sempre legíveis:** manter na página principal cartões de **previsão Doppler RX/TX do satélite selecionado** com alta prioridade, visíveis com e sem rádio conectado e abaixo do horizonte; rótulo, número completo em MHz, desvio +/- Hz e modo devem caber sem clipping. **Não misturar** frequências previstas com leituras reais CAT. Em satélite RX-only, apresentar claramente TX indisponível.
- [ ] **Simplificar barra inferior de conexão:** na página principal, manter **somente o botão Conectar/Desconectar rádio** (além de um indicador de estado compacto, quando útil); **mover porta COM, atualização/lista de portas, baud rate, stop bits, botão Ativar SAT/desativar TRACE e demais controles técnicos de conexão/CAT para Configurações → Conexão CAT**, sem perder funcionalidades. Conexão rápida deverá usar a configuração persistida. Se faltar configuração ou conexão falhar, mostrar mensagem objetiva com atalho **Ir para Configurações CAT**. Não acionar SAT, PTT ou alteração de VFO automaticamente ao conectar.
- [ ] **Despoluir barra superior do mapa:** remover da **página principal** o botão **Marcar estação no mapa** e o seletor **Futuro/Passado/Ambos** (atualmente exibindo **Futuro**). Manter o cadastro/marcação de estação em Configurações; remover controles visuais, **não** a trajetória futura do mapa nem os cálculos orbitais.
- [ ] **Mover controle Trajetória para Configurações:** realocar seleção de duração (**Última passagem/2 h/5 h/10 h/24 h/Personalizado**), direção (**Futuro/Passado/Ambos**, se ainda relevante), período personalizado e preferências associadas para seção clara **Configurações → Mapa e Trajetória**. Manter valores salvos, padrão existente e atualização orbital; não exibir esses controles ao lado do mapa principal.
- [ ] **Layout adaptativo:** dar prioridade na área visível a (1) seleção simples satélite/modo, (2) frequências Doppler RX/TX, (3) mapa, (4) próximas passagens/telemetria e (5) conexão rápida. Com altura/largura restritas, permitir rolagem/recolhimento de painéis secundários, mas nunca cortar a frequência principal. A telemetria CAT pode ficar compacta ou expandível.
- [ ] **Testes e aceite:** janela maximizada/restaurada, largura/altura mínima, resolução 1366×768 e 1920×1080, DPI 100/125/150/200%, Windows 7 x86 PySide2 e Windows 10/11 x64 PySide6, CAT desconectado/conectado, satélite fora da visada, frequências de 145/435/1296 MHz e idiomas suportados. Verificar persistência após reiniciar; botão Conectar/Desconectar acessível sem rolar, CAT sem comandos involuntários e mapa livre dos controles removidos.
- [ ] **Implementação ainda pendente:** registro de backlog apenas; não alterar release existente até codificação, testes CI e validação visual.

## [P2] Referência HRD Satellite Tracking — recursos a aproveitar (15/10/2026)
- [ ] **Referência de produto:** funcionalidades descritas no site oficial do Ham Radio Deluxe Satellite Tracking (https://www.hamradiodeluxe.com/features/ e https://www.hamradiodeluxe.com/). Inspirar-se na experiência de operação e interoperabilidade, sem copiar código, marcas, recursos gráficos ou interfaces protegidas por direitos autorais.
- [x] **Rastreamento orbital ao vivo:** o projeto já emprega TLE/OMM, SGP4/Skyfield, posição, velocidade radial, azimute, elevação e visualização no mapa. Aperfeiçoar precisão, periodicidade e explicações de fonte/época dos elementos.
- [x] **Previsão de passagens:** AOS/TCA/LOS, elevação máxima, contagem regressiva e lista de passagens já existem. Pendente visualização **gráfica da curva elevação × tempo por passagem**, com identificação do período aproveitável segundo elevação mínima configurada.
- [x] **Correção Doppler RX/TX:** previsão independente do rádio e sintonia CAT TS-2000 mediante autorização já existem; continuar evolução de suporte a transponder linear inversor/não inversor, satélites RX-only, off-horizon e telemetria CAT. Nunca acionar PTT automaticamente.
- [x] **Atualização de elementos orbitais:** dados TLE/OMM via CelesTrak e frequências SatNOGS com atualização/caching separados. Pendente barra de progresso central no download de frequências e apresentação clara de atualização/validade por satélite.
- [ ] **Controle de rotor de antena (fase futura, integração opcional):** implementar camada desacoplada de hardware com drivers/protocolos abertos (priorizar Hamlib/rotctld e interfaces documentadas, avaliar Yaesu GS-232/EasyComm, sem alegar integração nativa com HRD). Permitir conexão, leitura de azimute/elevação, limites mecânicos, referência de norte, offset/calibração, estacionamento, parada de emergência e confirmação explícita antes de ativar movimento automático.
- [ ] **Rastreamento integrado rotor + CAT:** quando ambos estiverem configurados e habilitados separadamente, coordenar apontamento e ajuste Doppler por passagem, com watchdog, controles de horizon mask, velocidades/tolerâncias, parada no LOS e comportamento seguro em perda de conexão; não enviar comandos de movimento nem CAT por simples seleção do satélite.
- [ ] **Google Earth / visualização 3D (fase opcional):** avaliar **exportação KML/KMZ** de trajetória, posição/footprint e estação para abrir em Google Earth; estudar, separadamente, integração em tempo real somente se houver API oficialmente suportada e licenciamento compatível. **Preservar o mapa offline como padrão**, sem Google Earth obrigatório.
- [ ] **Operação orientada a iniciantes:** fluxo simples **selecionar satélite → serviço/transponder → frequências Doppler e próxima passagem**, avisos de TLE vencido/falta de frequências, escolha de passagens por elevação e explicação de AOS/TCA/LOS. A regra de 20° é heurística, não limiar universal nem garantia de contato.
- [ ] **Arquitetura de integração compartilhada:** manter motor orbital/dados de catálogo como fonte única de verdade para mapa, CAT, rotor futuro, previsões e alertas; eventos/sinais em thread Qt apropriada, logs auditáveis, sem bloqueio da interface.
- [ ] **Critérios de homologação:** testes simulados com diferentes satélites (SO-50, FO-29, RS-44, ISS onde houver serviço publicado) e hardware real para TS-2000/rotor; não anunciar "controle de rotor" ou "Google Earth ao vivo" antes de integração implementada e validada.

## [P2] Barra de progresso — estimativa de tempo restante em atualizações TLE/OMM e frequências (15/10/2026)
- [x] **Retorno de campo (15/10/2026):** o usuário confirmou que a atualização do aplicativo para a nova versão funcionou perfeitamente. Preservar esse fluxo OTA e sua verificação de integridade.
- [ ] **Solicitação:** no popup de atualização de dados de satélites referido pelo usuário como **atualização de TLE**, acrescentar **Tempo restante estimado** (preferencialmente mm:ss ou hh:mm:ss) ao conjunto já apresentado de barra de progresso, percentual e quantidade processada/total; exibir também **Tempo decorrido** opcionalmente.
- [ ] **Distinguir os dois downloads:** **CelesTrak TLE/OMM** atualiza elementos orbitais em lote, enquanto **SatNOGS** atualiza frequências/transponders por NORAD sequencialmente. Na v1.2.0 o popup com N/M e percentual está explicitamente implementado para **frequências SatNOGS**. Reproduzir a estimativa nele e, se a intenção for o popup orbital TLE/OMM, construir/estender o feedback de progresso desse processo com as fases reais (conexão, download, leitura/validação e carga/persistência) sem fingir atualização de um satélite por requisição quando o provedor fornece um conjunto completo.
- [ ] **Algoritmo da estimativa:** usar relógio monotônico e taxa de processamento observada (média móvel ou amortecimento exponencial), preferencialmente depois de 2–3 unidades concluídas; calcular ETA = itens ainda pendentes / taxa efetiva. Durante o início ou quando não houver dados confiáveis mostrar **Calculando tempo restante…**; atualizar rótulo periodicamente sem congelar a GUI. Evitar mudanças bruscas, números negativos e falsas promessas de precisão.
- [ ] **Tratamento de rede e fases desconhecidas:** em timeouts, servidor lento, retries, downloads sem total definido ou trabalho com progresso indeterminado, usar barra indeterminada ou estado **Aguardando resposta do servidor…**, preservar tempo decorrido e não inventar percentual, quantidade ou ETA. Ao final, indicar **Concluído** e total real; ao cancelar, **Cancelado**, preservando dados previamente confirmados.
- [ ] **Exemplo de popup:** `Atualizando dados de satélites · 38 de 120 (32%) · Tempo restante estimado: 01:45 · Tempo decorrido: 00:55` (números ilustrativos, não tempos prometidos).
- [ ] **Critérios de aceite:** testar download rápido/lento, 1 e muitos registros, falhas HTTP e timeouts, progresso com/sem total conhecido, cancelamento, finalização e aplicação em Win7/PySide2 e Win10/11/PySide6; sinais Qt thread-safe e sem alterações de CAT/PTT.

## [P1] Catálogo orbital incompleto — SO-50, múltiplas fontes e categorias (15/10/2026)
- [ ] **Problema reportado:** o HRD apresenta muito mais satélites que o Sat Tool; **SO-50** não é encontrado pelo operador. Verificação técnica: `sat_tool/catalog.py` usa SOMENTE `CelesTrak GROUP=amateur` para OMM e TLE, e `sat_tool/app.py → filter_sats` exibe somente satélites do subconjunto `enabled_satellite_ids()`. No perfil `CANDIDATES` já existe `27607` para SO-50, enquanto CelesTrak Amateur Radio e SatNOGS DB **listam SAUDISAT 1C (SO-50), NORAD 27607**; a ausência visual NÃO comprova ausência no provedor. Analisar se catalogação, atualização de cache, sugestão automática, habilitação ou pesquisa por nome estão excluindo satélites disponíveis.
- [ ] **Correção urgente de busca:** aceitar equivalências e aliases (`SO50`, `SO-50`, `SAUDISAT 1C`, `SaudiSat 1C`, `27607`); indexar nomes alternativos SatNOGS e designações OSCAR com normalização sem acentos, traços, espaços e caixa. Exibir fonte e identificação NORAD para evitar satélites homônimos. Teste obrigatório: SO-50 deve ser encontrável e selecionável mesmo com cache SatNOGS de frequências ausente ou com rádio sem bandas adequadas.
- [ ] **Separar 3 conceitos:** (1) todos os satélites conhecidos/baixados no **Catálogo**, (2) satélites **marcados para acompanhamento na página principal**, (3) satélites com **serviços de radioamador compatíveis**. Filtro FM/SSB/CW, antena/banda, status do transponder, horizonte e frequência não podem eliminar objetos da busca global. No catálogo, indicar `Sem frequências`, `Fora do perfil`, `Não selecionado` sem ocultar a existência do objeto. Distinguir ausência de elemento orbital de ausência de frequência.
- [ ] **Catálogo amplo por padrão (decisão do operador em 15/10/2026):** baixar automaticamente um conjunto abrangente de categorias orbitais para o **banco local** e só depois permitir que o operador selecione os satélites de interesse para a página principal. A primeira configuração deve incluir por padrão **Radioamadores**, **SatNOGS**, **Estações espaciais/ISS**, **CubeSats**, **Starlink**, **OneWeb**, **Meteorológicos**, **Terra/observação**, **Navegação/GNSS** e **Científicos** quando existirem grupos compatíveis no provedor. **Todos os ativos** também deve existir como opção para ampliar mais, com aviso explícito de volume. Não limitar a coleta aos satélites já marcados. Separar **categorias baixadas** de **satélites acompanhados**, permitir alternar as categorias depois, pesquisar por nome/NORAD/alias e mostrar contagens (baixados, únicos, selecionados). Deduplicar categorias sobrepostas sem perder etiquetas de origem.
- [ ] **Novas fontes de dados configuráveis:** **CelesTrak** GP/OMM JSON para grupos e CATNR (padrão), **AMSAT** distribuição de elementos orbitais amadores (incluindo formato GP/OMM JSON/XML/KVN quando disponível), **SatNOGS DB** para catálogo de satélites, nomes alternativos, status e frequências/transponders; avaliar TLE SatNOGS como fallback orbital validado, e **Space-Track** como integração opcional dependente de conta e conformidade com termos de uso. Permitir ligar/desligar fontes e mostrar origem/fonte, último sucesso, epoch/idade, total de satélites e avisos de indisponibilidade. Nunca substituir os dados orbitais do CelesTrak por registros de **frequência** SatNOGS.
- [ ] **Fusão segura pelo NORAD ID:** deduplicar o mesmo objeto presente em muitos grupos/fontes; comparar integridade, época e frescor, reter proveniência e aliases; política de prioridade documentada, rejeitar TLE/OMM inválidos/antigos e preservar último cache válido em falhas. **Não** substituir uma órbita recente por uma fonte mais antiga apenas porque o nome é diferente. Para NORAD de **6 ou mais dígitos**, manter OMM/JSON como principal: formato TLE tradicional não comporta esses IDs.
- [ ] **Consultas específicas de recuperação:** CelesTrak `CATNR=27607&FORMAT=JSON` como diagnóstico/fallback para SO-50 e qualquer NORAD válido, após cache negativo, respeitando quotas e intervalo de consultas; não criar rede obrigatória para localizar satélite já armazenado em cache. Interface deve mostrar `Satélite existe, mas não foi selecionado` quando aplicável.
- [ ] **Performance e respeito a limites dos provedores:** **Starlink/Todos os ativos** podem conter milhares/dezenas de milhares de registros. Fazer **pré-carga ampla automática em segundo plano** das categorias habilitadas por padrão, incluindo grupos grandes como Starlink, com downloads por **categoria/feed em lote** (não uma requisição por satélite); prosseguir por etapas mesmo que uma categoria falhe, preservar último cache válido e expor progresso/ETA por fase. Após a carga inicial, aplicar **atualizações incrementais/cache por grupo**, obedecendo à política de cada fonte, com deduplicação NORAD, processamento incremental e pesquisa/tabela virtualizadas. Não baixar automaticamente frequências SatNOGS para milhares de NORADs; consultar frequências prioritariamente para os satélites selecionados, em lotes controlados. Interface pronta mesmo durante downloads e operação offline pelo cache. Limitar uso de memória/CPU especialmente no Win7 x86, sem degradar mapa, Doppler ou CAT.
- [ ] **Fluxo inicial simplificado:** ao iniciar o Sat Tool com catálogo vazio, apresentar carregamento do **catálogo completo das categorias padrão** (sem exigir marcar satélites previamente). Ao concluir/parcialmente concluir, mostrar `Catálogo: N satélites disponíveis` e ação `Escolher satélites para acompanhar`; disponibilizar seleção individual, por categoria, pesquisa, marcar/desmarcar todos e **favoritos**, sem selecionar milhares de satélites na página principal automaticamente. Preservar escolhas já existentes e não alterá-las ao atualizar o catálogo; informar `ainda baixando`, `sem conexão` ou `fonte indisponível` sem confundir esses estados com catálogo vazio.
- [ ] **Interface:** Configurações → Fontes / Categorias de satélites com checkboxes, botão `Atualizar categorias selecionadas`, progresso e ETA, estado por categoria (X recebidos, Y únicos, Z habilitados); filtro de categoria na aba Satélites e dropdown principal; pesquisar em todas as categorias cadastradas, mesmo não habilitadas, com indicação `Adicionar à página principal`. Predição Doppler somente quando houver TLE/OMM válido + frequências nominais, nunca inventar serviço.
- [ ] **Testes de aceite:** verificar obrigatoriamente `SO-50`/`SO50`/`SAUDISAT 1C`/`27607` com NORAD 27607, ISS 25544, FO-29 24278 e RS-44 44881; comparação do número de satélites por grupo com o provedor no momento do teste, sem prometer igualdade exata ao HRD; download inicial/cache/offline, transição de categoria, duplicatas entre grupos, satélite sem frequência, transponder inativo, falha parcial da rede, escala Starlink, OMM 6 dígitos e compatibilidade Win7/Win10/Win11. Nenhuma operação CAT/PTT automática.
- [ ] **Estado:** backlog investigado e especificado, **implementação e homologação pendentes**; não afirmar que novas fontes/categorias já estão no app.

## [P1] Operação — remover painel lateral, unificar frequências e Auto CAT na seleção (15/10/2026)
- [ ] **Simplificar a página principal conforme captura do operador:** **retirar temporariamente da Operação** o bloco lateral inteiro **SATÉLITE E TRANSPONDER** (campo Filtrar, tabela Satélite/NORAD x Modos, detalhes extensos, foto, botão de órbitas, etc.). **Não apagar funcionalidades, catálogos, APIs, nem a seleção persistida:** continuar oferecendo seleção de satélite e serviço/transponder pelo **dropdown superior**; mover ações de atualizar catálogos/frequências e detalhes extensos para a aba **Satélites** e/ou Configurações. Remover o espaço vazio do bloco e redistribuir o mapa/painéis de forma responsiva.
- [ ] **Frequências: mesclar os 2 cartões RX e TX em UM único painel operacional**, com RX / DOWNLINK e TX / UPLINK apresentados lado a lado com frequência completa em MHz e modo (FM, USB, LSB, CW etc.). **Retirar informação visual do Doppler** (títulos "Doppler", correções +/- Hz, rodapé de previsão e textos técnicos redundantes) do painel principal; **manter internamente e aplicar continuamente a correção Doppler às frequências calculadas**, inclusive sem rádio e com satélite abaixo do horizonte, conforme requisito anterior. Uma única moldura com duas colunas, adaptando a disposição quando o espaço horizontal for reduzido, sem cortar número, modo ou unidade. Quando não houver uplink, indicar "Somente recepção".
- [ ] **Troca de satélite pelo dropdown superior deve poder sintonizar automaticamente o TS-2000 conectado:** selecionar satélite → escolher automaticamente o serviço/transponder compatível com perfil e seleção previamente salvos (ou preservar a escolha válida, se houver) → calcular RX/TX e modos a usar → **configurar VFOs e modos via CAT** de maneira coordenada, sem exigir botões separados "Aplicar frequências" e "Aplicar modo" a cada troca. Manter modo manual disponível quando não existir serviço compatível ou o operador desejar escolher outro. Indicar no painel se a sintonia foi efetivamente confirmada pelo CAT.
- [ ] **Habilitação e segurança explícitas:** devido a a alteração efetiva dos VFOs, incluir preferência **"Sintonizar rádio automaticamente ao selecionar satélite"** em Configurações → Conexão CAT, **desligada por padrão**, com explicação/consentimento do operador ao ativar. Uma vez ativada, as trocas seguintes devem ser automáticas, sem popup repetitivo; desligar deve impedir qualquer alteração automática. Rádio desconectado: somente atualizar a previsão na tela; **não enfileirar comandos para enviar depois** sem nova seleção/confirmação.
- [ ] **Gates e validação técnica:** não enviar CAT quando o rádio estiver desconectado, driver incompatível, VFO/mode inadequado, frequência inexistente ou fora do intervalo suportado, TLE/OMM inválido para frequência corrigida, satélite apenas RX com tentativa de TX, ausência de transponder selecionável ou CAT ocupado/falhando. Não habilitar PTT, transmitir, alternar para TX ou ativar modo SAT/TRACE silenciosamente; avisar quando configuração SAT for necessária. Respeitar MAIN=RX/SUB=TX do TS-2000 e transponder inversor (ex.: USB/LSB) quando aplicável. Manter diferença explícita entre previsão e leitura real CAT.
- [ ] **Controle de concorrência:** mudanças rápidas de satélite/serviço não podem executar comandos CAT concorrentes ou fazer uma resposta atrasada reverter a sintonia do último satélite escolhido. Usar fila/worker serial com identificação de versão da seleção, cancelamento/coalescência das requisições obsoletas, timeouts e feedback "Sintonizando / Sintonizado / Falhou" na thread Qt GUI; parar sintonia automática ao desconectar e nunca bloquear a interface/mapa.
- [ ] **Comportamento Doppler pós-sintonia:** preservar o mecanismo separado de **acompanhamento CAT periódico por Doppler**, com políticas de visibilidade/efeméride e opção existente fora da visada; **troca de satélite não equivale a transmitir** e não deve forçar acompanhamento CAT contínuo sem autorização correspondente. A frequência calculada na tela, porém, permanece corrigida a cada segundo.
- [ ] **Testes de aceite:** transição SO-50↔ISS↔FO-29↔RS-44; modo FM vs transponder linear normal/invertido vs RX-only, CAT conectado/desconectado, opção Auto CAT desligada/ligada, satélite fora da visada, TLE vencido, falta de frequências, troca rápida, serial lenta/falha, reconnect, VFO/mode confirmados por leitura, tela em janela pequena/alto DPI e Win7/Win10/Win11. Exigir confirmação em TS-2000 físico antes de marcar resolvido.
- [ ] **Estado:** registro de backlog; ainda não implementado. Esta solicitação **substitui o comportamento anterior de "nenhuma sintonia CAT na seleção" apenas quando a preferência Auto CAT estiver explicitamente habilitada**; permanece proibido PTT automático.

## [P1] Interface — seleção na 1ª coluna, relógio UTC destacado e versão junto ao título (15/10/2026)
- [ ] **Aba Satélites — primeira coluna Selecionado:** mover a coluna atual **Selecionado** (hoje a última, índice 7 da tabela de 8 colunas) para a **primeira coluna (índice 0)**, seguida de Satélite, NORAD, Inclinação, Período, Modos, Downlink MHz e Situação. Exibir checkbox facilmente reconhecível e centralizado, com largura compacta adequada, sem permitir que o esticamento QHeaderView.Stretch deixe essa coluna excessivamente larga.
- [ ] **Integridade da tabela após a mudança:** atualizar, em `sat_tool/app.py`, `self.catalog_table.setHorizontalHeaderLabels`, `refresh_satellite_table` (ordem das células / UserRole / colunas), `catalog_satellite_checked` (hoje testa `item.column()!=7`) e quaisquer dependências de índices, ordenação, seleção, filtro, duplo clique e atualização SatNOGS. Garantir checkboxes persistidos e indicação visual imediata ao marcar/desmarcar, inclusive após atualização, pesquisa e reinicialização. Evitar disparar handlers durante reconstrução da tabela. Verificar traduções dos cabeçalhos em todos os idiomas.
- [ ] **Topo — DATA/HORA UTC em destaque:** no cabeçalho superior da Operação, ampliar a visibilidade de `self.utc` com rótulo inequívoco **DATA/HORA UTC**, fonte maior/negrito, dígitos tabulares, contraste alto e espaço adequado, sem cortar o relógio em janela restaurada, resoluções menores ou DPI alto. Manter valor real `dd/mm/aaaa HH:MM:SS UTC`, atualizado a cada segundo pelo relógio UTC (não converter inadvertidamente para horário local); manter data e segundos visíveis.
- [ ] **Título e versão juntos:** mostrar **PT2VHF SAT TOOL · vX.Y.Z** no mesmo conjunto visual, posicionando a versão imediatamente **ao lado do nome** do programa na barra superior, com destaque consistente mas hierarquia visual (o título pode ser maior que a versão). Usar `__version__` como fonte única; não repetir a versão atual no botão de atualização. Cabeçalho deve permanecer legível em janelas pequenas.
- [ ] **Botão de atualização informa só o estado:** botão dedicado, clicável, usando **"Última versão"** quando verificação atual confirmou que está atualizado (verde), **"Versão X.Y.Z disponível"** quando nova release foi encontrada (laranja, com acesso ao fluxo de atualização), **"Verificar atualizações"** antes da primeira checagem, **"Verificando…"** durante a consulta, **"Verificação indisponível"** em falha e **"Atualização em andamento…"** durante download/instalação. Manter também estado de desenvolvimento/pre-release quando pertinente. Nunca afirmar `Última versão` sem checagem bem-sucedida.
- [ ] **Preservar atualização OTA existente:** clique no botão executa checagem quando não há release nova ou abre atualização autorizada quando há, com changelog, verificações SHA-256 e preservação dos dados/configurações; não modificar o instalador nem o mecanismo de update funcional. Respeitar preferência de incluir pré-lançamentos e a periodicidade configurada; o status do botão não deve substituir o número da versão instalada ao lado do título.
- [ ] **Testes e aceite:** conferir seleção individual, Marcar todos/Desmarcar todos, filtro e download nos escopos Selecionado/Habilitados/Resultados filtrados após mover índices; relógio UTC correto atravessando meia-noite e atualização a 1 s; atualização sem novidades, release disponível, checagem em andamento e falha de rede; layouts 1366x768 e 1920x1080, DPI 100–200%, Windows 7 x86/Qt5 e Windows 10/11 x64/Qt6, todos os idiomas. **Sem comandos CAT/PTT por alterações de UI.**
- [ ] **Estado:** item especificado e documentado; implementação e validação pendentes em próxima release.

## [P1] Operação — indicador evidente de conexão CAT com o TS-2000 (15/10/2026)
- [ ] **Pedido do operador:** exibir na **parte superior da aba Operação**, ao alcance visual imediato, um indicador de conexão com o rádio **Kenwood TS-2000**, persistente, de alto contraste e maior que o texto discreto atual da barra inferior. Manter o botão **Conectar / Desconectar** da página principal ao lado do status ou facilmente acessível.
- [ ] **Estados sem ambiguidade, com ícone + texto + cor (não depender só de cor):** **● CONECTADO AO RÁDIO** (verde, somente após sucesso de comunicação CAT/resposta válida do TS-2000), **● DESCONECTADO** (vermelho/cinza contrastante), **◌ CONECTANDO…** (âmbar), **! CONEXÃO INSTÁVEL / SEM RESPOSTA CAT** (âmbar quando leitura vencida/requisição expirada), **! ERRO DE CONEXÃO** (vermelho com detalhe). Se o link serial abre mas não se confirma uma resposta CAT do rádio, nunca mostrar como plenamente conectado.
- [ ] **Informação contextual discreta:** quando conectado, mostrar **TS-2000 · COMx** e opcionalmente última leitura CAT bem-sucedida; ao passar mouse, tooltip com porta, baud, stop bits, timestamp/idade da última resposta, SAT ON/OFF e erro atual. **SAT desligado não significa rádio desconectado**: representar o estado SAT separadamente.
- [ ] **Sincronização com eventos reais:** reagir imediatamente a conectar/desconectar, falha na abertura da COM, desconexão física/USB, timeout, leitura CAT inválida, falha/retomada de polling e fechamento da aplicação. Derivar todos os estados de uma fonte única ligada ao driver CAT e à última resposta, evitando mensagens contraditórias entre barra superior, botão, aba Configurações e painel de telemetria.
- [ ] **Tratamento da reconexão:** quando CAT se recuperar, atualizar o indicador automaticamente após resposta validada; não afirmar reconexão se apenas existir a porta COM. Nunca comandar SAT, PTT, VFO ou sintonia Doppler por mudança puramente visual do indicador, nem habilitar Auto CAT apenas porque a conexão voltou.
- [ ] **Responsividade, i18n e acessibilidade:** indicador permanece legível em janela menor/1366×768, DPI 100–200%, temas suportados e traduções PT/EN/ES/FR/DE/IT; mostrar rótulos por extenso para não depender de LED e garantir contraste acessível. Evitar piscadas constantes.
- [ ] **Testes:** conexão real TS-2000, porta configurada mas rádio desligado, USB removido, COM inválida, resposta CAT atrasada (>10 s), resposta válida após timeout, SAT OFF com CAT ON, abertura/fechamento e atualizações da interface por sinais Qt em Windows 7 x86 e Windows 10/11 x64.
- [ ] **Estado:** registro de backlog apenas; ainda não implementado nesta release.

## [P1] Alarme de aproximação AOS — popup sonoro 30 s antes do horizonte (15/10/2026)
- [ ] **Solicitação do operador:** disparar **um alerta sonoro com popup** quando faltarem **30 segundos para o AOS** (entrada no horizonte/limite de elevação adotado pela estação) do **satélite atualmente selecionado no menu superior da aba Operação**, e **somente ele**. A lista de próximas passagens, próxima passagem compatível ou favoritos não devem substituir silenciosamente a seleção como alvo do alarme.
- [ ] **Popup objetivo e visível:** mostrar **“Passagem em 30 segundos”**, nome e NORAD do satélite, modo/transponder selecionado se conhecido, horário previsto de AOS **local e UTC**, elevação máxima prevista, contador regressivo **00:30 → 00:00**, e ações **“Ir para Operação / Mostrar satélite”**, **“Silenciar”** e **“Fechar”**. Deve aparecer mesmo com a janela minimizada, usando notificação adequada ao sistema quando necessário, sem prender foco repetidamente ou interromper o CAT.
- [ ] **Som:** reproduzir sinal curto e reconhecível pelo dispositivo de áudio padrão, com ajuste em **Configurações → Alarmes/Passagens** para habilitar/desabilitar (padrão **habilitado**), volume/som e botão **Testar alarme**; manter popup visível caso áudio falhe/esteja mudo. Respeitar explicitamente uma opção **“Som desligado”** e não repetir continuamente o áudio.
- [ ] **Definição precisa de horizonte:** calcular AOS pela posição da **estação terrestre salva** e efeméride atual, documentando se usa **horizonte geométrico (elevação 0°)** ou **elevação mínima cadastrada**; por padrão usar o mesmo limiar da previsão de passagens para consistência, com indicação explícita “Limite de elevação: N°”. Permitir selecionar depois o limiar geométrico separadamente, se necessário, sem confundir os dois conceitos.
- [ ] **Temporização robusta:** atualização visual/checagem no ciclo de 1 s, cálculos de AOS feitos fora da GUI com cache e recalculados após troca de satélite, estação, limiar ou TLE. Disparar quando o tempo restante **cruzar 30 s** (janela de tolerância para atrasos de tick), sem depender de igualdade exata ou disparar atrasado após o AOS. Se o usuário selecionar um satélite faltando menos de 30 s, permitir um aviso imediato **uma única vez** antes do AOS, identificando o tempo real restante.
- [ ] **Antiduplicação e persistência:** identificar a passagem por **NORAD + início AOS UTC + estação/limiar**; avisar **uma vez por passagem**, mesmo com refresh de tela/catálogo, minimizar/restaurar ou reiniciar o aplicativo. Trocar a seleção descarta o agendamento anterior e utiliza o novo satélite; não emitir popup de satélite que já não está selecionado.
- [ ] **Condições de bloqueio:** sem posição salva, OMM/TLE inválido ou demasiado antigo, sem próxima passagem calculável, evento já iniciado (AOS expirado) ou horário em que a aplicação não estava aberta: **não gerar alarme enganoso/retroativo**; informar a indisponibilidade do cálculo na interface. O alerta é local e **não exige rádio CAT conectado, transponder ativo nem Internet em tempo real**, se houver órbita válida em cache.
- [ ] **Segurança operacional:** popup/som não deve comandar conexão COM, SAT/TRACE, sintonização VFO, Auto CAT ou **PTT** por si só. A ação “Ir para Operação” apenas navega/seleciona a tela; qualquer controle automatizado do rádio continua sujeito às permissões configuradas separadamente.
- [ ] **Testes de aceite:** satélite selecionado versus outro com AOS mais próximo; 31→30→29→0 s, relógio UTC/local, elev. mínima 0/10/20°, tick atrasado, múltiplas passagens, troca rápida de seleção, janela minimizada, áudio indisponível/mudo, popup fechado/silenciado, app reiniciado, CAT conectado/desconectado, Win7/Qt5 e Win10/11/Qt6, sem comandos de rádio involuntários. **Implementação ainda pendente.**

## [P0] TS-2000 SAT ON mas CAT não lê/sintoniza — diagnóstico SA e UI visível (15/10/2026)
- [ ] **Nova captura física v1.3.3 (15/10/2026 23:46):** estação selecionada na UI: **SAUDISAT 1C (SO-50)**, com serviço/mode no seletor superior e popup **“Diagnóstico CAT · somente leitura”** aberto. A captura está desfocada e **não permite transcrever fielmente** os comandos completos `SA/FA/FB/FC/MD`; não inventar valores exatos nem concluir sucesso de escrita. O popup somente consulta a COM e **não envia comandos de sintonia**, logo o resultado ainda não comprova APP→RÁDIO nem confirma se o Auto CAT está habilitado. Próxima evidência necessária: fechar o popup, conferir Auto CAT, clicar **Sintonizar agora**, confirmar a solicitação, capturar a mensagem persistente de status e os logs `TX FA`, `TX FC`, `TX MD`, erros/readback. Se bloqueado antes de escrever, reportar o texto exato (SAT OFF, TLE vencido, transponder etc.). Manter prioridade P0 e nenhuma declaração de correção física antes desse teste.
- [x] **Nova captura real v1.3.3 em 15/10/2026 23:40 — SAT OFF comprovado após SAT ON no teste anterior:** `ID019;`, `SA0010000;` (**SAT OFF, P3=MAIN RX/SUB TX, TRACE OFF**), `FA00145180000;` (**MAIN/FA 145.180000 MHz**), `FB00140000000;` (**VFO B/FB 140.000000 MHz**), `FC00147120000;` (**SUB/FC 147.120000 MHz**), `MD4;` (**FM**). O operador escolheu **ISS (ZARYA) / Mode V/V FM (crew R2+3) · FM RX/TX** e relata que trocar esse serviço não provoca alterações nem bip no TS-2000. **Não concluir falha serial**: seis leituras CAT tiveram sucesso. **Não concluir que SAT está ON** só porque estava antes: estado real agora é OFF.
- [ ] **Tratar seleção de serviço e CAT claramente:** `choose_mode()` atual apenas altera as previsões e chama `auto_tune_selected_satellite()`. Esta rotina sai silenciosamente quando `cat_auto_select=False` (padrão da v1.3.3) e, quando ON, bloqueia em `SAT OFF`, OMM vencido ou outros requisitos, sem escrever `FA/FC/MD`. Mostrar aviso persistente e visível no topo **“Somente previsão — rádio NÃO sintonizado: Auto CAT desligado / SAT OFF / serviço V/V incompatível”** com ação adequada e sem presumir que o estado CONECTADO implica controle. Atualizar o modo apenas se a modulação solicitada for diferente da lida; `AFSK` é representado como `FM` pelo app e `MD4;` já confirma FM, portanto **não exigir bip/alteração de modo** quando a modulação CAT permanece igual.
- [ ] **Modo SAT e serviço V/V:** para perfil ISS **Mode V/V** (uplink e downlink na mesma banda VHF), não forçar operação SAT crossband nem tentar sintonizar `FA/FC` como V/U automaticamente. Mostrar incompatibilidade clara e futura alternativa SPLIT/VFO sob autorização específica. Não alternar SAT, CTRL, TRACE, SPLIT, VFO nem PTT sem ação explícita.
- [ ] **Investigação da transição SAT ON→OFF:** guardar em log respostas SA brutas e mudanças de estado `SAT ON/OFF` com timestamp e origem (alteração física, clique “Ativar SAT”, retorno de leitura, reconexão). O app não deve exibir SAT ON só por texto de botão ou estado antigo; investigar por que mudou entre capturas sem atribuir a causa ao app ou usuário sem evidência.
- [ ] **Teste de escrita realmente conclusivo:** após garantir radio CAT conectado e `SA1…` confirmado, usar serviço V/U real (SO-50), confirmar Auto CAT ativo e `Sintonizar agora` com autorização; registrar em sequência TX/RX `SA;`, `FA;`, `FC;`, `MD;` e valores finais; distinguir **nenhum comando enviado** de **comando recusado** e **readback divergente**. Leitura `FC` no diagnóstico atual já foi comprovada, mas não escrita nem sincronização contínua.
- [x] **Evidência física adicional na v1.3.3, COM1 (captura do operador em 15/10/2026):** diagnóstico CAT **somente leitura** respondeu `ID019;`, `SA1010000;` (**SAT ON**, MAIN=RX/downlink e SUB=TX/uplink, TRACE OFF), `FA00434900000;` (**MAIN/FA = 434,900000 MHz**), `FB00145825360;` (**VFO B/FB = 145,825360 MHz**), `FC00146810000;` (**SUB/FC = 146,810000 MHz**) e `MD4;` (**FM**), sem erros informados. **FB ≠ FC no rádio físico**, confirmando que as versões antigas estavam comparando o VFO B com a frequência SUB em vez de consultar FC. Isso **comprova FC legível, mas não comprova ainda que mudanças do dial sejam refletidas continuamente, nem que escrita FA/FC funcione**. A captura mostra **ISS (ZARYA) / Mode V APRS** selecionado, enquanto o rádio está em frequências diferentes do transponder selecionado: não confundir seleção/projeção com sintonia aplicada. Próximo teste seguro: girar SUB e MAIN, repetir consulta e comparar FC/FA (sem PTT); só então tentar `Sintonizar agora` explicitamente autorizado para um satélite crossband, comparando comando TX e readback RX e log de bloqueio.
- [x] **Causa concreta de código identificada após teste físico SO-50:** o driver confundia `FB` (VFO B principal) com `FC` (frequência da sub-banda real). De acordo com o manual Kenwood TS-2000 (tabela CAT FA/FB/FC) e nota Hamlib de rig_get/set_freq, a frequência SUB deve usar `FC`. Correção candidata **v1.3.3**: `poll()` lê `FC;` para uplink, `set_frequencies()` e `set_satellite_channel()` escrevem `FC###########;` em vez de `FB`, e leitura pós-escrita valida `FA/FC`; `FB` permanece visível apenas como VFO B extra no diagnóstico. O modo MAIN só é programado com SAT P3=1 e CTRL na MAIN P4=0. Testes simulados distintos FA/FB/FC adicionados.
- [ ] **Validação física ainda necessária:** executar na nova compilação o diagnóstico somente leitura `ID/SA/FA/FB/FC/MD` e confirmar que o `FC` acompanha o display SUB ao girar o rádio. Só depois executar `Sintonizar agora` para SO-50 sem transmissão e conferir resposta FA/FC + modo MD; se FC não responder ou for diferente do esperado, não realizar sintonia CAT. **Não marcar a falta de sincronização como definitivamente resolvida sem esse teste.**
- [ ] **Novo teste físico SO-50 (relato 15/10/2026):** após selecionar **SO-50** (transponder V/U) e alterar o modo na **v1.3.2**, operador relata que **nenhuma frequência/modo se reflete no TS-2000**. Isso indica que o problema não se limita ao perfil ISS APRS mesma banda. Na análise de código, `cat_auto_select` é **OFF por padrão** e o evento `choose_mode()` não envia CAT se a preferência estiver OFF; mesmo ON, a função bloqueia por OMM > 7 dias, estação sem localização salva, falta de transponder selecionado e demais condições. Confirmar primeiro o status visível `cat_tune_status` e realizar tentativa **Sintonizar agora** (confirmada), registrando presença/ausência de `TX FA`, `TX FB`, `TX MD`, `RX FA/FB/MD`, erros e target. Não presumir falha de protocolo antes de confirmar que a tentativa alcançou o driver; não rotular a sincronia como corrigida. SAT ON, SA P3=1 e leitura física ID/FA/FB/MD já foram verificados.
- [x] **Prova física de leitura CAT recebida em 15/10/2026, v1.3.2 (imagem do operador):** `ID019;`, `SA1010000;` (SAT ON, P3=1, MAIN=RX/downlink, SUB=TX/uplink, TRACE OFF), `FA00435850000;` (**435.850000 MHz**), `FB00145825314;` (**145.825314 MHz**) e `MD4;` (**FM**). Resultado **sem erros de leitura**. Portanto, NÃO insistir em diagnosticar COM desconectada, SAT OFF ou direção MAIN/SUB invertida. A leitura RÁDIO→APP por consultas CAT está comprovada no teste; a escrita APP→RÁDIO segue NÃO comprovada. O conjunto FA/FB lido é apenas o estado que estava no rádio, não o alvo selecionado no aplicativo.
- [ ] **HIPÓTESE FORTE, ainda sem teste CAT de escrita físico:** na imagem o satélite selecionado é **ISS (ZARYA)**, transponder **Mode V APRS / AFSK RX/TX**. APRS da ISS utiliza **145.825 MHz para uplink e downlink (mesma banda V/V)**, enquanto o CAT do TS-2000 em **SAT ON** está orientado a operação cruzada (V/U, U/V). O guia Ham Radio Deluxe para TS-2000 especifica **SAT OFF + SPLIT + opcional SUB/XIT** para uplink/downlink na mesma banda. A função `transponder_options()` atualmente não identifica se as bandas de uplink e downlink coincidem, e `auto_tune_selected_satellite()` envia ambas ao driver SAT sem guardas de compatibilidade. **Diagnosticar e bloquear claramente a tentativa de CAT SAT crossband com perfil mesma-banda**, com mensagem de causa e alternativa explícita; não alterar SAT/SPLIT/XIT automaticamente. Não interpretar o bloqueio como problema serial. Referências: `https://support.hamradiodeluxe.com/support/solutions/articles/51000052576-information-on-specific-radios`, `https://www.aprs.org/iss-faq.html`.
- [ ] **Teste comparativo operacional, sem PTT:** selecionar um transponder **realmente crossband** (p.ex. SO-50, downlink próximo de 436.795 MHz / uplink próximo de 145.850 MHz conforme canal e estado publicados, sem transmitir), com SAT ON e P3=1; depois de consentimento clicar **Sintonizar agora** e conferir TX CAT `FA…;`, `FB…;`, `MD…;` no log e leituras de retorno. Comparar com tentativa ISS APRS mesma banda, mensagens de bloqueio, configuração Auto CAT, dados TLE e seleção. Caso o crossband também falhe, inspecionar imediatamente a **mensagem exata e as respostas de leitura pós-escrita** antes de alterar o driver ou liberar outra release.
- [ ] **Reprodução confirmada pelo operador na v1.3.2:** indicador **CONECTADO** com TS-2000 fisicamente **SAT ON**, mas frequências uplink/downlink calculadas no aplicativo **não sintonizam o rádio** e a sincronização ainda falha. **A v1.3.2 não resolveu a causa operacional**; foi uma release de instrumentação/diagnóstico. Não confundir previsão Doppler com leitura real CAT. Prioridade crítica; aguardar saída bruta do botão **Diagnosticar comunicação CAT — somente leitura** da v1.3.2 (`ID; SA; FA; FB; MD;`) e, conforme resultado, investigar P3, escrita `FA`/`FB` e o comando de modo MAIN antes de corrigir o driver com testes físicos.
- [ ] **Relato real do operador:** TS-2000 fisicamente em SAT ON, conexão indicada no aplicativo, mas não atualiza RX/TX nem os modos pelo CAT; numa versão antiga as frequências do rádio chegaram a aparecer na interface, mas APP→RÁDIO nunca funcionou. Usuário não localizou o botão SAT no programa. Não presumir que SAT OFF é a causa quando o rádio confirma SAT ON.
- [ ] **Regressão de visibilidade:** os cartões CAT reais (lidos por `FA;/FB;/MD;`) foram movidos da Operação para **Configurações → CONEXÃO CAT — RÁDIO** em v1.2.0, enquanto os cartões RX/TX no topo da Operação são somente **previsões orbitais**. Restaurar de forma compacta na Operação **RX CAT real / TX CAT real / modo MAIN lido / último RX válido e idade**, próximos das previsões, identificados sem ambiguidade. Se leitura falhar, mostrar `CAT SEM RESPOSTA` e o último erro, nunca confundir previsão com leitura confirmada do rádio.
- [ ] **Localização/semântica de SAT:** manter Configurações → Conexão CAT → botão **`Ativar SAT / desativar TRACE`** e opção **`Sintonizar TS-2000 ao escolher satélite (CAT automático)`**. Deixar claramente na página Operação **SAT ON/OFF lido por SA** e acesso direto à configuração (não obrigar usuário a rolar Configurações), com tooltip esclarecendo que **SAT ON no rádio não habilita automaticamente Auto CAT**, e que `Sintonizar agora` é ação manual confirmada.
- [ ] **Diagnóstico SA por parâmetros:** segundo manual Kenwood TS-2000, resposta `SA;` tem P1=SAT ON/OFF, P2=memória, **P3=orientação MAIN=downlink/SUB=uplink se 1; MAIN=uplink/SUB=downlink se 0**, demais TRACE/CTRL. O driver atual tem bloqueio `sa[4]!="1"` tanto em `set_frequencies` quanto em `set_satellite_channel`, sem explicar que SAT pode estar ON em orientação inversa. Exibir `SAT ON, MAIN/SUB invertidos` quando for este caso e instrução segura para inverter pelo painel do TS-2000. **Não** mudar orientação ou memória automaticamente sem autorização explícita, e não escrever CAT se direção de VFO for desconhecida.
- [ ] **Diagnóstico CAT de leitura isolado sem transmitir:** botão `Testar comunicação CAT` executa somente `ID; SA; FA; FB; MD;` com timestamps/resposta bruta e parse por parâmetro; registra resultado visível em Configurações e LOGs/CAT, sem comandos de escrita, SAT/TRACE nem PTT. Distinguir COM aberta, ID válido, SAT ON, MAIN/SUB, leitura FA/FB/MD válida, CAT alterável, ausência de transponder, Auto CAT desligado, TLE vencido.
- [ ] **Confirmar se o rádio reflete comandos em SAT:** comparar frequência real do painel com leituras `FA;/FB;` em variação manual controlada e com o que o operador vê. Não afirmar que APP→RADIO funciona só porque a simulação passou; investigar parsing e ordem/tempo dos comandos e permissões específicas do TS-2000 real. Validar `Sintonizar agora` com confirmação e frequências seguras, e modo MAIN/SUB.
- [ ] **Testes:** respostas reais `SA1x0xxxx...`, `SA1x1xxxx...`, SAT OFF, ID019, FA/FB/MD válido/inválido, resposta parcial, reconnect, troca de satélite, atualização com cache, Win7/PySide2 e Win10/11/PySide6, sem PTT.
- [ ] **Status:** diagnóstico inicial de código e do manual concluído; **aguardando resposta bruta SA/FA/FB/MD de rádio físico para confirmar causa**. Não marcar como corrigido nem publicar release apenas com simulação.

## [P1] Indicador CAT superior clicável — conectar e desconectar (15/10/2026)
- [ ] **Reprodução confirmada pelo operador:** na v1.3.3 o elemento superior ainda é `QLabel self.cat_indicator` (sem evento de clique); clicar em **RÁDIO DESCONECTADO** não chama `toggle_connection()`, portanto não tenta reconectar. A solução deve substituir o QLabel por `QPushButton` clicável, com estados e reconexão real.
- [ ] **Pedido do operador:** na barra superior da **página principal / Operação**, transformar o indicador **Conectado / Desconectado** com LED e texto em um **botão clicável**: quando estiver **DESCONECTADO**, clicar deve iniciar conexão CAT com o TS-2000 usando a porta COM, baud e stop bits salvos; quando estiver **CONECTADO**, clicar deve **desconectar** o rádio. Não obrigar a ir à aba Configurações ou ao botão inferior para alternar a conexão.
- [ ] **Estados visuais e ação inequívoca:** **verde ● CONECTADO → clique para desconectar**, **vermelho ● DESCONECTADO → clique para conectar**, **âmbar ◌ CONECTANDO… → botão temporariamente desabilitado**, e **âmbar/vermelho ! CONEXÃO INSTÁVEL / ERRO CAT → permitir tentar reconexão explicitamente**, nunca mostrar conectado só porque a COM está aberta sem resposta de `ID; / SA;`. Tooltip e foco por teclado devem informar a ação resultante, sem depender só da cor.
- [ ] **Uma única lógica de conexão para toda a interface:** substituir o `QLabel self.cat_indicator` da `sat_tool/app.py` por controle clicável (`QPushButton`/equivalente, conservando dimensões, cores e status), reaproveitando `toggle_connection()`, sincronizado com botão inferior `self.connection`, botão de Configurações e driver `self.radio`; refletir imediatamente estados reais de polling, falha, desconexão, reconexão, fechamento do programa e atualização OTA. Evitar reentrância por duplo clique e múltiplas tentativas de abrir a mesma porta COM.
- [ ] **Sem porta configurada:** ao clicar em DESCONECTADO, abrir aviso amigável **`Configure a porta CAT`** com ação **`Ir para Conexão CAT`** que navega diretamente a Configurações → Conexão CAT (sem iniciar tentativa inválida); mesmo tratamento para COM indisponível/rádio desligado. Preservar as configurações existentes.
- [ ] **Segurança e comportamento de CAT:** alternar o estado **somente** da conexão serial CAT; não acionar `SAT`, `TRACE`, VFO, Auto CAT, sintonia ou **PTT** por si só. Se **Auto CAT** estiver habilitado, seguir a política existente de sintonia pós-conexão que já exige SAT ON e demais pré-condições; distinguir no texto essa sintonia decorrente de configuração prévia da ação de conectar em si.
- [ ] **Teste de aceite:** desconectado→clique→conexão validada, conectado→clique→desconexão, COM vazia/ocupada, rádio desligado, timeout, desconexão física/USB, CAT degradado, cliques rápidos, repetição da tentativa após erro, sincronização de botões e relógio/indicadores, teclas Enter/Espaço, alto DPI, Win7/PySide2 e Win10/11/PySide6. Testar sem nenhum comando CAT de escrita/PTT provocado apenas pela alternância visual.
- [ ] **Status:** registrado no backlog em 15/10/2026; **não implementado** na v1.3.2.

# PT2VHF Sat Tool — backlog

## BUG crítico — Win7 não responde / Win10 encerra inesperadamente (v1.1.1)
- [x] Relato de campo em 13/10/2026: Windows 7 apresentava travamentos; depois de reinstalar o computador com Windows 10, o instalador v1.1.1 funciona, mas o aplicativo às vezes encerra repentinamente. Não há dump da falha para confirmar a causa exata.
- [x] **Defeito objetivo identificado:** `TS2000` chama o callback `MainWindow.log` no contexto de `background("cat-poll",self.radio.poll)`, e o callback escrevia diretamente em `QPlainTextEdit` fora da thread Qt GUI. Corrigido em **v1.1.2**, com sinal `Events.record` e `@Slot(str)` executado na thread principal.
- [x] **Prevenir vazamento de memória:** impor limite de 4.000 linhas no painel de LOGs CAT; os eventos persistidos têm rotação de arquivo de 2 MB.
- [x] **Diagnóstico de fechamento:** ativar `faulthandler` antes de carregar GUI, captar exceções Python do processo e das threads, gravar `%LOCALAPPDATA%\\PT2VHF\\SatTool\\diagnostics\\{events.log,native-crash.log,session.json}` e batimento a cada 30 s. Registrar sessão anterior não encerrada normalmente sem atribuir automaticamente a crash.
- [x] **QtWebEngine:** observar `renderProcessTerminated`, registrar evento e tentar recarregar mapa; manter operação principal quando o renderizador secundário falhar.
- [ ] **Confirmar causa real:** testar após v1.1.2 durante várias horas, com e sem TS-2000 CAT, com/sem Internet, com mapa ativo e com aba LOGs aberta; verificar arquivo de diagnóstico e eventos Windows na hora da falha.
- [ ] **Performance de Windows 7/10:** medir duração de `tick()` de 1 s, `update_next_indicator`, `refresh_passes`, processamento de TLE, QtWebEngine GPU e uso de memória; mover operações CAT **síncronas ainda executadas pela GUI** para fila/worker serial dedicado com segurança e confirmações antes de alterar VFOs. Validar ausência de deadlocks/concorrência e vazamento de threads.
- [ ] **Reproduzir em Win10 físico:** coletar `winver`, CPU/RAM, se rádio está conectado no instante do fechamento, porta serial, screenshot de logs, Visualizador de Eventos (eventos 1000/1001; módulo e código de exceção), sem pedir dados sensíveis desnecessários.
- [ ] **Critérios de aceite para estabilidade:** zero encerramentos inesperados e interface responsiva em sessões prolongadas (sugestão: 8–24 h) no Windows 10 e Windows 7, repetidas com CAT desconectado e conectado. Build em Windows Server não prova homologação de hardware.

## BUG v1.1.0 — Instalador x64 rejeita Windows 10 (correção v1.1.1)
- [x] **Reprodução:** em PC Windows 10 recém-formatado, o Setup da v1.1.0 x64 informa `This program does not support the version of Windows your computer is running`, antes de instalar.
- [x] **Causa verificada:** alvo `Win11-x64` configura `MinVersion=10.0.22000` no Inno Setup, restringindo explicitamente o instalador ao Windows 11; o nome da distribuição não esclarecia a incompatibilidade.
- [x] **Correção v1.1.1:** reduzir limite do instalador Qt6 x64 para `10.0.17763` (Windows 10 1809 ou posterior), alinhado à plataforma suportada pelo Qt 6.8/6.9, mantendo Windows 11 x64. Alterar workflow, instalador padrão e script de compilação local, com regressão automatizada.
- [x] **Preservar atualização OTA:** manter nomes `Win11-x64` para Setup/Portable e `AppId` da família Qt6, embora agora suporte Windows 10 x64, evitando quebrar downloads/update de instalações anteriores. No display do instalador, indicar `Windows 10/11 x64` e explicitar no README.
- [x] **Fallback:** manter instalador `Win7-x86` para Windows 10 de 32 bits e versões antigas, sem prometer que Qt6 roda nessas máquinas.
- [ ] **Homologação física:** verificar instalação e execução numa máquina real com Windows 10 1809+/22H2 x64 (Setup e Portable), preferencialmente recém-formatada, sem requisitos pré-instalados; conferir OpenGL/QtWebEngine, mapa, Python DLLs, Windows Defender/SmartScreen, atualizador e desinstalação. Verificar também fallback x86 em Windows 10 de 32 bits. CI Windows Server 2022 não comprova execução em Windows 10 real.
- [ ] **Se continuar falhando:** coletar `winver`, edição/arquitetura, nome completo do EXE, captura da mensagem e se erro ocorre ao abrir Setup ou Portable. Não recomendar desativar antivírus.

## v1.1.0 — implementações, limites e testes pendentes
- [x] **Doppler previsto imediato** ao mudar satélite/transponder, RX/TX com offsets separados e RX-only, usando estação salva e TLE/OMM em cache, sem programação CAT sem autorização.
- [x] **Proteção CAT ao trocar alvo:** suspender ajuste automático anterior e exigir nova ativação consentida; polling e escrita seriados com confirmação de retorno FA/FB.
- [x] **Formato de frequência configurável:** 426.252.12 (10 Hz), 426.252.120 (1 Hz) ou decimal 426,252120 MHz, sem perda interna de Hz.
- [x] **Satélites:** Marcar todos/Desmarcar todos diretamente na aba, selecionando catálogo todo ou somente resultados filtrados; atualização de lista e agenda em lote.
- [x] **Frequências SatNOGS:** consulta individual/selecionados/filtrados em background, progresso, cancelamento, paginação, deduplicação e cache atômico; sem misturar atualização de TLE/OMM.
- [x] **CAT TS-2000 read-only:** S-meter MAIN/SUB, potência configurada (não potência RF medida) e RM selecionado; intervalos de telemetria opcionais moderados; sem comando PTT ou TX.
- [x] **i18n inicial:** seletor PT-BR/EN/ES/FR/DE/IT com tradução dos títulos, botões e campos principais, preferência persistente e troca no aplicativo.
- [x] **Sem reformulação do layout principal:** mantidas as três colunas e barra inferior da v1.0.2, conforme decisão do operador.
- [ ] **i18n integral:** auditar traduções remanescentes de textos dinâmicos, atualizador, mapa HTML, mensagens CAT e todas as fontes externas nos seis idiomas antes de considerar cobertura 100%.
- [ ] **Homologação física:** verificar comandos SM0/SM1/PC/RM e FA/FB no TS-2000, RX/TX real e SAT MAIN/SUB; estado de transmissão apenas com leitura confiável confirmada.
- [ ] **Homologação Windows real:** abrir a v1.1.0 em Win7 SP1 físico (Qt5/portátil e instalador), Win11 x64, diferentes DPI e COM, validando tráfego SatNOGS e painel de frequências.

## UX / UI — simplificar a tela principal (aba Operação) [ADIADO — manter layout atual]
- [ ] **Objetivo:** reduzir a poluição visual e priorizar a operação de satélites, com **mapa central dominante**, passagem atual/próxima, satélite/transponder selecionado, frequências Doppler RX/TX e estado essencial do TS-2000. Preservar acesso a todas as funções existentes, sem removê-las.
- [ ] **Redesenhar por hierarquia de informação:** barra superior compacta com nome/versão, estação, fonte/idade TLE, data/hora e estado CAT; em seguida apenas uma faixa discreta para **próxima passagem + contador regressivo + AOS/LOS** (e progresso quando em passagem). Evitar repetição dessa mesma informação em vários painéis.
- [ ] **Coluna esquerda compacta:** pesquisa e seleção do satélite, modos compatíveis e escolha do transponder; mostrar inicialmente resumo com nome/NORAD/modo e frequências nominais principais. Deixar **ficha técnica extensa, foto, detalhes orbitais, filtros avançados e ações de atualização de catálogos** recolhidos em `Detalhes` / `Mais opções` ou nas abas já existentes. Não manter simultaneamente lista grande, combo redundante e ficha longa na vista básica.
- [ ] **Mapa como elemento central prioritário:** aumentar a área útil; colocar trajetória (Última passagem/2/5/10 h/personalizado), Passado/Futuro/Ambos, camadas e `Marcar estação` em **uma barra de ferramentas curta ou menu expansível**. Exibir status de órbita e referência cartográfica em um rodapé mínimo/tooltip, sem sobrepor trajetórias.
- [ ] **Coluna direita em duas seções claras:** (a) próximas passagens em lista compacta e rolável, com AOS/TCA/LOS/elevação, e (b) cartão compacto do TS-2000 com **CAT, modo, RX/TX reais, SAT**; medidores S-meter/potência/ALC/SWR e detalhes do protocolo em uma seção **expandível**. Telemetria orbital extensa (velocidade radial, distância, altitude etc.) deve ficar em `Detalhes orbitais`, mostrando apenas azimute/elevação na visão essencial.
- [ ] **Frequências sem duplicidade:** ter um destaque operacional único para **RX/downlink e TX/uplink Doppler previstos**, com valores nominais e offsets disponíveis por expansão; manter as leituras reais CAT visualmente separadas. Adotar o formato segmentado de frequência já previsto no backlog. Para satélites RX-only, ocultar TX operacional e explicar por tooltip/estado.
- [ ] **CAT na tela principal:** manter conexão/desconexão e status sempre acessíveis; recolher por padrão campos de porta COM, baud, stop bits, habilitação SAT/TRACE, calibração, limiares e comandos técnicos em `Configurações CAT`/painel avançado. **Nunca ocultar avisos críticos** ou confirmação de comandos que mudem o rádio; Doppler automático CAT deve continuar exigindo consentimento explícito.
- [ ] **Menos ruído de status:** substituir mensagens permanentes repetitivas e legendas longas por estados curtos, tooltips e `Detalhes`. Exibir alertas apenas quando pertinentes: TLE vencido, CAT desconectado se ação exigir CAT, ausência de coordenadas, canal incompatível, AOS iminente ou erro de leitura. Não usar animações piscantes ou cores vibrantes por decoração.
- [ ] **Layout responsivo e personalizável:** divisórias ajustáveis; permitir recolher painéis esquerdo/direito, maximizar mapa e abrir detalhes sob demanda. Salvar preferências de largura, painéis expandidos, modo simples/avançado e dimensões da janela; opção `Restaurar layout padrão`. Em telas de 1366×768, DPI 125–200% e Win7/Win11, evitar clipping de frequência, botões ou mapa pequeno.
- [ ] **Acessibilidade:** contraste adequado em tema escuro/claro, fontes tabulares para frequências/temporizadores, indicadores com texto + ícone (não apenas cor), foco/teclado, tooltips traduzíveis nos seis idiomas previstos e rolagem apenas nos painéis de detalhes.
- [ ] **Critérios de aceite:** na abertura, o operador deve reconhecer sem rolar **satélite selecionado, modo, próximo AOS/tempo restante, RX/TX previsto, se o rádio está conectado e o mapa**. Um clique revela detalhes; operações essenciais não exigem navegar por várias abas. Comparar capturas antes/depois e executar testes de regressão para mapa, SAT, CAT, Doppler, atualização de transponders, estados desconectados e tradução. Manter operação segura sem TX/PTT automático.

## Rádio Kenwood TS-2000 — telemetria CAT em tempo real / VU-meter e painel operacional
- [ ] Criar painel **TS-2000 em tempo real**, na aba **Operação**, com apresentação de instrumento compacto e opção de expandir os detalhes em aba ou janela destacável. Mostrar estado CAT conectado/desconectado, última leitura e qualidade/latência da comunicação.
- [ ] Apresentar **S-meter MAIN e SUB** (medidores de sinal recebido, barras graduadas e valor bruto), usando as consultas CAT **SM** documentadas pelo Kenwood. Para o MAIN a documentação indica faixa de leitura 0–30 e para SUB 0–15; rotular corretamente como **S-meter**, não VU de áudio ou dBm/RSSI calibrado. Conversão aproximada para S1–S9/+dB apenas mediante tabela calibrada/documentada; nunca inventar dBm ou sinal físico.
- [ ] Exibir **RX/TX em tempo real**, com indicador visual destacado (RX verde-água, TX vermelho), estado TX confirmado por consulta de estado CAT **somente leitura** e faixa em transmissão quando suportada; diferenciar transmissão real observada de habilitação de TX e do fato de uma frequência de uplink estar configurada. **Não enviar comandos `TX;`, `RX;` ou PTT para verificar o estado**, pois alteram o rádio.
- [ ] Exibir **modo/modulação real** (FM, USB, LSB, CW, CW-R, AM, FSK etc.), frequência CAT MAIN/SUB, RX/downlink e TX/uplink, status SAT, controle MAIN/SUB, TRACE e banda ativa. Mostrar leitura real, alvos de Doppler calculados e deltas separadamente, sem atribuir valores estimados ao rádio.
- [ ] Mostrar **potência configurada (W)** por leitura CAT `PC;` (parâmetro de potência ajustada no rádio), diferenciando-a claramente de **potência RF realmente entregue**. Não exibir `PC;` como wattímetro; só mostrar potência RF medida quando existir telemetria CAT de medidor comprovadamente compatível e devidamente validada.
- [ ] Investigar leitura de medidores CAT `RM;` — instrumento/escala SWR, ALC ou compressão — e quais leituras podem ser exibidas sem mudar o estado do medidor físico; respeitar que **SWR no TS-2000 é aplicável apenas a HF/50 MHz** segundo o manual, portanto ocultar ou marcar não disponível nas operações VHF/UHF por satélite.
- [ ] Painéis propostos: **S-meter MAIN/SUB**, **RX/TX**, **Modo RX/TX**, **Potência ajustada**, **Indicadores de ALC/SWR/COMP quando suportados**, **SAT/TRACE**, **Frequência real vs. Doppler previsto**, **CAT/porta/baud**. Disponibilizar modo compacto e ampliado, sem esconder mapa ou próximas passagens em 1366×768.
- [ ] Implementar **polling serial assíncrono** e configurável (sugestão: 1 s para S-meter/estado e 2–5 s para informações menos voláteis), evitando bloqueio da interface e saturação CAT; serializar leituras com atualização Doppler dos VFOs. Registrar amostras, exceções, timeouts e diferenças de estado no **LOGs/CAT**, com opção de ocultar logs muito frequentes.
- [ ] **Estados e segurança:** quando CAT desconectar, travar, não responder ou retornar dado inválido, marcar medidores como **sem leitura/desatualizados** e nunca manter um valor antigo com aparência de tempo real. Não iniciar TX, mudar potência, trocar modos, acionar PTT ou alterar VFOs simplesmente para consultar telemetria. Escrever configurações somente por ação específica autorizada pelo operador.
- [ ] Usar como referência primária **Kenwood TS-2000 Instruction Manual / Appendix PC Control Commands** e validar parser/formatos de `SM`, `PC`, `RM`, `MD`, `SA`, `FA`, `FB` e possíveis comandos de estado RX/TX contra documentação e respostas capturadas do **TS-2000 físico**, antes de marcar cada indicador como homologado. Testes Win7/11: SUB OFF/ON, SAT, RX, TX externo/manual, variações de potência, sinais fortes/fracos, troca rápida de banda e reconexão.

## Frequências — formato visual segmentado como no rádio (426.252.12 MHz)
- [ ] Na barra de operação, cartões CAT, frequências nominais de transponder, campos de **RX/downlink e TX/uplink**, próximas passagens e previsão Doppler, oferecer exibição segmentada no estilo rádio: **`426.252.12 MHz`**, com espaços/agrupamentos de dígitos legíveis, numerais monoespaçados/tabulares e a unidade **MHz** separada. Preservar sinal do deslocamento Doppler em Hz ao lado.
- [ ] Definir explicitamente a **semântica das casas** do formato solicitado: neste exemplo, agrupamento de **426 MHz / 252 kHz / 12 dezenas de Hz**, equivalente a **426 252 120 Hz** (426,252120 MHz). Essa pontuação é **somente apresentação**, nunca número decimal com dois pontos.
- [ ] Permitir precisão selecionável: **`###.###.## MHz`** (resolução visual de 10 Hz, ex. `426.252.12 MHz`) e **`###.###.### MHz`** (resolução de 1 Hz, ex. `426.252.120 MHz`), com alternativa decimal convencional **`426,252120 MHz`** para exibição/cópia. Arredondamento somente visual e explícito, sem perdas na frequência de 1 Hz da comunicação CAT.
- [ ] Implementar um **formatador central** de frequências, usando valores inteiros em Hz internamente e no protocolo CAT (FA/FB); todas as telas devem renderizar consistentemente inclusive 145/435/1.296 MHz, frequência ausente, RX-only, variações Doppler negativas/positivas e diferentes idiomas.
- [ ] Manter **campos de edição e copiar/colar** desambiguados: aceitar formatos válidos documentados, validar faixa física e rejeitar separadores ambíguos sem confirmação. Ao enviar CAT, nunca interpretar `426.252.12` como float nem perder os 10/1 Hz finais.
- [ ] Testes de conversão ida/volta, formatação com zeros finais, 10 Hz e 1 Hz, Doppler de poucos Hz, localização decimal pt-BR e locale EN, leitura dos VFOs, exibição Win7/Win11 e preferências de exibição persistentes.

## Internacionalização (i18n) — adicionar outros idiomas à aplicação
- [ ] Implementar seletor de **Idioma** em **Configurações → Aplicativo**, com opções iniciais **Português (Brasil)** (padrão), **English**, **Español**, **Français**, **Deutsch** e **Italiano**. Preparar arquitetura extensível para outras traduções sem duplicar telas; nomes de idioma apresentados também na língua nativa (bandeiras apenas como auxílio, nunca único identificador).
- [ ] Troca de idioma **em tempo de execução**, sem perder estação, satélite selecionado, modos FM/SSB/CW, porta CAT, preferências do mapa ou edição não salva. Persistir idioma em configuração para instalável/portátil; se alguma janela só puder ser atualizada reiniciando, avisar claramente e preservar dados.
- [ ] Centralizar todas as strings de interface por **chaves de tradução**, não por textos fixos no código. Cobrir integralmente barra superior/versão, abas Operação/Configurações/LOGs/Sobre, catálogo e fichas dos satélites, seleção múltipla, frequências/transponders, TLE/OMM, passagens e contadores, mapa HTML/SVG offline, controle de trajetória, seleção da estação no mapa, geolocalização Windows/IP/GPS/manual, CAT, Doppler, instalador, atualizador, diálogos, placeholders, tooltips, tabelas, status, avisos e mensagens de erro.
- [ ] Tradução também de **textos dinâmicos**, inclusive AOS/TCA/LOS, `em passagem`, `tempo restante`, `sem transponder`, `CAT desconectado`, `TLE vencido`, confirmação de escrita CAT, atualização de frequências, falhas de rede e nomes de unidades quando apropriado. **Não traduzir** nomes oficiais de satélites, indicativos, NORAD IDs, comandos CAT, códigos de modos e dados brutos de LOG sem semântica traduzível.
- [ ] Formatação por locale: data/hora, separador decimal, fusos (UTC/local), pluralização, números e unidades; **cálculo interno sempre UTC/número normalizado**. Entrada de latitude/longitude deve continuar aceitando formatos validados com ponto/vírgula, independentemente do idioma. Não modificar frequências ou parâmetros operacionais ao trocar idioma.
- [ ] Localizar a interface do mapa offline usando o mesmo catálogo de strings do desktop, com fallback seguro sem Internet. Aplicar tradução consistente a mensagens criadas em workers, notificações e diagnóstico, mantendo detalhes técnicos úteis.
- [ ] Fallback para **pt-BR** (ou chave identificável no LOG) caso falte alguma tradução; criar auditoria automatizada de chaves ausentes, chaves órfãs, strings fixas em português/inglês e interpolação/escapes inválidos. Documentar fluxo de contribuição e revisão de traduções.
- [ ] Testes de regressão Win7 PySide2/Qt5 e Win11 PySide6/Qt6: seleção e persistência dos seis idiomas, reabertura do aplicativo, janelas e mensagens dinâmicas, layout com textos longos, 1366×768/DPI aumentado, caracteres acentuados, Unicode, atualizador e instaladores. Verificar que **nenhuma aba permanece parcialmente em outro idioma** após mudança.

## Satélites — marcar todos / desmarcar todos na listagem principal
- [x] O código atual já dispõe de ações `Marcar tudo` e `Desmarcar tudo` em **Configurações → Satélites para a página principal**; a solicitação é disponibilizá-las também de forma direta e visível na própria área/aba de seleção de satélites, sem buscar os controles nas configurações.
- [ ] Colocar **Marcar todos** / **Desmarcar todos** ao lado da pesquisa/filtros da relação de satélites. Operar sobre **todos os satélites** ou **somente os resultados filtrados**, com indicação explícita do escopo, contadores `selecionados/visíveis/total` e opção de desfazer seleção em massa.
- [ ] Persistir seleções; atualizar imediatamente lista principal, previsão AOS/TCA/LOS, próximo satélite e modo compatível. Não confundir seleção da lista com comandos CAT; nenhuma troca em massa de VFOs, PTT ou Doppler transmitido.
- [ ] Evitar travamento com centenas de entradas (bloquear sinais enquanto marca, efetuar uma gravação e recalcular agenda uma única vez). Testar seleção vazia, mudança de filtro, listas grandes e reinicialização em Win7/Win11.

## Satélites — baixar e atualizar frequências/transponders
- [x] **Situação atual:** o cliente usa a API SatNOGS DB em `/api/transmitters/`, cache por NORAD `tx_<NORAD>.json` e o botão `Atualizar frequências / modos` para **o satélite selecionado**; há pré-busca limitada de alguns satélites da agenda. Isso não equivale à atualização completa do catálogo escolhido.
- [ ] Na **aba Satélites** e em **Configurações → Satélites**, incluir botão **Baixar / atualizar frequências** para satélite selecionado, **todos os habilitados** ou apenas os satélites filtrados, exibindo escopo, progresso `N de M`, último sucesso, quantidade de canais recebidos, fonte, erros e opção de cancelar. Atualizar a lista de modos e frequências assim que novos dados válidos forem recebidos.
- [ ] Download em segundo plano com timeout, limite de concorrência, cache/ETag quando permitido, intervalo configurável (sugestão 24 h) e respeito aos limites/políticas SatNOGS. Permitir atualização ao abrir apenas quando necessário, sem consultas em massa descontroladas nem bloqueio do mapa.
- [ ] Exibir na ficha do satélite todos os canais disponíveis com **uplink/downlink nominais (MHz)**, limites inferior/superior quando transponder linear, modo FM/USB/LSB/CW/digital, inversão, beacon/RX-only, status publicado, nome/descrição, fonte e momento da última obtenção. Deixar explícito que status da base não garante operação atual.
- [ ] Tratar satélites sem transponders cadastrados, dados incompletos, páginas paginadas/respostas vazias, falhas HTTPS/offline, registros duplicados, flags `alive`/`status` e NORAD de seis dígitos. **Preservar último cache válido** quando a consulta falhar; sinalizar cache antigo, jamais apagar frequências ao receber erro.
- [ ] **Separar completamente** atualização de frequências/transponders (SatNOGS) da atualização dos elementos orbitais **TLE/OMM** (CelesTrak). Mostrar época/idade TLE e última atualização de frequências individualmente; ambas alimentam a previsão Doppler, mas não devem ser confundidas.
- [ ] Após atualização, recalcular transponder compatível, frequências **nominais** e **Doppler previsto**, usando a estação salva; exibir diferenças RX/TX. Não retunar o TS-2000 automaticamente. Se CAT Doppler estiver ativo, exigir confirmação para mudar o transponder/frequência em uso.
- [ ] Testar Win7/11, seleção individual/em massa, SatNOGS indisponível, cache anterior, cancelamento, períodos, campos ausentes, FM/SSB/CW, linear inversor e RX-only, e consistência com próxima passagem/indicador CAT.

## BUG v1.0.2 — ao selecionar satélite/transponder, RX/TX não seguem Doppler
- [ ] **Reprodução informada pelo operador:** ao selecionar um satélite, a aplicação não ajusta as frequências RX/downlink e TX/uplink com as correções Doppler correspondentes, gerando inconsistência entre a seleção orbital e a operação esperada.
- [x] **Diagnóstico do código v1.0.2:** `choose_satellite()` e `choose_mode()` desmarcam explicitamente `doppler_checkbox`; `choose_mode()` carrega apenas as frequências **nominais** SatNOGS nos campos `down_edit`/`up_edit`; a previsão corrigida aparece em `corrected_label` no próximo `tick()` (com defasagem) e `corrected()` retorna erro quando o canal é só recepção; a atualização real dos VFOs exige acionar `Aplicar RX/TX no TS-2000` ou habilitar manualmente o Doppler automático.
- [ ] **Recalcular imediatamente ao escolher satélite:** executar cálculo de posição/velocidade radial com a **estação efetivamente salva**, TLE/OMM selecionado e transponder escolhido; mostrar **RX corrigido**, **TX corrigido**, offsets Doppler RX/TX em Hz e horário do cálculo sem aguardar o próximo tick. Na troca de transponder/mode, refazer o cálculo imediatamente.
- [ ] **Identidade das frequências:** manter as frequências nominais do transponder em seus campos de referência **sem sobrescrevê-las com valores já corrigidos**, impedindo Doppler duplo/cumulativo. Criar painel operacional destacado com frequências **alvo Doppler** e **CAT efetivamente lido** lado a lado; indicar claramente quando o CAT está desconectado, SAT OFF, fora de passagem ou TLE vencido.
- [ ] **Serviço correto:** tratar canal FM simplex/duplex, transponder linear SSB/CW com inversão e posição escolhida dentro do passband; para beacon/telemetria somente RX, calcular e exibir RX Doppler sem exigir TX e **jamais inventar uplink**. Se não houver transponder válido, avisar em vez de manter valores de satélite anterior.
- [ ] **Seleção e modo Doppler:** remover a perda **silenciosa** do modo de acompanhamento ao mudar satélite/transponder. Distinguir **prévia automática em tela** (sempre que houver dados válidos) de **controle automático CAT** (ação explícita e consentida). Se a sessão de CAT Doppler estiver ativa, ao mudar de satélite impedir mudança silenciosa da sintonia: suspender escrita até confirmar o novo alvo e critérios de segurança, preservando no painel o estado anterior e a explicação da suspensão.
- [ ] **CAT TS-2000 — quando autorizado:** validar rádio conectado, SAT confirmado, VFO MAIN RX/SUB TX conforme comando CAT correto, época orbital vigente, transponder com frequências válidas e passagem acima da elevação mínima; então aplicar RX/TX corrigidos e continuar atualizando no intervalo configurado/limiar em Hz. Quando fora de passagem, **somente prever**, sem retunar o rádio. Nenhum comando PTT/TX acionado pelo aplicativo.
- [ ] **TLE/OMM:** identificar fonte, época e idade dos elementos orbitais; atualizar a projeção com os dados em cache no ritmo do acompanhamento, não fazer download a cada segundo. Com TLE antigo (>7 dias por padrão), ausência de localização salva ou dados orbitais inválidos, informar razão e bloquear escrita CAT automática.
- [ ] **Concorrência e integridade:** serializar escrita/polling CAT, sincronizar leitura de retorno FA/FB e comparar frequência comandada versus confirmada. Na seleção rápida entre satélites, não aplicar comandos atrasados de satélite anterior; cancelamento/timeout devem preservar valores reais e registrar diagnóstico no LOGs/CAT.
- [ ] **Teste de regressão (Win7/Win11 + TS-2000 físico):** troca de satélite e transponder, FM/SSB/CW, linear inversor/não inversor, apenas RX, Doppler aproximando/afastando, diferença RX/TX e ordem dos VFOs, correção imediatamente na interface mesmo offline, CAT conectado/desconectado, SAT ON/OFF, AOS/TCA/LOS, horizonte/elevação mínima, TLE vencido, valores ausentes, sinal de ajuste e troca rápida de satélite. Não confundir testes de software com homologação do TS-2000 real.

## v1.0.2 — seleção da estação no mapa: implementação e testes
- [x] Botão **Marcar estação no mapa** na aba Configurações e na barra da aba Operação, com modo de edição explicitamente ativado.
- [x] Mapa Natural Earth offline: clique para marcar, arraste do marcador, zoom, pan e conversão de pixels/SVG/viewport para latitude/longitude WGS-84.
- [x] Painel de prévia com campos numéricos, botões **Copiar**, **Restaurar anterior**, **Confirmar posição**, **Cancelar** e marcador distinto do ponto salvo.
- [x] Prévia não persiste configuração, não conecta o rádio, não executa CAT, Doppler automático ou PTT. Confirmação preenche campos e retorna à aba Configurações; salvar permanece operação separada.
- [x] Correção de integridade: cálculos orbitais, passagens, telemetria e Doppler usam **somente a estação salva**; edição de latitude/longitude não aplica nova estação antes de Salvar.
- [x] Validação de coordenadas e respostas JavaScript do mapa, rejeitando parâmetros inválidos/não finitos/fora do WGS-84.
- [x] Sem consulta a provedores externos de mapas nem necessidade de GPS ou serviço de localização Windows para posicionar marcador.
- [ ] Homologar visualmente arraste/zoom, atualização após Salvar, alta DPI e diferentes resoluções no Win7 SP1 real e Win11, incluindo HTML/QtWebEngine legado.
- [ ] Verificar precisão de estações com GPS de referência: Natural Earth é mapa mundial, não substitui mapa de ruas/cadastro GPS preciso.
- [ ] Homologar no rádio físico os comandos CAT e Doppler, que permanecem protegidos nesta entrega.

## Configurações — marcar a localização da estação diretamente no mapa
- [ ] Criar recurso **“Marcar estação no mapa”** na aba **Configurações → Estação terrena**, disponível também como atalho no mapa da aba **Operação**. Abrir o mapa-múndi existente (vetorial/offline) em **modo de seleção de localização**, sem interferir na navegação ou seleção normal de satélites.
- [ ] Permitir **clicar no ponto correspondente à antena/estação**, colocar um marcador temporário PT2VHF (indicativo atual) e converter corretamente a posição do clique para **latitude/longitude decimais assinadas (WGS-84)**, inclusive com zoom, pan, redimensionamento, DPI elevado e telas Windows 7/11.
- [ ] Permitir **arrastar o marcador**, dar zoom, centralizar no marcador, copiar as coordenadas e ajustá-las numericamente; toda mudança deve atualizar imediatamente a prévia das coordenadas e vice-versa.
- [ ] Exibir no painel de revisão as **coordenadas anteriores** e as **coordenadas propostas**, com latitude/longitude (precisão adequada), indicação da fonte **“Selecionada manualmente no mapa”**, indicativo e data/hora da seleção. **Altitude não deve ser inferida** da cor do mapa ou fixada em zero; conservar a altitude cadastrada ou solicitar valor explícito.
- [ ] Incluir ações **Confirmar posição**, **Cancelar**, **Restaurar posição anterior** e **Usar localização atual já cadastrada**. Cancelar ou fechar o modo seleção **não** altera os campos nem a estação persistida.
- [ ] Após confirmar o marcador, **pré-preencher** latitude e longitude na aba Configurações e solicitar o clique separado em **Salvar estação**, mantendo a proteção já adotada para GPS/IP: sem gravação ou alteração operacional silenciosa.
- [ ] Após salvar, atualizar o marcador definitivo da estação na aba Operação, recalcular AOS/TCA/LOS, azimute, elevação, distâncias, trajetória e Doppler com a **estação confirmada**; atualizar o contador da próxima passagem e limpar avisos antigos de cadastro. Se não houver TLE/OMM, informar essa pendência sem perder o cadastro.
- [ ] Manter a opção manual, Windows, IP aproximado e GPS NMEA como **fontes alternativas e independentes**, sem transmissão de coordenadas para provedores externos para marcar o ponto no **mapa offline**.
- [ ] Diferenciar visualmente **marcador em edição** (prévia) e **marcador salvo/ativo**; não reposicionar automaticamente a estação ao clicar em satélite, trajetória, footprint ou controles de zoom fora do modo de edição.
- [ ] Integrar o seletor ao mapa HTML/SVG com comunicação segura QtWebEngine ↔ Python, sem executar comandos CAT nem iniciar PTT/TX; limitar eventos aceitos a coordenadas válidas e não confiar em strings arbitrárias da página.
- [ ] Testar cliques e arraste em zoom/pan, 1366×768, maximizado, escala DPI, proximidades de ±180° de longitude e ±90° de latitude, Windows 7 (Qt5) e 11 (Qt6), modo offline, ausência de estação, posição já cadastrada, cancelamento, recarga de aplicativo e nova previsão após salvar.

## v1.0.1 — localização manual/Windows/IP/GPS e distribuição
- [x] Fonte de localização selecionável em Configurações: Windows, IP aproximado (opt-in), GPS serial NMEA e entrada manual.
- [x] Fallback claro quando `QGeoPositionInfoSource.createDefaultSource` retorna `None`, sem exigir instalação de GPS/driver e sem apagar cadastro anterior.
- [x] IP via HTTPS com consentimento explícito e aviso de compartilhamento do IP público; resultado rotulado aproximado, sem altitude ou precisão inventadas.
- [x] Receptor GPS serial independente da porta CAT do TS-2000, leitura NMEA RMC/GGA somente RX, validação de checksum e fix; timeout e sem PTT.
- [x] Pré-visualização e confirmação de coordenadas antes de preencher; clique separado em Salvar estação; nenhuma aplicação automática à estação/radio.
- [x] Testes unitários de parsers, faixas/hemisférios, consulta IP, privacidade, preservação dos campos, ausência de CAT na porta GPS.
- [ ] Homologar a geolocalização no Windows 7 SP1 e Windows 11 físicos, com permissão de localização e diferentes adaptadores GPS NMEA; comparar precisão com GPS de referência.
- [ ] Confirmar operação completa do CAT TS-2000 e atualização Doppler em hardware real, mantendo transmissão desativada até autorização do operador.

## BUG — Obter coordenadas do computador: provedor de localização indisponível (13/10/2026)
- [x] **Diagnóstico da captura:** ao pressionar `Obter coordenadas do computador`, aparece o diálogo `Localização indisponível` com a mensagem `O sistema não forneceu um provedor de localização`. O código atual usa `QGeoPositionInfoSource.createDefaultSource(self)` e recebe `None`, isto é, **não há provedor de posicionamento disponível via QtPositioning naquele ambiente**. Isso não significa que a estação mudou de lugar nem que a latitude/longitude tenham sido apagadas.
- [x] **Corrigir a experiência Windows 7/11, instalado e portátil:** detectar a ausência de provedor **antes** de solicitar coordenadas e apresentar alternativas objetivas na própria aba, em lugar de um pop-up genérico: **Inserir manualmente**, **Obter localização aproximada por IP (opcional)** e, quando existir dispositivo compatível, **Usar GPS conectado**. Não prometer localização GPS do computador quando não houver hardware/serviço disponível.
- [x] **Fallback por IP somente após consentimento explícito**, com URL/provedor HTTPS, política de privacidade, dados enviados (IP público e metadados básicos da requisição), timeout, tratamento offline e possibilidade de desativar. Rotular como **aproximada (cidade/região, não posição da antena)** e exibir precisão estimada quando o serviço informar; não gravar automaticamente nem habilitar cálculos de operação/transmissão sem revisão do operador.
- [x] **GPS opcional**: avaliar NMEA de receptor serial/USB e/ou GPS conectado ao sistema para precisão real; não confundir **porta CAT do TS-2000** com porta GPS. Prever detecção e escolha explícita da origem. Não transformar isto em dependência obrigatória.
- [x] **Preservar campos existentes** quando a busca falhar/expirar/for cancelada. Preencher latitude e longitude somente com resposta válida e com confirmação, aceitar hemisférios/sinais, validar intervalos e mostrar fonte, timestamp e estimativa de precisão. Altitude ausente ou inválida não deve ser substituída por zero silenciosamente.
- [ ] **Testar** sem provedor Qt, permissão negada, serviço Windows desligado, resposta tardia/timeout, Windows 7 SP1 (PySide2/Qt5) e Windows 11 (PySide6/Qt6), rede offline, IP sem precisão suficiente, GPS serial desconectado e coordenadas anteriores já salvas. As previsões AOS/TCA/LOS e Doppler devem usar apenas a estação efetivamente confirmada pelo operador.
- [x] Atualizar texto de ajuda do botão para `Obter localização (quando disponível)`; permitir escolher a fonte e abrir ajuda de configuração/permissões do Windows quando aplicável. Registrar o motivo em LOGs sem vazar coordenadas exatas a serviços externos sem autorização.

## v1.0.0 — entregas e limites de validação
- [x] Selecionar a próxima passagem por satélite habilitado, modos FM/SSB/CW e bandas da estação usando canais publicados no SatNOGS.
- [x] Indicador com nome/NORAD associado à agenda, AOS/TCA/LOS, elevação máxima, contagem regressiva até AOS e tempo restante até LOS; barra de progresso.
- [x] Exibir RX/downlink e TX/uplink **calculados e rotulados como previsão Doppler**, com offsets separados em Hz; previsão futura usa AOS e passagem ativa usa hora atual, baseada na época OMM/TLE.
- [x] Respeitar RX-only, transponder linear normal/invertido, TLE vencido (>7 dias), sem CAT automático ao clicar no evento.
- [x] Controles de trajetória principal: Última passagem, 2/5/10/24 h, personalizado 0,5–48 h e modos Passado/Futuro/Ambos, com escolhas persistentes e worker orbital.
- [x] Trajetória passada reconstruída em linha sólida e prevista em tracejado; segmentação no meridiano de 180°; cálculo em cache sem downloads no refresh visual.
- [x] Corrigir o CSS legado do mapa (`inset` → bordas explícitas) para mitigar renderização reduzida no QtWebEngine do Win7; limpar aviso de estação quando mapa renderizado.
- [x] Preservar instalador e portátil **.exe direto** (Win7 e Win11); ampliar testes automatizados para janelas temporais, serviços FM/SSB/CW, beacons e Doppler.
- [ ] Validar **visualmente** janela redimensionada e mapa no Windows 7 SP1 físico, trajetória escolhida e contador em passagem real; conferir precisão com AMSAT/SatNOGS e a época orbital.
- [ ] Validar Doppler real no Kenwood TS-2000 via CAT, identificação dos VFOs, inversão, comandos SAT/TRACE, leitura MAIN/SUB e atualização ao alterar o rádio manualmente.
- [ ] Verificar transição automática AOS/LOS com satélites simultâneos e banda VHF/UHF, bem como atualização e migração do EXE portátil em Windows 7/11 reais.
- [ ] Funcionalidade de fotos e status operacional de todos os satélites depende de dados externos e licença confirmada; catálogo Orbital não certifica satélite ativo.

## Mapa principal — janela configurável de visualização da trajetória orbital
- [ ] Adicionar controle compacto **Período da órbita / Trajetória** à barra do mapa, para escolher a janela temporal representada na tela. **Sugestões** de presets: **Última passagem**, **2 h**, **5 h**, **10 h**, **24 h** e **Personalizado**; os períodos não são limites fixos e poderão ser alterados após testes de usabilidade.
- [ ] Diferenciar claramente **histórico da trajetória** (trecho já percorrido, linha sólida), **posição atual** (marcador de satélite) e **trajetória futura prevista** (linha tracejada). Oferecer opções separadas `Passado`, `Futuro` ou `Ambos`, com indicação explícita do intervalo, evitando confundir histórico calculado com posições recebidas.
- [ ] O preset **Última passagem** significa, quando houver posição da estação, a passagem anterior em relação ao horizonte/elevação mínima cadastrada; se não houver estação configurada, indicar indisponibilidade e usar um período de tempo selecionável, sem inventar AOS/LOS.
- [ ] Em 2/5/10 horas, interpretar o valor conforme `Passado`, `Futuro` ou `Ambos`; para `Ambos`, separar duração de cada direção ou informar claramente como a janela é dividida, sem ambiguidade.
- [ ] Exibir início/fim em **data e hora local**, com opção UTC; manter indicação de **época TLE/OMM**, validade e se o trecho é previsto ou reconstruído matematicamente. Orbitas anteriores não equivalem a histórico real de telemetria.
- [ ] Atualizar a linha da órbita e footprint para o satélite atualmente selecionado, preservar a posição de mapa/zoom ao trocar o período e permitir exibir a cobertura opcionalmente. Renderizar corretamente cruzamentos da linha internacional de data (±180°), sem criar saltos retos pelo mapa.
- [ ] Preservar escolha entre sessões e adicionar botão `Padrão` (sugestão inicial: **2 horas futuras**) sem obrigar o operador a utilizar os presets.
- [ ] Calcular amostras orbitais localmente a partir do TLE/OMM em cache, em worker com passo temporal adaptativo, simplificação de trilha e limite de pontos para evitar travamentos no Windows 7 e 11; **não disparar requisições TLE** ao mover o controle.
- [ ] Testar 2/5/10/24 h, janelas customizadas, órbitas múltiplas, virada de dia, passagem pelo antimeridiano, TLE antigo, resize/zoom, ausência de estação e preservação de preferências.

## Operação — frequências da próxima passagem com Doppler baseado em TLE/OMM
- [ ] No indicador de **Próxima passagem** e **Em passagem**, mostrar satélite, modo operacional escolhido (FM, SSB, CW etc.), transponder/canal, frequência nominal de **RX/downlink** e **TX/uplink**, mais as frequências calculadas com Doppler e offsets assinados em Hz (MHz com 6 casas decimais).
- [ ] Calcular Doppler a partir do **TLE/OMM válido**, posição/altitude da estação e velocidade radial satélite–estação pelo mesmo modelo SGP4/Skyfield do mapa e das passagens. Calcular separadamente compensação de RX/downlink e TX/uplink; nunca usar uma correção fixa.
- [ ] **Antes do AOS**, indicar frequências Doppler **previstas para o AOS**, identificadas como previsão futura e não sintonia atual do rádio. Opcionalmente permitir inspeção das frequências previstas em TCA e LOS.
- [ ] **Durante a passagem**, atualizar as frequências Doppler calculadas em intervalos configuráveis (padrão 1 segundo), com tempo remanescente até LOS; após LOS, selecionar automaticamente o próximo satélite compatível.
- [ ] Em transponders **SSB/CW lineares**, respeitar banda, ponto escolhido no passband, transponder normal/invertido e pareamento RX/TX. Em FM, usar o canal nominal correto. Para **beacon e recepção apenas**, mostrar TX indisponível; não inventar uplink.
- [ ] Separar visualmente **frequência publicada pelo provedor**, **frequência prevista calculada** e **frequência realmente lida via CAT do TS-2000**. Sem CAT conectado, exibir somente a previsão; não indicar que VFOs foram alterados.
- [ ] Exibir **fonte, época (epoch), idade e última obtenção do TLE/OMM**. Se os elementos estiverem vencidos ou ausentes, avisar e bloquear **escrita automática de Doppler ao CAT**; nunca disfarçar dados antigos como atuais.
- [ ] Atualizar TLE/OMM pelo intervalo configurado e política do provedor, usando cache; **não baixar TLE a cada segundo**. Aplicar filtros de modos/bandas, satélites habilitados e altitude mínima da estação.
- [ ] A seleção/click da passagem pode preencher o painel de planejamento, **mas não deve conectar, habilitar SAT, transmitir, acionar PTT ou reprogramar VFOs sem autorização explícita**.
- [ ] Testar FM, SSB, CW, inversão, beacon RX-only, AOS/TCA/LOS, dados orbitais vencidos, ausência de transponder, troca de satélite e comparação entre cálculo e leitura CAT.

## Operação — indicador de próxima passagem compatível e tempo restante
- [ ] Adicionar **indicador permanente e destacado no topo da aba Operação**, junto à versão/estado do rádio ou acima do painel "Próximas passagens", mostrando **satélite correspondente (nome + NORAD), modo de operação compatível (FM/SSB/CW e futuros), data/hora local de AOS, TCA e LOS** e **contagem regressiva**.
- [ ] Usar **somente os satélites habilitados pelo operador** em Configurações → Satélites e o **perfil operacional da estação** em Configurações → Rádio: modos marcados, capacidades RX/TX por banda/VFO, transponder/canal disponível, elevação mínima e localização. Não usar satélites meramente catalogados ou com modo incompatível para o indicador principal.
- [ ] Distinguir serviços **FM, SSB (USB/LSB de transponder linear), CW bidirecional, beacon CW somente RX, digimodos e telemetria**. Não considerar um beacon como transponder para QSO; mostrar *RX apenas* quando aplicável. Respeitar o modo escolhido (um ou vários) e permitir o usuário alternar rapidamente os modos filtrados sem reabrir Configurações.
- [ ] **Antes da passagem (AOS futuro)**: exibir `PRÓXIMA PASSAGEM · RS-44 · SSB · em 00:18:42` e, logo abaixo, data/hora AOS, TCA, LOS, elevação máxima prevista e frequências publicadas para o modo compatível (se existirem). Para intervalos longos usar dias/horas/minutos; atualizar contador visual a cada segundo.
- [ ] **Durante a passagem (AOS ≤ agora < LOS)**: destacar `EM PASSAGEM · RS-44 · SSB · resta 00:06:31`, exibir barra de progresso **AOS → TCA → LOS**, máxima elevação, azimute/elevação atuais e, opcionalmente, tempo até ou desde TCA. Se houver várias passagens simultâneas compatíveis, priorizar **a atual** por critério documentado (ex.: maior elevação atual), com acesso às demais.
- [ ] **Após LOS**: mudar automaticamente para o próximo evento elegível (sem contador negativo ou horários vencidos); transição AOS/LOS determinística com hora UTC internamente e conversão à hora local apenas na apresentação. Destacar fusos e passagens que cruzam meia-noite.
- [ ] **Interação:** clique no indicador seleciona o satélite e seu serviço/transponder compatível na lista lateral e no mapa, destaca a linha da agenda e mostra suas frequências de uplink/downlink; **não conectar, transmitir, ativar SAT, reprogramar VFO ou iniciar Doppler automaticamente**.
- [ ] **Cores e estados:** verde-água durante passagem, azul para próxima passagem, âmbar para dados incompletos/próximos de vencer; apresentar ícone/texto além da cor. Mostrar `Nenhuma passagem compatível no período` se a lista filtrada estiver vazia, ou aviso objetivo se faltarem estação, dados TLE/OMM, status de canal ou seleção de modos.
- [ ] **Integridade dos dados:** agenda e indicador devem utilizar exatamente a mesma previsão orbital e os mesmos filtros, recalculando quando mudar TLE/OMM, estação, bandas, modos, satélites habilitados ou janela de previsão. A animação do contador deve usar tempo monotônico/referência do relógio sem disparar download de TLE a cada segundo. Dados desatualizados não podem ser apresentados como passagem confirmada; o status de funcionamento do transponder exige evidência atual.
- [ ] **Testes Win7/Win11:** FM somente, SSB somente, CW somente, vários modos, beacon RX-only, banda incompatível, duas passagens simultâneas, antes/exatamente em AOS, TCA e LOS, virada do dia, mudança de timezone/relógio, cache TLE expirado, perda temporária de Internet e nenhum satélite correspondente. Layout não deve sobrepor o mapa ou cortar textos em 1366×768 / DPI ampliado.

## Validação visual — Windows 11 (13/10/2026)
- [x] **Aplicativo aberto no Windows 11 — v0.2.1:** captura enviada pelo usuário mostra interface PT2VHF Sat Tool renderizada; confirmação visual de inicialização, sem atestar se era instalador ou portátil.
- [x] **Mapa vetorial offline preenche a coluna central no Win11:** diferentemente do teste fotográfico no Win7, o mapa-múndi, linha da órbita selecionada, footprint, marcador de satélite ISS (ZARYA) e estação PT2VHF estão desenhados em tamanho adequado. Sem mensagem de HTTP 418 visível na captura; não significa teste prolongado de rede.
- [x] **Previsões exibidas para a estação no Win11:** painel `Próximas passagens — 36 h` contém linhas com AOS, TCA, LOS, elevação máxima e modos; a estação PT2VHF está visível no mapa. Dados ainda não foram conferidos independentemente quanto à exatidão orbital.
- [x] **Indicador CAT coerente ao desconectar:** rádio Kenwood TS-2000 aparece como **Desconectado**, RX/TX reais não exibidos nos cartões; números Doppler no rodapé são apenas cálculos, não leituras ou confirmação de sintonia do TS-2000.
- [ ] **REGRESSÃO DE MENSAGEM DESATUALIZADA:** sob o mapa permanece o texto `Para ver órbitas/passagens, cadastre sua estação. Cadastre latitude e longitude na aba Configurações` apesar de o Win11 já apresentar PT2VHF no mapa, métricas orbitais e próximas passagens. Limpar a mensagem quando o cadastro estiver válido e a primeira órbita for renderizada; mostrar a mensagem apenas se latitude/longitude faltarem ou forem inválidas, com testes ao salvar localização, trocar abas e reiniciar.
- [ ] **Separação de dados CAT:** tornar ainda mais explícito que valores RX/TX nos cartões vêm **somente de CAT confirmado**, enquanto frequência nominal e Doppler do rodapé são **estimativas calculadas**; ao desconectar, nunca apresentar cálculo como telemetria efetiva.
- [ ] **Avaliar layout em 1366×768 ou alturas próximas:** conferir se lista lateral e campos de frequências nominais são roláveis e não ficam inacessíveis atrás da faixa CAT inferior. Windows 11 com tamanhos de janela pequenos, escala 125–200% e Windows 7 serão testados separadamente.
- [ ] **Pendente de homologação:** interface testada visualmente, mas **nenhuma confirmação** de rádio conectado, leitura serial real, correção CAT de Doppler, transmissão ou validação temporal de previsões.

## Validação de campo — Windows 7 SP1 (13/10/2026)
- [x] **Instalação e abertura:** usuário apresentou foto da janela do PT2VHF Sat Tool funcionando no Windows 7, com abas, catálogo lateral, painel de passagens e comandos CAT visíveis. Confirma abertura básica; **não** certifica funcionamento integral, CAT, Doppler ou previsões.
- [ ] **REGRESSÃO VISUAL — MAPA OFFLINE COM TAMANHO INCORRETO NO WINDOWS 7:** captura mostra o mapa e seus controles renderizados como **um retângulo pequeno no canto superior esquerdo** da área central, enquanto quase toda a região prevista para mapa permanece vazia/azul. A base vetorial parece ter sido carregada, porém não se ajusta ao tamanho disponível. Corrigir layout/viewport da página HTML/SVG hospedada em `QWebEngineView`/PySide2/QtWebEngine no Windows 7; testar primeiro renderização em maximizado e após redimensionamento, resolução e DPI. Verificar `setHtml` com base URL, dimensões do viewport, repaint/resize e aceleração gráfica/driver. Considerar fallback robusto compatível com Qt5 para desenhar o mapa, sem reintroduzir tiles bloqueados ou dependência de CDN.
- [ ] Teste de regressão específico: no Win7, mapa deve preencher toda a coluna central, preservar proporção cartográfica e manter visíveis a órbita, posição da estação/satélite, legenda e os botões de zoom após redimensionar a janela, alternar de abas e alterar DPI.
- [ ] Verificar cadastro de latitude/longitude (a captura mostra aviso **Cadastrar a estação** e agenda de passagens vazia); não interpretar ausência de passagens como bug antes de cadastrar coordenadas válidas. Após salvar a estação, confirmar previsão AOS/TCA/LOS para satélites habilitados.
- [ ] Homologar portas COM, leituras CAT, atualização Doppler e atualização automática em hardware real separadamente.

## v0.2.1 — layout aprovado, identidade visual e mapa offline
- [x] Adotar tela **Operação** de três colunas: satélites/modos na esquerda, mundo/órbita no centro e agenda/telemetria CAT à direita.
- [x] Aplicar cabeçalho e paleta do PT2VHF Sat Tool, gerar ícones multirresolução e embuti-los no EXE instalável e portátil de ambos os Windows; `SetupIconFile` no Inno Setup.
- [x] Inserir lista de satélites selecionáveis na esquerda, sincronizada com seletor NORAD/modos e filtros, sem eliminar o formulário de frequências manuais.
- [x] Criar painel de frequências **RX FA e TX FB realmente lidas**, modo MAIN e SAT à direita, com status claro de desconexão, ausência/erro de CAT e leitura antiga.
- [x] Substituir integralmente os tiles bloqueados por HTTP 418 por **mapa vetorial offline Natural Earth de domínio público**, com zoom e arraste, sem dependência de Leaflet/CDN.
- [x] Preservar cálculos de órbita, footprint, AOS/TCA/LOS, correção Doppler e CAT existentes.
- [x] Atualizar README e testes automatizados para exigir marca + mapa offline nos executáveis e quatro arquivos `*.exe` (Win7/Win11, Setup/Portable).
- [ ] Homologar experiência visual real em Win7/11, tamanhos de tela pequenos, alta DPI e QtWebEngine; verificar ausência do erro HTTP 418 no hardware do operador.
- [ ] Homologar CAT TS-2000 real e atualização in-place de cada tipo de EXE; não assumir uso de RX/TX sem leitura CAT confirmada.
- [ ] Confirmar identidade visual como definitiva e validar variantes de ícones/tema claro; próxima etapa possível: thumbnails por satélite à esquerda e mais refinamento da responsividade.

## Identidade visual oficial — PT2VHF Sat Tool
- [x] Definir conceito visual e produzir arquivos SVG vetoriais como base de marca em `assets/branding/`, com documentação em `docs/BRANDING.md`.
- [ ] Padronizar **símbolo de satélite, órbita terrestre e ondas de RF**, logotipo horizontal `PT2VHF SAT TOOL` e assinatura reduzida para áreas compactas. Evitar logotipos de fabricantes/AMSAT/organizações externas.
- [ ] Integrar ícone oficial na janela principal, barra de título, taskbar/Alt+Tab, bandeja (se implementada), notificações, diálogos, janelas auxiliares, splash de inicialização e tela **Sobre**.
- [ ] Compilar `.ico` multirresolução (16, 24, 32, 48, 64, 128 e 256 px) e ícones PNG (16/24/32/48/64/128/256/512/1024); testar transparência, legibilidade em tamanhos pequenos e fundos claros/escuros.
- [ ] Adicionar ícone ao PyInstaller (`--icon`) em **todos os quatro EXEs** (Win7 Setup/Portable, Win11 Setup/Portable), e `SetupIconFile` no Inno Setup. Garantir consistência entre EXE do instalador, EXE instalado, atalho e Desinstalador.
- [ ] Aplicar tema e tokens de cores nas abas, menus, botões, mapas, tabelas, indicadores CAT/TLE/Doppler e mensagens, sem reduzir contraste de informações operacionais; não usar fundos espaciais complexos atrás de telemetria/frequências.
- [ ] Atualizar README do GitHub (marca acima dos downloads), banner da release, screenshots, manual, changelog, página Sobre e artefatos de build com a mesma identidade.
- [ ] Criar variantes para fundo claro, fundo escuro e versão monocromática; prever alto contraste, escalonamento DPI 100–250%, Windows 7/11 e leitura por tecnologias assistivas.
- [ ] Preservar os nomes **PT2VHF Sat Tool** (aplicativo) e `PT2VHF-Sat-Tool` (repositório); não alterar o identificador de instalação ou diretórios de dados somente por identidade visual.
- [ ] CI: validar que os quatro EXEs, instaladores e recursos visuais contêm o ícone correto e não recorrem ao ícone padrão do Python/Qt/PyInstaller.
- [ ] Validação visual real em Windows 7 SP1 e Windows 11, incluindo taskbar, atalhos, instalador, diálogos, ícones pequenos e transparência.
- [ ] Arte conceitual aprovada pelo operador antes de considerar a identidade final/homologada.

## Erro observado no mapa — tiles HTTP 418 / Access blocked
- [ ] Tratar o erro exibido na v0.2.0: OpenStreetMap responde **HTTP 418: Access blocked** ao carregamento de tiles no QtWebEngine.
- [ ] Auditar política de uso do servidor de tiles, identificação da aplicação/headers, comportamento de WebEngine, cache, frequência de solicitações e condição de bloqueio; não implementar bypass ou disfarçar cliente.
- [ ] Configurar serviço cartográfico permitido, com atribuição e limites observados, ou mapa geográfico local/offline de fallback; diferenciar camada de mapa-base da renderização da órbita.
- [ ] Deixar órbita, posição do satélite, footprint, estação, previsões e telemetria funcionarem mesmo quando os tiles remotos falharem.
- [ ] Detectar HTTP 403/418/429/5xx e apresentar estado amigável, logs e opção de troca de mapa, nunca tiles repetindo avisos de erro por toda a tela.
- [ ] Testar Win7/Win11, rede restrita, bloqueio do provedor, ausência de internet, troca de base cartográfica e atribuição.

## v0.2.0 — entregas integradas (homologação de campo pendente)
- [x] Quatro downloads EXE diretos: Win7 x86 Setup e Portable onefile; Win11 x64 Setup e Portable onefile. **Nenhum portátil em ZIP**.
- [x] Atualizador seleciona `Portable.exe` por variante, verifica SHA-256 e substitui o EXE somente depois do encerramento; os dados locais ficam em `data/`.
- [x] Perfil da estação com seleção de modos **FM/SSB/CW** e bandas, persistente; fabricante Kenwood, modelo TS-2000 e porta serial configuráveis.
- [x] Sugestão inicial de satélites por modos/bandas baseada em canais SatNOGS em cache e candidatos históricos rotulados como **não confirmados**; seleção manual por NORAD prevalece.
- [x] Filtro de satélites da página principal pelos habilitados, agenda de próximas passagens AOS/TCA/LOS/elevação/mode e seleção no mapa.
- [x] Foto de satélite pesquisada no Wikimedia Commons com metadados de licença e crédito, sem usar imagem quando a identificação for incerta.
- [x] Configuração de intervalo TLE/OMM (4 h por padrão, mínimo 2 h), aba Sobre e painel CAT acima do mapa com frequências reais FA/FB e modo, polling não bloqueante.
- [x] Autoteste nos executáveis Setup/Portable congelados no Windows CI (NumPy/Skyfield/Qt); falha impede publicação.
- [ ] Validar instalação e primeiro início em Windows 7 SP1 e Windows 11 físicos, com porta COM real, QtWebEngine e provedores orbitais.
- [ ] Homologar comandos CAT, sequenciamento SAT/TRACE e Doppler no TS-2000 real sem transmissão involuntária.
- [ ] Obter índice operacional completo e atualizado de todos os transponders ativos (hoje a descoberta é progressiva e usa cache/candidatos marcados como não confirmados).
- [ ] Automatizar controle SUB/TX mode conforme CAT TS-2000 validado e ampliar metadados fotográficos oficiais do operador.
- [ ] Migração de Portable ZIP da v0.1.x para Portable EXE da v0.2.x deve ser **manual**: a edição antiga procura ZIP e não entende o novo formato. Manter a pasta `data/` ao lado do novo EXE.

## MVP 0.1.1 (código e pipelines preparados — validar em Windows/TS-2000)
- [x] Windows desktop PySide6 (Win11) e PySide2 (Win7) com mapa central, satélite e órbita desenhados sobre OpenStreetMap.
- [x] Estação cadastrável: indicativo, latitude, longitude, altitude, elevação mínima.
- [x] Botão de localização via serviço de localização do sistema, dependente das permissões.
- [x] OMM + TLE CelesTrak grupo amateur; cache, atualização e fallback TLE em caso de falha OMM.
- [x] Transponders SatNOGS, modos e faixas, seleção de transponder manual ou publicada.
- [x] Previsão de passagens AOS/MAX/LOS de 36 horas e ordenação.
- [x] Doppler uplink/downlink por velocidade radial e derivada numérica da distância.
- [x] Kenwood TS-2000 conexão CAT, leitura de FA/FB/SA/MD; ativar SAT/TRACE OFF.
- [x] Ajuste manual CAT com confirmação; Doppler automático somente ativação explícita.
- [x] Workflow Windows em matriz (Win7 SP1 x86 e Win11 x64): dois ZIP portáteis e dois instaladores Inno Setup, com checksums e release automática em tag.
- [x] Log CAT RX/TX, eventos e falhas; dados do usuário persistentes.

## Configurações — conexão CAT e rádio
- [ ] Criar grupo dedicado **Conexão / Rádio** na aba Configurações, separado da configuração da estação.
- [ ] **Fabricante** selecionável; valor padrão **Kenwood**. Não apresentar fabricantes ainda não suportados como operacionais.
- [ ] **Modelo** dependente do fabricante; padrão **TS-2000**. Preparar drivers CAT por fabricante/modelo, com identificação, capacidades e comandos específicos.
- [ ] **Porta serial COM** selecionável com nome e descrição do adaptador; botão **Atualizar portas**; permitir entrada manual e informar porta ausente/ocupada.
- [ ] Configurar e persistir **baud rate**, bits de dados, paridade, stop bits e timeout conforme capacidades do equipamento; padrões TS-2000: 9600, 8N1. Validar parâmetros antes de conectar.
- [ ] Botões **Conectar / Desconectar** com indicador de conexão e mensagem de erro detalhada; testar comando de identificação CAT (`ID;`) e confrontar resposta com modelo selecionado.
- [ ] Salvar fabricante, modelo, porta e parâmetros; nunca habilitar escrita CAT/Doppler sem conexão válida e autorização explícita do operador.

## Mapa — painel CAT em tempo real (rádio conectado)
- [ ] Exibir **sobre ou junto do mapa**, sempre visível durante o rastreio, painel de telemetria do rádio com **Fabricante / Modelo**, **porta COM**, **estado CAT (conectado/desconectado)** e **modo SAT (ON/OFF)**.
- [ ] Mostrar **frequência RX/downlink real lida do TS-2000** (`FA`), **frequência TX/uplink real lida** (`FB`) em MHz com resolução adequada, e **modos de modulação** reportados por CAT (pelo menos MAIN/`MD`; SUB somente após implementar leitura confiável, sem inferir).
- [ ] Apresentar **VFO / MAIN / SUB** conforme leitura CAT do TS-2000 em SAT, distinguindo explicitamente canais controlados e os dados que o protocolo efetivamente consegue confirmar.
- [ ] Mostrar separadamente **frequências CAT confirmadas**, **frequências-alvo calculadas pelo Doppler** e o **offset Doppler** (Hz, com sinal) para RX e TX. Não tratar cálculo como leitura real do rádio.
- [ ] Fazer atualização periódica enquanto conectado (alvo 1 segundo, configurável) e atualização imediata depois de comandos CAT confirmados; refletir alterações manuais feitas diretamente no transceptor.
- [ ] Executar polling em worker não bloqueante com serialização dos acessos CAT, tratamento de timeout/reconexão, evitando congelar a interface, colisões com escrita Doppler e cargas excessivas na porta COM.
- [ ] Mostrar **hora da última leitura bem-sucedida**, estado **atualizando / desatualizado / erro / desconectado**, e limpar ou marcar valores antigos; jamais exibir telemetria vencida como estado atual.
- [ ] Estado real **RX/TX/PTT** somente se houver comando CAT comprovadamente suportado e validado; caso contrário apresentar **indisponível** e não inferir transmissão a partir da frequência ou operação Doppler.
- [ ] Painel compacto, legível em Win7/Win11, permitindo expandir detalhes técnicos e mantendo mapa/órbita visíveis. CAT deve continuar exclusivamente sem acionamento PTT pelo aplicativo.

## Tela inicial — seleção inteligente pelo perfil operacional da estação
- [ ] **Ao abrir o aplicativo**, carregar indicativo, latitude/longitude/altitude e perfil da estação e exibir, automaticamente, os **satélites amadores compatíveis com as capacidades reais** do equipamento, organizados em painel lateral de próximas passagens. O mapa-múndi central mostra posição, órbita e cobertura do satélite selecionado.
- [ ] Em **Configurações → Estação / Rádio**, criar perfil editável de **modos disponíveis: FM, SSB (USB/LSB) e CW**, além de bandas, faixas RX/TX por VFO (MAIN/SUB), antenas e restrições operacionais. Para o Kenwood TS-2000, propor os modos suportados como configuração inicial, mas conferir limites reais por banda e hardware; não deduzir que todo satélite FM/SSB/CW é utilizável.
- [ ] **Primeira execução:** pré-selecionar somente candidatos que tenham ao menos um transponder/serviço publicado, compatível com modo e bandas da estação, com trajetória válida e sem indicação confiável de inatividade. Diferenciar *operável em TX/RX*, *somente recepção*, *compatibilidade parcial* e *desconhecido/sem dados*. Beacon CW não equivale a transponder CW bidirecional; transponders lineares podem exigir USB/LSB diferentes no uplink/downlink.
- [ ] Persistir três camadas distintas: **candidatos sugeridos automaticamente**, **seleção confirmada pelo operador (favoritos/exclusões)** e **satélite atualmente acompanhado**. **Nunca sobrescrever os ajustes manuais** quando TLE/modos mudarem ou o aplicativo reiniciar. Oferecer botão **Recalcular sugestões** e **Restaurar seleção automática**; deixar novos candidatos como sugestões, sem ativação silenciosa após primeira configuração.
- [ ] Painel lateral **Próximas passagens** exibindo apenas habilitados por padrão, ordenados por **AOS crescente** e com agrupamentos **Passando agora**, **Próximas horas**, **Hoje**, **Amanhã** e **Posteriores**; calendário/lista navegável por período configurável (24h, 48h, 7 dias).
- [ ] Cada linha/card mostra **nome/foto (com licença), NORAD, modos utilizáveis FM/SSB/CW, frequências uplink e downlink, tipo de transponder, status operacional, AOS (início), TCA (máximo), LOS (fim), elevação máxima, azimutes AOS/LOS, duração, tempo restante e status TLE**. Hora local pela estação (timezone/IANA) com opção de UTC e **data explícita** para cruzamento de dia/fuso.
- [ ] Clique em satélite/passagem seleciona-o no **mapa central**, atualiza sua órbita, ground track, horizonte/footprint, AOS/LOS e ficha técnica/operacional, sem conectar nem alterar o rádio por conta própria. **Controle CAT e Doppler continuam desabilitados até ação explícita** do operador e validação de segurança.
- [ ] Atualizar indicadores visuais/contagem regressiva a cada segundo com efemérides já carregadas; **não baixar TLE a cada atualização da interface**. Recalcular a agenda apenas em mudança de estação/perfil/filtros/TLE, mudança relevante de tempo ou por solicitação. Utilizar workers para não bloquear o mapa.
- [ ] Quando a estação ainda não tiver localização ou perfil válidos, orientar configurar esses dados; não inventar horários de passagens. Quando não houver satélites compatíveis, mostrar causa e permitir ampliar filtros sem confundir ausência de dados com inexistência de passagens.
- [ ] Separar **compatibilidade técnica** de **autorização regulamentar para TX** e da confirmação de funcionamento do satélite; indicar fontes e atualização das informações.
- [ ] Testes: FM apenas, SSB apenas, CW apenas, múltiplos modos, beacon RX-only, inversão de transponder, VFO/banda incompatível, satélite inativo, seleção manual persistente, offline/TLE antigo, passagem cruzando meia-noite, timezone e mudança de coordenadas.

## Configurações — Satélites amadores e favoritos da página principal
- [ ] Criar a seção **Configurações → Satélites**, com catálogo pesquisável (nome, apelido, NORAD, COSPAR, faixa, modo, tipo e status), seleção individual por checkbox, **Marcar todos / Desmarcar todos** e ação **Mostrar apenas selecionados**.
- [ ] Persistir em configuração local, pela chave **NORAD_CAT_ID**, a seleção de satélites a acompanhar; não usar o nome como identificador único e tratar renomeações/aliases.
- [ ] Exibir **somente os satélites selecionados** na página **Operação**: seletor, mapa, trajetórias, previsão/próximas passagens, notificações e demais listagens operacionais. Manter o catálogo completo na aba **Satélites** para descobrir e ativar outros; oferecer a opção separada **Mostrar todos no catálogo**.
- [ ] Disponibilizar preferências **Favoritos**, **Mostrar apenas operacionais (segundo fontes)** e filtros por VHF/UHF, FM, SSB, CW, digital, telemetria, repetidor FM, linear, APRS e recepção apenas. O status ativo depende de evidência datada; classificação orbital não é prova de operação.
- [ ] **Ficha de satélite**: foto real (quando licenciada) ou ilustração **identificada como ilustração**, nome, outros nomes, NORAD, COSPAR, missão/operador, tipo de satélite, lançamento, situação conhecida, massa/dimensões quando disponíveis, órbita, inclinação, altitude aproximada, período, excentricidade, epoch dos elementos, visibilidade desde a estação, AOS/TCA/LOS, elevação máxima e azimute.
- [ ] **Ficha de rádio/transponder**: frequências e intervalos exatos **uplink/downlink**, beacon, modos RX/TX, conversão de banda, sentido de transponder linear (normal/invertido), tom CTCSS quando publicado, largura de banda, polarização (se verificada), disponibilidade de TX e notas operacionais, com fonte, timestamp e sinalização de valores desconhecidos.
- [ ] Cada frequência deve ser rotulada por tipo: **publicada** (SatNOGS/AMSAT), **confirmada no rádio via CAT** ou **alvo calculado com Doppler**; não misturar bases. Não marcar automaticamente TX como permitido ou transponder como operante porque possui elementos orbitais.
- [ ] **Fotos**: pesquisar primeiro páginas oficiais dos operadores/AMSAT e acervos Wikimedia Commons; obter foto da espaçonave ou foto de integração real, não imagens de satélites homônimos; registrar URL original, autor, crédito, licença e data. Usar cache e placeholder quando não houver imagem comprovada/licenciada; permitir abrir fonte e substituir manualmente a foto.
- [ ] **Consolidação de fontes**: SatNOGS DB (satélites/transmissores e modos; CC BY-SA 4.0), AMSAT (guia de frequências e relatos de operação), CelesTrak (OMM/TLE orbital), operadores e documentação de missão, Wikimedia Commons (imagens com metadados/licença). Priorizar NORAD/COSPAR; guardar proveniência e detectar divergências entre frequências e status.
- [ ] Ordenar os satélites habilitados por **próxima passagem** sobre a estação cadastrada; diferenciar: *operacional confirmado*, *relato recente*, *catálogo sem confirmação*, *inativo/decadente*, *somente beacon* e *dados indisponíveis*. Destacar aqueles com transponder utilizável pelo equipamento/filtros; avisar quando frequência estiver fora da cobertura do TS-2000.
- [ ] Incluir testes para persistência dos favoritos, filtros, status, cache/offline, troca de satélite, consistência de NORAD, ausência de foto e divergência de dados de frequência.

## Configurações — TLE e efemérides orbitais (OMM principal)
- [ ] Criar seção **Configurações → TLE / Efemérides** com fontes configuráveis, ordem de prioridade e diagnóstico: **CelesTrak OMM JSON como padrão**, TLE clássico como alternativa apenas para NORAD compatíveis, e possibilidade futura de importar elementos orbitais locais.
- [ ] Selecionar grupos de dados relevantes (amateur e outros explicitamente habilitados), mostrar URL **HTTPS da consulta**, tamanho, quantidade de objetos, última consulta, última atualização efetiva, **época orbital por satélite**, fonte e saúde do cache; validar integridade/schema/NORAD e evitar resultados vazios ou regressão de idade.
- [ ] **Atualização automática configurável:** opções 2, 4, 8, 12 e 24 horas, padrão **4 horas**, mínimo técnico obrigatório de **2 horas por conjunto** para respeitar o CelesTrak. O botão manual **Atualizar agora** consulta cache sem repetir download antes do prazo mínimo. Retentativas com backoff, proteção contra 403/429/5xx e falha de rede; nunca disparar loop de requisições.
- [ ] Diferenciar **intervalo de atualização TLE/OMM** (horas), **frequência de atualização da posição no mapa** (segundos), **polling CAT** (segundos) e **checagem de versão do programa** (minutos). São tarefas independentes; não vincular a atualização da órbita ao refresh visual.
- [ ] Preservar último conjunto válido offline, com cópias de segurança e escrita atômica; indicar **válido, antigo, indisponível** e **idade da época por satélite**. Nunca descartar cache íntegro porque o download falhou.
- [ ] **Segurança Doppler:** quando os elementos orbitais ultrapassarem o limite configurado, padrão 7 dias, alertar e bloquear *correção automática*; não usar data do arquivo no lugar da época orbital. Não transmitir e não reconfigurar CAT enquanto fonte orbital estiver inválida.
- [ ] Permitir **importar TLE/OMM local**, inspecionar e validar conteúdo antes de usar, e exportar metadados da fonte para depuração. Documentar limitações do TLE clássico para catálogos NORAD de seis ou mais dígitos e compatibilidade com OMM JSON.
- [ ] Registrar logs das consultas (URL, HTTP, duração, tamanho, checksum/validação, contagem de satélites, timestamp e motivo da falha), respeitando privacidade e políticas do provedor; testes de cache/TTL, falha de rede, formato inválido, época vencida e dois conjuntos conflitantes.

## Informações → Sobre (interpretação provisória da solicitação)
- [ ] Disponibilizar **Sobre o PT2VHF Sat Tool** fora dos parâmetros operacionais: versão do aplicativo, edição Windows 7/11, instalável/portátil, canal de atualizações, licença MIT, repositório GitHub, créditos, bibliotecas de terceiros e links para fontes de dados, uso de imagens e respectivas licenças.
- [ ] Permitir copiar diagnóstico do ambiente (SO/arquitetura, Qt, Python empacotado, NumPy, banco TLE/OMM, versão do driver CAT), sem expor dados pessoais/portas sensíveis indevidamente; incluir atalhos **Verificar atualizações** e **Abrir changelog**.

### Referências verificadas
- AMSAT Satellite Database: https://satdb.amsat.org/
- AMSAT Status: https://amsat.org/status/
- AMSAT Live Linear Satellites: https://www.amsat.org/live-linear-satellites/
- SatNOGS DB API: https://librespacefoundation.gitlab.io/satnogs/satnogs-db/api.html
- SatNOGS DB licença: https://db.satnogs.org/about/
- CelesTrak OMM/GP: https://celestrak.org/NORAD/documentation/gp-data-formats.php
- CelesTrak Usage Policy: https://celestrak.org/usage-policy.php
- Wikimedia Commons metadata: https://www.mediawiki.org/wiki/Extension:CommonsMetadata

## Regra de distribuição — QUATRO EXEs DIRETOS (a partir de v0.2.0)
- [x] Os instaladores Windows 7 x86 e Windows 11 x64 devem ser gerados e publicados como arquivos **`*-Setup.exe`**, disponíveis para download direto nos assets da Release e no README.
- [x] **Nunca compactar o instalador em ZIP** nem exigir que o usuário extraia arquivos para executá-lo.
- [x] **O portátil deve ser um único `*-Portable.exe`** via PyInstaller onefile, nunca ZIP a partir da v0.2.0.
- [ ] Nas próximas versões, validar no pipeline a existência dos dois assets `*-Setup.exe` independentes e rejeitar `*-Setup.zip`, `*-Installer.zip` ou equivalentes.

## Validação obrigatória antes de chamar versão estável
- [x] Criar repositório remoto GitHub `alexpmr/PT2VHF-Sat-Tool`.
- [x] Acesso ao GitHub App autorizado e código v0.1.2 publicado.
- [x] CI v0.1.2 compilou os quatro binários, porém sem teste real de inicialização; erro NumPy reportado pelo operador.
- [ ] Homologar Win7 SP1 x86/x64: dependências legadas, Visual C++/Universal CRT e carregamento do QtWebEngine; instalador e portátil.
- [ ] Homologar instalador e portátil no Windows 11 x64.
- [ ] Validar CAT TS-2000 físico, inclusive SA, FA, FB e MD nos VFOs apropriados.
- [ ] Validar desligamento de TRACE por CAT e interferência com configuração prévia do rádio.
- [ ] Verificar se o runtime QtWebEngine carrega Leaflet + tiles OSM no Windows 10/11.
- [ ] Confirmar dados de cada modo/transponder no SatNOGS e autorizações de TX antes de operar.
- [ ] Validar geolocalização conforme permissões do Windows.

## Evolução v0.1.3 — Download, versão e catálogo de satélites
- [x] README GitHub: downloads Win7/Win11, Setup/Portable, **antes da descrição**; links de publicação condicionados à release real.
- [x] Botão de versão na barra superior; comparação semântica com GitHub Releases, changelog e indicação de atualização disponível.
- [x] Verificação automática (padrão 15 minutos), configurável; notificação única por versão; suporte explícito a pré-lançamentos.
- [x] Seleção de asset exata pela distribuição instalada (Win7-x86/Win11-x64; Setup/Portable).
- [x] Download HTTPS com hash SHA-256 obrigatório da release; atualização bloqueada se o hash divergir.
- [x] Encerramento do Doppler e conexão CAT antes de disparar atualizador externo; versão portátil preserva `data/`; Setup usa instalador Inno.
- [x] Aba Satélites: lista dinâmica CelesTrak com nome, NORAD, inclinação, período, modos e frequências de transponders disponíveis no cache SatNOGS.
- [x] Visão detalhada da seleção com excentricidade, época e informações operacionais, sem confundir órbita catalogada com transmissor ativo.
- [ ] Publicar código e release v0.1.3 no repositório remoto, executar o CI e verificar quatro entregáveis Windows.
- [ ] Testar atualização de Setup e Portable em Win7 e Win11 reais, inclusive falha de checksum e conexão de rede.
- [ ] Homologar hardware TS-2000 real, segurança CAT, crash recovery e integridade dos dados portáteis.

## Evolução
- [ ] Controlar o modo TX SUB por CAT após confirmação do sequenciamento CAT específico TS-2000.
- [ ] Transponders com CTCSS por canal e alternância de tom TX.
- [ ] CAT simulador/replay com testes de integração para falha de COM, buffer incompleto, modo RX/TX.
- [ ] Ajuste de offset RX/TX por satélite e telemetria de AFC.
- [ ] Suporte a rotores Az/El (Hamlib/G-5500), com travas.
- [ ] Notificações de AOS/TCA/LOS e favoritos.
- [ ] Histórico, observações e integração com APRS Client (separada).
- [ ] Mapa offline com cartografia incluída para não depender de CDN.
- [x] Relação dos downloads no início do README (links condicionados à release).

## Correção v0.1.3 — NumPy
- [x] Importação testada dentro do EXE empacotado, com relatório JSON mesmo em versão windowed.
- [x] Versão do NumPy fixada por alvo (Win7 x86 / Win11 x64).
- [x] Release bloqueada em caso de falha no smoke test do EXE.
- [ ] Validar software em Windows 7 SP1 e Windows 11 reais e TS-2000.
