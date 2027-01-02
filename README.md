<p align="center"><img src="assets/branding/logo-horizontal.svg" alt="PT2VHF Sat Tool" width="560"></p>

# PT2VHF Sat Tool

## Downloads — Windows, Linux e macOS

**PT2VHF Sat Tool v1.11.3 — Windows 10/11 x64, Linux x64 e macOS Apple Silicon**.

**Novo site oficial: [www.PT2VHF.com](https://www.pt2vhf.com/sat)** — downloads (Setup e Portátil), novas versões e somas SHA-256 ficam no site. A partir da v1.3.14 o atualizador consulta exclusivamente `https://www.pt2vhf.com/update.php?product=sat`.

| Edição | Download direto |
| --- | --- |
| **Instalável x64** | [Setup (.exe)](https://www.pt2vhf.com/downloads/sat-tool/PT2VHF-Sat-Tool-v1.11.3-Win11-x64-Setup.exe) |
| **Portátil x64** | [Portable (.exe)](https://www.pt2vhf.com/downloads/sat-tool/PT2VHF-Sat-Tool-v1.11.3-Win11-x64-Portable.exe) |
| **Linux x64** | [Pacote (.tar.gz)](https://www.pt2vhf.com/downloads/sat-tool/PT2VHF-Sat-Tool-v1.11.3-Linux-x64.tar.gz) |
| **Ubuntu/Mint x64** | [Pacote (.deb)](https://www.pt2vhf.com/downloads/sat-tool/PT2VHF-Sat-Tool-v1.11.3-Linux-x64.deb) |
| **macOS ARM64** | [Imagem (.dmg)](https://www.pt2vhf.com/downloads/sat-tool/PT2VHF-Sat-Tool-v1.11.3-macOS-arm64.dmg) |

O sufixo `Win11-x64` é mantido para compatibilidade com o atualizador e também atende ao Windows 10 1809+.

**Homologação física:** testes automatizados emulam CAT/TS-2000; a validação com rádio real, COM física e Windows de destino continua necessária.

---

## Code signing policy (política de assinatura de código)

Free code signing provided by [SignPath.io](https://about.signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).
Os executáveis Windows (Setup e Portátil) passam a ser assinados assim que o projeto for aprovado pela SignPath Foundation.

- Autor (committer), revisor e aprovador das assinaturas: [Alex Rodrigues, PT2VHF](https://github.com/alexpmr).
- Cada versão é compilada a partir deste repositório no GitHub Actions (`.github/workflows/windows.yml`) e só é assinada depois de aprovação manual.
- Condições: [SignPath Foundation — conditions for OSS projects](https://signpath.org/terms).

**Privacidade:** o programa só usa a rede para as funções que você usa: `www.pt2vhf.com` (consulta de versão nova e,
se a opção estiver ligada, o indicativo da estação para a lista de usuários; as duas podem ser desligadas em
Configurações → Atualização), fontes de elementos orbitais e frequências (CelesTrak, SatNOGS, AMSAT) e, só quando
você pede, `ipwho.is` (localização aproximada pelo IP). Nenhum outro dado é enviado.

---

## Abrir no navegador (local ou rede LAN)

1. Abra o Sat Tool no computador onde os elementos orbitais e o CAT estão configurados.
2. Em **Configurações → Interface Web**, habilite o painel Web, escolha a porta TCP (padrão **8094**) e clique em **Abrir interface Web**.
3. O acesso local usa `http://127.0.0.1:8094/`. Para outros dispositivos da mesma LAN, marque **Permitir outros dispositivos da rede local (LAN)** e use **Copiar endereço**; a URL inclui uma chave temporária e a primeira visita cria um cookie de sessão.
4. Se outro computador/celular não alcançar a página, use **Liberar no firewall do Windows** (regra só para a porta, perfil Privado, só a rede local; o Windows pede confirmação) e confira na lista **Endereços desta máquina** o IPv4 da mesma rede do outro aparelho. Não configure redirecionamento de porta no roteador.
5. Opcional: **Permitir controle pela rede (sem PTT)** com **PIN da estação** (4 a 12 dígitos). O navegador passa a poder escolher satélite, ligar/desligar Auto CAT, A/B, RX ONLY e rastrear/estacionar/PARAR o rotor. Cada ação pede o PIN e vai para o log com o IP; PTT/TX nunca é acionado pela rede.

**Escopo do painel Web v1.11.0:** satélite, frequências, display do rádio (mesmo modelo da janela), rotor, CAT, telemetria orbital e APRS decodificado, mapa vetorial offline e passagens, atualizados a cada 1,5 s. Só aparelhos da rede privada (IP público é recusado); **Renovar chave** derruba links e sessões antigos; diagnóstico mostra último acesso remoto e navegador remoto ativo. No modo só deste computador, o painel recusa pedidos que cheguem com outro endereço (proteção contra DNS rebinding). O desktop deve permanecer aberto. O HTTP na LAN não é criptografado; não divulgue a URL fora da rede.

## Novidades v1.11.3 — correções do IC-9700 (testes do PY2LGR)

- Ao mudar de satélite, o programa troca MAIN e SUB sozinho quando o novo usa as faixas ao contrário (por exemplo,
  JO-97 ou AO-7 depois do AO-27). Antes o rádio recusava a frequência e o Doppler parava.
- Frequência com 1 Hz, como no display do IC-9700 (muda uma vez ao conectar; pode voltar a 10 Hz em Aparência).
- Frequência fora das faixas do rádio (por exemplo 149 MHz): aviso uma vez, sem mandar ao rádio.
- Se a porta USB cair, os equipamentos são desconectados com aviso, em vez de repetir o erro sem parar.

## Novidades v1.11.2 — tudo do rádio em Configurações → Rádio

- **Um lugar só para o rádio**: em **Configurações → Rádio** ficam o fabricante e o modelo (Kenwood TS-2000,
  ICOM IC-9700 e Yaesu FTX-1, com a velocidade padrão de cada um: 115200 e 38400), a porta, o teste de conexão e,
  logo abaixo, os outros rádios, RX e TX separados, o DDE e o receptor **RTL-SDR (só RX)**. O painel de baixo fica
  só com o waterfall/recepção do SDR e a telemetria.
- As configurações já salvas continuam valendo; quem usa o TS-2000 não precisa mexer em nada.

## Novidades v1.11.1 — CAT do ICOM IC-9700 e do Yaesu FTX-1, aviso da versão Android

- **ICOM IC-9700** com entrada própria em RX/TX (CI-V A2h). Mesmo rádio no RX e no TX: downlink na SUB e uplink na
  MAIN, com o modo satélite ligado pelo programa só se estiver desligado. O modo do rádio só é enviado quando muda
  (antes ia a cada passo do Doppler e podia reiniciar o filtro); vale para todos os ICOM.
- **Yaesu FTX-1 Field/Optima**: porta CAT-1 (Enhanced COM), 38400 bps e 2 stop bits de fábrica, firmware MAIN 1.08
  ou mais novo. RX na MAIN e TX na SUB (FT1), sem ligar o SPLIT do rádio (no FTX-1 ele trava a SUB em TX). Sem full
  duplex: nada muda durante o câmbio. O programa nunca aciona o PTT.
- Colaboração do PY2LGR. Os dois rádios ainda não foram testados em hardware real: mande o log da aba LOGs / CAT.
- **Aviso da versão Android** ao entrar, logo depois da abertura, com o link www.pt2vhf.com/sat e a opção
  **Não mostrar de novo**.

## Novidades v1.11.0 — gravador do SDR (áudio e vídeo), elevação e tempo restante em destaque, recursos do Android

- **Gravador do SDR**: botão **● Gravar / ■ Parar** no Receptor SDR grava a qualquer momento (WAV 48 kHz), com tempo
  e tamanho no botão; a gravação automática AOS→LOS continua. **Vídeo (MP4)** grava junto um vídeo 960×540 com o
  waterfall, os dados da passagem (satélite, modo, frequência com Doppler, elevação, azimute, tempo para o LOS,
  indicativo, locator e hora UTC) e o áudio do SDR, gerado pelo próprio programa (não grava a tela).
- **Gravações…**: lista com tocar, renomear, apagar, salvar como (WAV, M4A ou MP4) e abrir a pasta.
  **Compartilhar áudio (M4A)** converte o WAV em M4A (AAC 64 kbit/s, toca direto no WhatsApp e fica ~10× menor);
  **Compartilhar vídeo (MP4)** usa o MP4 (H.264 + AAC no Windows). Os dois põem o arquivo na área de transferência
  (Ctrl+V na conversa do WhatsApp Desktop/Web, no e-mail ou no Discord) e abrem a pasta com ele selecionado.
  Vídeo acima de 64 MB: enviar como Documento (até 2 GB).
- **Elevação atual e tempo restante**: na TELEMETRIA ORBITAL, durante a passagem, "▲ 34° subindo" / "Faltam 05:12
  para o LOS" em destaque, com cor pelo tempo que resta (verde, âmbar nos 3 últimos minutos, vermelho no último);
  fora da passagem, "AOS em …" e a elevação máxima. O mesmo destaque aparece no topo do painel Web.
- Do SAT Tool Android: **Log de QSOs** (registro rápido, ADIF 3 com PROP_MODE=SAT/SAT_NAME para o LoTW e envio ao
  logbook do QRZ.com com a sua chave de API); **status AMSAT de 24 h** do satélite (Ouvido, Só telemetria, Não
  ouvido, Tripulação ativa) na barra das passagens e na previsão; **Relatar à AMSAT** (só envia com o seu clique);
  opção **Esconder satélites não ouvidos (AMSAT)** nos alarmes; passagem **visível a olho nu** (👁) e passagem que sai
  da lista no instante do LOS.

## Novidades v1.10.4 — escolher satélites pelo tipo de operação

- Novo botão **Modos** ao lado da busca de satélites (Operação) e das categorias (aba Satélites), com múltipla seleção:
  **FM** (repetidor de voz), **SSB** (transponder linear), **CW**, **Dados** (AFSK/BPSK/FSK/GMSK), **SSTV** e **APRS**.
  Nenhum modo marcado mostra todos; a escolha fica salva.
- O modo vem dos canais ativos publicados no SatNOGS e das frequências do satélite manual. Um beacon AFSK conta como
  dados, não como repetidor FM. Satélite sem frequências baixadas não aparece com o filtro ligado (use
  "Baixar/atualizar frequências · todos"); o satélite em operação nunca some da lista da Operação.
- Na aba Satélites, **Modos → Marcar os satélites destes modos** marca de uma vez, para rastreio, todos os satélites
  que o filtro mostra (combina com a busca, as categorias e o filtro Em uso (30 d)).

## Novidades v1.10.3 — satélites em uso nos últimos 30 dias e data da versão

- Novo filtro **Em uso (30 d)** ao lado da busca de satélites (Operação) e das categorias (aba Satélites): mostra só os
  satélites com relato **Heard** ou **Crew Active** à AMSAT nos últimos 30 dias, em qualquer modo. Só telemetria não conta.
- Marca verde **● em uso há 3 d** na lista da Operação, **●** no menu de satélites e **em uso há N d** na coluna
  Situação da aba Satélites; o tooltip mostra o último relato (UTC).
- Os dados vêm do status da AMSAT (https://status.amsat.org, CC BY 4.0), lidos pela cópia do site
  (`https://www.pt2vhf.com/amsat-status.php`, renovada a cada hora), como a AMSAT pede a apps com muitos usuários.
  Satélite fora do catálogo da AMSAT (ex.: AO-27, IO-117) fica sem marca e fora do filtro: falta de dado não quer dizer
  inativo. Sem a primeira leitura o filtro não esconde nada; o satélite em operação nunca some da lista.
- A versão no topo, na barra de título e na aba Sobre mostra a data em que foi gerada, entre parênteses e menor:
  **v1.10.3 (25/12/2026)**.

## Novidades v1.10.2 — atualização automática com várias cópias abertas e nova tela Apoie o projeto

- Corrigida a atualização automática que terminava com **"Instalador terminou com código 1 (o instalador não iniciou;
  o programa pode ainda estar aberto)"**. Nas versões até a 1.9.8 dava para abrir várias cópias do programa; cada
  uma baixava a versão nova e abria o seu atualizador, e a cópia que sobrava aberta fazia o instalador desistir.
- Agora, na atualização automática, o instalador fecha as cópias do Sat Tool que ainda estiverem abertas. Isso vale
  também para quem atualiza a partir das versões antigas, porque a correção está no instalador novo.
- Se dois atualizadores começarem juntos, só um instala; o outro sai sem mexer em nada.
- A tela **♥ Apoie o projeto** ficou igual à do PT2VHF APRS Client: o QR Code do Pix (com a chave) aparece em cima,
  com o beneficiário esperado e o aviso para conferir os dados no banco; embaixo, **Buy Me a Coffee** e GitHub Sponsors,
  que abrem no navegador padrão. O programa não gera mais valores nem código Pix.

## Novidades v1.10.1 — satélite manual

- Novo botão **Satélite manual…** na aba **Satélites**: cadastre à mão um satélite recém-lançado que ainda não está na
  CelesTrak nem no SatNOGS. Cole o TLE (2 ou 3 linhas), dê um nome e, se souber, informe descida, subida, modo e CTCSS.
- O programa confere o TLE (formato, soma de verificação, número de catálogo) e mostra NORAD, época, idade, inclinação
  e período. TLE com mais de 14 dias recebe aviso.
- O satélite entra marcado na lista, nas passagens, no mapa e no Doppler pelo CAT, com as frequências informadas.
  Dá para editar e apagar. Quando a CelesTrak publicar um TLE mais novo do mesmo NORAD, o programa passa a usar o oficial.

## Novidades v1.10.0 — privacidade no instalador e assinatura de código

- O instalador do Windows mostra a **política de privacidade** antes de instalar: o que o programa envia (consulta de
  versão a www.pt2vhf.com e, se você quiser, o indicativo para a lista de usuários), o que só baixa (órbitas e
  frequências) e o que só funciona quando você liga. Política completa em
  [www.pt2vhf.com/privacidade-sat](https://www.pt2vhf.com/privacidade-sat).
- Nova opção no instalador: **"Informar meu indicativo à lista de usuários"**. Desmarcada, o indicativo não é enviado
  (a escolha vale para essa instalação; depois vale o que estiver em Configurações → Geral). Atualizações automáticas não
  mexem nessa escolha.
- A tarefa opcional **"Preparar RTL-SDR"** agora diz claramente que, além do driver WinUSB na interface 0 do dongle,
  instala um certificado autoassinado (criado só para esse driver) nos certificados confiáveis do Windows.
- Os executáveis levam nome do produto e versão nos metadados, e o CI está pronto para a assinatura de código gratuita
  da SignPath Foundation (fica inativo até a aprovação do projeto).

## Novidades v1.9.9 — SO-131 por padrão, uma cópia só e Apoie o projeto

- **SO-131 (UNNE-1B / HADES-E2, NORAD 101101)**, da AMSAT-EA, vem marcado por padrão, também nas instalações existentes
  (uma única vez; se você desmarcar depois, fica desmarcado). Repetidor FM sem CTCSS: subida 145,925 MHz e descida
  436,888 MHz, com Doppler pelo CAT. A busca acha por SO-131, UNNE-1B, HADES-E2 ou 101101. (A marcação do HADES-E2 pelo
  nome, da v1.9.7, não funcionava porque a CelesTrak o chama de "UNNE-1B (HADES-E2)".)
- **Uma cópia só:** abrir o programa de novo traz para a frente a janela que já está aberta, em vez de abrir outra cópia
  disputando a porta do CAT, do rotor, o RTL-SDR e a porta do painel web.
- Botão **♥ Apoie o projeto** no topo da janela e na aba **Sobre**: contribuição **voluntária** por Pix, Buy Me a Coffee
  e GitHub Sponsors. O programa continua **100% gratuito**, sem publicidade, sem assinatura e com **as mesmas funções
  para todos**, contribuindo ou não. Nenhuma outra parte do programa consulta essa tela.
- Os meios de contribuição vêm de uma configuração **assinada (Ed25519)** em www.pt2vhf.com, conferida pelo programa
  com a chave pública embutida antes de qualquer uso; nada é consultado até a tela ser aberta. Se algo falhar, a tela
  mostra "Contribuições temporariamente indisponíveis" e o resto do programa segue normal.
- Pix Copia e Cola e QR Code **gerados no próprio computador** (sem serviço externo), com valores sugeridos, outro valor
  (R$ 1,00 a R$ 10.000,00) ou valor livre. O programa nunca pede senha, token ou cartão, não acompanha nem confirma
  pagamentos: confira o nome do beneficiário no aplicativo do seu banco.
- Só no programa: o painel web da rede não tem tela de apoio. Textos nos 10 idiomas. Detalhes em
  [docs/support/README.md](docs/support/README.md).
- **Faixa de 70 cm a partir de 400 MHz** (antes 420/430 MHz) na escolha de transponders e no perfil da estação.
- **Windows 7 aposentado:** só Windows 10/11 x64, Linux x64 e macOS Apple Silicon.

## Novidades v1.9.8 — estabilidade (análise completa do código)

- **Configurações corrompidas** (arquivo `settings.json` danificado) não impedem mais o programa de abrir: ele abre com os
  padrões, guarda uma cópia do arquivo ruim (`settings.corrompido-<data>.json`) e avisa no log.
- **RTL-SDR:** parar a gravação de uma passagem não derruba mais a recepção; um erro de disco encerra só a gravação.
- **FT-817/818 e Hamlib rigctld:** quando a conexão falha, a porta/conexão é liberada (antes a nova tentativa acusava
  "porta em uso"); o rigctld não troca mais as respostas depois de uma demora, e a conexão é reaberta sozinha.
- **Painel web** só neste computador recusa endereços de outros sites (DNS rebinding).
- **Telemetria sem internet** não consulta mais o SatNOGS a cada quadro; tenta de novo depois de 10 minutos.
- Especificações do programa geradas pelo Reversa em `_reversa_sdd/` (12 funcionalidades, decisões e rastreabilidade).

## Novidades v1.9.7 — frequências do SatNOGS em segundos

- **Atualizar frequências** agora baixa a lista inteira de transmissores do SatNOGS numa única consulta e separa por
  satélite no próprio computador. Antes eram ~12.500 consultas, uma por satélite (horas, e o SatNOGS recusava parte delas).
- **IO-86 e os demais satélites padrão** sempre aparecem na lista da aba Satélites, com qualquer filtro de categoria (os
  satélites marcados também). Quando a CelesTrak não tem a órbita de um satélite padrão, o programa usa o TLE do SatNOGS.
- **HADES-E2** passa a vir marcado por padrão (achado pelo nome no catálogo baixado), junto de ISS, SO-50, IO-86, AO-7,
  FO-29, RS-44, SONATE-2 e LUČA-1; instalações existentes recebem a marcação uma única vez.

## Novidades v1.9.6 — LUČA-1 marcado por padrão

- O satélite de SSTV **LUČA-1 (RS90S, NORAD 67287)** vem marcado por padrão, também nas instalações existentes
  (uma única vez; se você desmarcar depois, fica desmarcado). As órbitas vêm da fonte R4UAB.

## Novidades v1.9.5 — rotor pelo Hamlib rotctld e quatro novos displays

- **Rotor pelo Hamlib rotctld:** Configurações → Rotores → Protocolo → "Hamlib rotctld (TCP)", com o endereço do
  rotctld (padrão 127.0.0.1:4533). Funciona com qualquer rotor suportado pelo Hamlib (ex.: `rotctld -m 603 -r COM5`).
  "Testar rotctld" só lê a posição, sem mover. PARAR, limites, flip e os modos AUTOMÁTICO/MANUAL/DESLIGADO valem igual.
- **Novos estilos de display**, feitos a partir das fotos do operador: FT-847 (LCD azul, MAIN e SUB lado a lado com a
  faixa SATELLITE), FT-817/818 (LCD pequeno âmbar), TS-790 (VFD com a janela SUB RX) e IC-705 (tela colorida com espectro
  e waterfall do RTL-SDR). Escolha com a tecla TIPO ou em Configurações → Aparência.

## Novidades v1.9.4 — CAT ICOM e Yaesu para satélite

- **ICOM IC-9700, IC-910, IC-9100, IC-820, IC-821 e IC-970** com RX e TX no mesmo rádio: downlink na SUB, uplink na
  MAIN e modo satélite ligado pelo programa (IC-9700/910/9100). O Doppler do RX continua durante o TX.
- **Yaesu FT-847** no modo SAT (SAT RX e SAT TX, full duplex) e **Yaesu CAT texto** (FT-991/991A, FTDX10, FTDX101,
  FT-710, FT-891): RX no VFO-A e TX no VFO-B, com o SPLIT ligado no rádio. Nenhum driver aciona PTT.
- **Ícone ROTOR** abre e esconde o bloco do rotor; dentro dele, **ATIVAR/DESATIVAR CONTROLE**. Conectar não liga
  mais o AUTOMÁTICO sozinho.
- **LUČA-1 (RS90S)** e os satélites russos da R4UAB voltam a aparecer: a lista passou a ter números de catálogo
  acima de 99999 (formato Alpha-5) e o programa perdia a fonte inteira.
- **Atualização automática:** se o programa antigo travar ao fechar, o atualizador o encerra e instala; se a
  atualização não terminar, a abertura seguinte avisa com as últimas linhas do registro do atualizador.

## Novidades v1.9.3 — tela sem rolagem em monitores menores

- **Ajuste proporcional da interface:** em telas baixas (ex.: notebook 1366×768 com a barra de tarefas) o programa
  inteiro é reduzido na mesma proporção (até 80 %) para que mapa, passagens, telemetria e display do rádio caibam sem
  rolar. Configurações → Tema → **Escala da interface** permite fixar 100 %/95 %/90 %/85 %/80 % (vale ao reabrir).
- Em telas menores que o tamanho padrão a janela já abre maximizada.
- **Abertura dentro da janela:** o aviso "Powered by www.PT2VHF.com" agora aparece sobre o próprio programa, não como
  uma segunda janela; fecha sozinho, com Esc, no botão ou com um clique fora.
- Debug do áudio RX: o registro de travamento da interface não se perde mais em macOS/Python 3.11.

## Novidades v1.9.2 — modos do rotor e moldura de rádio

- **Rotor AUTOMÁTICO / MANUAL / DESLIGADO** na faixa do rotor. Em MANUAL, setas ◀ ▶ ▲ ▼ ao lado dos gauges com passo
  1°/5°/10° (segurar repete). DESLIGADO não envia nenhum movimento. O programa sempre abre em DESLIGADO; PARAR (Esc/F12)
  funciona em qualquer modo e, em AUTOMÁTICO, passa a MANUAL.
- **Moldura de rádio realista** em volta do display (Configurações → Aparência), com etiqueta e subtítulo escritos
  pelo operador e teclas A/B, RX ONLY, TIPO e LUZ clicáveis.
- **Correção:** configurações do rotor, do tema, do display destacado e do painel SDR agora ficam salvas ao reabrir.

## Novidades v1.9.1 — correções

- **Atualização automática:** o atualizador se encerrava antes de rodar o instalador ("baixa, fecha e nada acontece"). Quem está na 1.9.0 ou anterior instala a 1.9.1 uma vez pelo site; daí em diante o OTA funciona.
- **Áudio de RX contínuo:** os cortes de ~200 ms a cada ~2,4 s vinham da leitura síncrona do RTL-SDR; agora a leitura é contínua.
- **Debug do áudio RX:** opção no painel SDR que grava `rx-audio-debug.log` (também no ZIP de logs).
- Decodificador AFSK não é mais reiniciado a cada 250 ms.

## Novidades v1.9.0 — SSTV, PREVER, rádios ICOM/Kenwood, WiSpDDE e novas fontes de TLE

- **SSTV:** aba SSTV no painel SDR. Recebe pelo RTL-SDR do programa ou pela placa de som ligada ao rádio,
  reconhece o modo pelo VIS (Robot 36/72, Martin M1/M2, Scottie S1/S2/DX, PD 50/90/120/160/180/240/290),
  corrige a inclinação da imagem e o desvio de tom, salva cada imagem em PNG e transmite imagens (com texto,
  ex.: indicativo) pela saída de áudio. Doppler pelo RTL-SDR ou Auto CAT; PTT pelo VOX do rádio/interface.
- **PREVER:** lista única com as passagens das próximas 24 h (1 a 72 h) de todos os satélites selecionados,
  com elevação mínima configurável, exportação CSV e duplo clique para selecionar o satélite.
- **Rádios ICOM (CI-V)** — IC-746, IC-746PRO, IC-706MKIIG, IC-7000, IC-7100, IC-7300, IC-705, IC-9100, IC-9700,
  IC-910, IC-821 e outros — e **Kenwood CAT texto** (TS-480, TS-590, TS-890, TS-990, TS-2000 sem SAT) em
  Equipamentos RX/TX, com Doppler automático e split no mesmo rádio, sem PTT.
- **WiSpDDE:** servidor DDE no formato do Orbitron (Orbitron · Tracking · TrackingData) para o WiSpDDE e
  outros drivers DDE controlarem rádios e rotores que eles suportam (Windows).
- **Novas fontes de TLE:** AMSAT (nasabare.txt) e R4UAB (satonline.txt), como categorias que podem ser
  ligadas ou desligadas; satélites que ainda não estão na CelesTrak aparecem por elas.
- **Traduções revisadas:** mensagens, dicas, tabelas, mapa e rosa dos ventos do rotor no idioma escolhido.
- **Atualização automática:** o atualizador registra cada etapa e reabre o programa se o instalador não o fizer.

## Novidades v1.8.0 — pacote .deb, TLE em segundo plano e medidor de CPU/RAM

- **Pacote .deb** para Ubuntu 22.04+ / Linux Mint 21+: instala em `/opt/pt2vhf-sat-tool`, cria o comando
  `pt2vhf-sat-tool`, o atalho no menu e a regra udev do RTL-SDR (`sudo apt install ./PT2VHF-Sat-Tool-v1.8.0-Linux-x64.deb`).
- **TLE em segundo plano:** ao abrir, os elementos orbitais são atualizados sem janela, enquanto o app é usado.
- **Medidor de CPU e RAM** do próprio programa no topo, ao lado de CAT, SDR e ROTOR (agora do mesmo tamanho).
- **Menus e campos** do tamanho do conteúdo (Satélite, Serviço/modo, busca do catálogo).
- **Display:** contagem AOS/LOS com segundos; acima de 1 h mostra horas, minutos e segundos com as letras H, M e S menores.
- **Lista de usuários no site:** a consulta de versão informa só o indicativo da estação (dá para desligar em Configurações → Atualizações).

## Novidades v1.7.2 — rotor automático, contagens no display e nova abertura

- **Rotor em tempo real:** dois gauges, direção (0–360°) e elevação (0–90°), com a posição real (verde) e o alvo (amarelo).
- **Botão ROTOR no topo** liga e desliga o controlador, como CAT e SDR (o botão "Painel SDR" agora se chama **SDR**).
- **Rastreamento automático:** com o rotor conectado, a antena segue o satélite selecionado assim que ele sobe no horizonte;
  o botão de estado mostra **RASTREANDO** (verde) ou **PARADO** (vermelho). Esc/F12 continuam parando na hora.
- **Display:** contagem regressiva de LOS/AOS em segmentos, ícone **<>** no topo para trocar MAIN e SUB e tecla RX ONLY
  que mostra o estado (preenchida só com o modo ligado).
- **AOS:** a janela de aviso mostra só a contagem regressiva e fecha sozinha.
- **Abertura:** banner "Powered by www.PT2VHF.com" por 10 s, com contagem e link para o site.
- **Binários com a versão no nome** (ex.: `PT2VHF-Sat-Tool-v1.7.2.exe`); o instalador remove os executáveis antigos.
- **Correções:** rotor aparecia DESCONECTADO mesmo conectado; tecla RX ONLY parecia sempre ligada.

## Novidades v1.7.1 — estilos de rádio, rotores, aparência, idiomas e acesso pela rede

- **Displays no estilo de rádios reais** (sem logotipos): IC-706MKIIG (LCD verde/âmbar), IC-7100 (matriz branca), FT-897/857 (backlight colorido), IC-910H (MAIN em cima, SUB embaixo), FT-991A e IC-9700 (tela colorida). Escopo e waterfall do display usam os dados reais do RTL-SDR; clique no escopo sintoniza.
- **Display:** teclas **TIPO** (F6) e **LUZ** (F7), 6 cores de backlight, menu do clique direito e **display destacável** (F8) para outro monitor, com tela cheia (F11), sempre visível e sem bordas.
- **Configurações → Rotores** completa (conexão, limites e calibração, ajustes de rastreamento, ajuste manual e teste, log) e **faixa ROTOR** na tela principal com **dois gauges em tempo real** (direção 0–360° e elevação 0–90°, posição real × alvo do satélite), PARAR (Esc/F12) e linha da antena no mapa.
- **Aparência:** temas escuro, claro, alto contraste e noturno (vermelho), cor de destaque, brilho, contraste, saturação e tamanho da fonte, com verificação de contraste.
- **Idioma no topo** com bandeiras: português, inglês, espanhol, francês, alemão, italiano, japonês, polonês, holandês e chinês simplificado; troca sem reiniciar.
- **Configurações** com campos e menus do tamanho do conteúdo; **porta COM** ocupada ou ausente com mensagem clara; **OTA** não trava mais na instalação do driver RTL-SDR; **painel SDR** fechado não reabre sozinho.

## Novidades v1.7.0 — modelos de display, rotor e atualização automática

- **Display no layout do TS-2000:** MAIN e SUB lado a lado, dígito de 1 Hz menor, S-meter sob o lado RX e PO/SWR sob o lado TX, indicadores e contagem **LOS m:ss / AOS** (pisca nos últimos 30 s). Pontos sempre em pixels inteiros (sem "pixels defeituosos").
- **5 modelos** em Configurações → Apresentação → Tipo de display, com prévia ao vivo: matriz de pontos âmbar (fonte Normal ou Negrito; cores âmbar/verde/azul), LED de 7 segmentos âmbar, LCD de 7 segmentos âmbar, Digital (tela colorida) e Clássico v1.6.0.
- **Tecla A/B corrigida:** aguarda o TS-2000 confirmar a troca MAIN↔SUB, mostra o motivo quando não aplicada e acompanha a orientação lida do rádio (inclusive troca feita no painel).
- **Rotor (GS-232):** Yaesu G-5400B via ERC-M pela USB (porta COM). Autodetecção só por leitura, limites 450°/180°, correção do norte, rastreamento só quando o operador pede (pré-posiciona no AOS, acompanha, modo flip, estaciona no LOS), botão PARAR sempre visível e parada automática em perda de comunicação ou ao fechar.
- **Atualização automática** sem perguntar (opção em Configurações, ligada por padrão): baixa, confere SHA-256 e instala, adiando durante passagem com CAT/SDR/rotor ativos ou transmissão.
- **Configurações em abas:** Apresentação, Estação, Rádio, Rotor e Geral. Detalhes de CAT recolhidos por padrão ("Detalhes CAT ▸"); velocidade radial em km/h; tabela de passagens sempre inteira, sem rolagem lateral (o mapa cede largura).

## Novidades v1.6.0 — display de rádio, OTA corrigido, passagens e SDR

- **Atualização automática (P0) corrigida:** o programa encerra também os processos do mapa (QtWebEngine), o instalador detecta o app aberto e fecha o que for preciso, o resultado aparece na próxima abertura; uma única contagem de download por atualização.
- **Display LCD âmbar** de matriz de pontos (estilo FT-891) no lugar dos cartões: RX grande, TX menor, barra S-meter (CAT/SDR) ou elevação, Doppler, SAT, AUTO e parâmetros lidos do TS-2000 (potência, SWR, PRE/ATT, NB/NR, TX). Tecla **A/B** inverte MAIN↔SUB (SA P3, só com SAT ON e sem PTT) e tecla **RX ONLY** opera só em recepção, por CAT (inclusive com SAT OFF) ou SDR.
- **Passagens:** AOS como "Hoje/Amanhã/DD/MM/AA HH:MM", TCA/LOS só com horário, larguras distribuídas, estrelas só cheias e **avisos 30 min/30 s** pelo clique direito (qualquer satélite, salvos entre sessões); divisor arrastável entre Passagens e Telemetria; aba rola em telas baixas.
- **Mapa:** trajetória passada volta a aparecer (padrão "Ambos"), linhas mais suaves (30 s) e sem falhas na linha de data.
- **SDR:** não religa depois de desligado; botões "Painel SDR" e "Receptor: LIGADO/DESLIGADO"; squelch por ruído (FM) e SNR (SSB/CW) em %; áudio contínuo (jitter buffer com compensação de deriva, decodificação em thread própria); filtro, velocidade, média e altura do waterfall; waterfall e telemetria em **janelas destacáveis**; pacotes **APRS decodificados** (posição, distância/azimute, Maidenhead, mensagens, telemetria, Mic-E) com detalhe, filtros, exportação JSON e estações no mapa.

## Novidades v1.5.0 — RTL-SDR plug and play, CAT automático e passagens com qualidade

- **RTL-SDR reconhecido:** corrigida a listagem do dongle (erro "expected LP_c_ubyte… c_char_Array_256" que fazia o programa pedir o Zadig mesmo com driver instalado).
- **Plug and play:** no Windows o próprio programa instala o driver WinUSB **somente na interface 0** do RTL-SDR (libwdi, a base do Zadig, embarcada; um único pedido de administrador; opção também no instalador). No Linux, aplica a regra udev e desativa o driver de TV com `pkexec`. Botões **Diagnosticar RTL-SDR** e **Preparar RTL-SDR**.
- **CAT autodetectado:** clicar em **CAT** sem porta configurada (ou se a porta salva falhar) varre portas e velocidades e conecta ao TS-2000; um FT-817/818 encontrado é configurado no painel de equipamentos. Só comandos de leitura, nunca PTT.
- **Qualidade da passagem (★ a ★★★★★):** nota composta — elevação, tempo útil, distância, taxa de Doppler (SSB/CW), estado do satélite, iluminação (AO-7 só opera ao sol) e movimento provável em FM; tooltip explica os motivos; opção de ordenar por qualidade.
- **Janela de passagens configurável:** 6, 12, 24, 36, 48, 72 h ou 7 dias.
- **Popup do satélite:** ao passar o mouse no mapa, no seletor ou no catálogo — imagem, nomes, status, lançamento, situação agora, próxima passagem com estrelas, canais, decodificador e resumo da Wikipedia (cache para uso offline; clique fixa o popup no mapa).
- **Boas-vindas:** convite para conhecer as demais aplicações PT2VHF em www.PT2VHF.com.

## Novidades v1.4.0 — SDR, waterfall, FT-817 e telemetria

- **RTL-SDR embutido para RX:** detectado automaticamente na USB (pergunta se deve usar para RX); Doppler em tempo real por deslocamento digital do canal (sem ressintonizar o dongle a cada passo); FM, USB, LSB e CW conforme o transponder; áudio com volume/squelch e saída selecionável (ex.: cabo virtual para o SoundModem); ganho, correção PPM, bias-tee e `rtl_tcp`.
- **Waterfall** no painel acoplável "SDR" (botão no topo): sinais parados com o Doppler corrigido, zoom ±12–480 kHz, marcação do canal/filtro e do transponder, clique para sintonizar (o uplink acompanha em lineares).
- **Equipamentos RX/TX separados:** Yaesu FT-817/818/857/897 (CAT 5 bytes; split VFO A/B quando RX e TX no mesmo rádio) e Hamlib `rigctld` (IC-9700, IC-910, SDR++, gqrx…). Doppler só com autorização; **nunca aciona PTT** e não muda o TX durante a transmissão. O TS-2000 continua com o Auto CAT.
- **Telemetria por pipeline (ideia do SatDump):** voz, AFSK 1200 interno (APRS/ISS) ou dados via **SoundModem UZ7HO por KISS TCP** (convive com o GetKISS+ do DK3WN); decodificação com `satnogs-decoders`, log CSV diário e envio opcional ao SatNOGS DB.
- **Gravação automática das passagens** (AOS→LOS) em WAV, com IQ do canal opcional.
- **Linux:** pacote inclui `rtl-sdr.rules` e `LEIA-ME-RTL-SDR.txt`. **Windows:** o RTL-SDR precisa do driver WinUSB instalado uma vez com o Zadig (o programa orienta).
- Validado com sinais e equipamentos simulados; **homologação com RTL-SDR, FT-817 e SoundModem reais pendente.**

## Novidades v1.3.18 — interface compacta, AOS 10 s e Web local/LAN

- **Operação otimizada:** topo com CAT compacto, relógio UTC menor, RX/TX reunidos em painel de menor altura e telemetria orbital com linhas legíveis.
- **Passagens 36 h:** coluna redundante Satélite removida, coluna Duração (LOS − AOS) adicionada, cabeçalhos dinâmicos e células adaptadas à resolução.
- **Alerta AOS:** antecedência configurável (padrão 10 segundos), popup não modal com contagem regressiva, sinais sonoros por segundo e sinal distinto no início da passagem.
- **Painel Web:** Configurações → Interface Web; acesso localhost ou LAN opcional e protegido por chave temporária, mostrando mapa orbital, previsões, CAT e telemetria. O painel Web é deliberadamente somente leitura, não aciona CAT nem PTT.
- **CAT:** erros de COM com instruções mais claras e status em botão compacto. **Controle Doppler CAT contínuo depende de homologação com TS-2000 físico**; testes simulados não bastam.
## Novidades v1.3.17 — atualização completa e distribuição multi-plataforma

- Compilação e teste nativo dos quatro pacotes: Windows Setup/Portable x64, Linux x64 e macOS Apple Silicon.
- Publicação via GitHub Releases, sem armazenamento temporário do GitHub Actions (cota de artefatos atingida), seguida de sincronização com o site oficial.
- Inclui o código acumulado no `main` desde a v1.3.16, incluindo melhorias do aviso de AOS. A validação CAT com TS-2000 físico continua necessária.

## Novidades v1.3.16 — Linux, macOS e satélites padrão

- **Linux x64 (.tar.gz) e macOS Apple Silicon (.dmg)**, além do Windows 10/11 x64. No Linux e no macOS a versão nova é avisada pelo site e o botão abre a página de download; a atualização automática continua no Windows.
- **Satélites habilitados por padrão:** ISS, SO-50, IO-86, AO-7, FO-29, RS-44 e SONATE-2 — também em instalações existentes (somados uma única vez, sem desmarcar nada). O que não estiver nos grupos do CelesTrak é buscado pelo NORAD. RS-44 corrigido para NORAD 44909.
- **Passagens 36 h:** a tabela ocupa a largura e a altura livres do painel, com datas em uma linha.
- **Aviso "Downloads no site oficial"** no mesmo padrão dos demais projetos PT2VHF.

## Novidades v1.3.15 — seleção padrão e tela mais limpa

- Instalações novas começam com **ISS (25544), IO-86 (40931) e SO-50 (27607)** habilitados. Seleções já salvas são preservadas.
- Removido o bloco **Próxima passagem do satélite selecionado** da tela de operação; a tabela de passagens de 36 h continua disponível.

## Novidades v1.3.14 — atualização pelo site PT2VHF.com

- **OTA pelo site:** novas versões são consultadas e baixadas apenas de `www.pt2vhf.com` (manifesto `update.php?product=sat`, pasta `/downloads/sat-tool/`). Redirecionamentos e URLs externas são recusados; tamanho e SHA-256 publicados são obrigatórios.
- **Aviso do novo site:** ao abrir o programa, uma mensagem curta divulga o novo site oficial www.PT2VHF.com, com botão para visitá-lo.
- **Publicação:** o GitHub Actions compila os EXEs e faz commit no repositório do site, implantado pela integração Git da Hostinger.

## Novidades v1.3.13 — aviso de nova versão

- Quando houver versão nova, além do botão no topo, abre um aviso perguntando **se deseja atualizar agora**. **Atualizar agora** segue o mesmo download com verificação SHA-256 do botão de versão; **Depois** adia a mesma versão por 24 horas. Nada é instalado sem confirmação.

## Novidades v1.3.12 — Auto CAT e espaço útil

- **Auto CAT contínuo:** corrige a prioridade de atualização, tentando aplicar novos destinos FA/FB antes da leitura periódica, com confirmação readback e sem transmitir/PTT. Continua ativo fora da visada quando habilitado.
- **Diagnóstico:** registra bloqueios de acompanhamento, motivo, setpoints enviados e confirmações, permitindo investigar situações em que o CAT sintoniza só após o clique no satélite.
- **Passagens compactas:** bloco lateral menos largo e menos alto, data/hora em duas linhas; nomes e modos com quebra de linha para evitar elipse e barras de rolagem quando necessário.
- **Plataformas:** builds novos somente para Windows 10/11 x64 (Setup/Portable); Windows 7 temporariamente descontinuado.

## Novidades v1.3.11 — comparação contínua entre previsão e rádio real

- O CAT não depende mais apenas da última frequência enviada: compara as frequências Doppler calculadas com as **FA e FB lidas do TS-2000**. Mudanças no dial ou feitas por outro programa serão percebidas em consulta read-only independente, aproximadamente a cada segundo, enquanto Auto CAT estiver habilitado.
- Se as frequências reais divergirem, o Auto CAT tentará reconciliar automaticamente o rádio para a previsão corrente, mesmo quando a variação Doppler desde o último comando estiver abaixo do limiar. É necessário rádio conectado, SAT ON e transponder crossband suportado.
- Cartões superiores continuam mostrando frequências previstas a partir da órbita, com a diferença em Hz em relação ao CAT efetivo logo abaixo. A interface não informa SINCRONIZADO com leitura desatualizada.
- A previsão é atualizada usando o mesmo instante orbital do ciclo rápido CAT.
- Não aciona PTT; mantém segurança SAT e confirmação por FA/FB. **Validação física obrigatória:** os testes automatizados emulam o rádio e não comprovam a taxa da COM real.

## Novidades v1.3.10 — Grid Locator, Auto CAT e favoritos
- **Localização:** coordenadas manuais, Grid Locator Maidenhead (centro da quadrícula com validação 2–10 caracteres) ou solicitação explícita de coordenadas ao navegador incorporado. GPS serial, consulta IP aproximada e botão Marcar estação no mapa não estão mais visíveis. A estação só muda após Salvar estação.
- **CAT contínuo:** quando Auto CAT está autorizado e SAT está ON, acompanha RX/FA e TX/FB automaticamente, mesmo após reconfiguração de satélite/modo e erros temporários; leituras divergentes são reprocessadas com backoff sem desligar Auto CAT silenciosamente. Se o rádio não responder, o painel mostra a falha — não informa sincronismo sem confirmação. Os botões manuais Aplicar RX/TX e Aplicar modo RX foram retirados.
- **Satélites:** clique simples e duplo clique marcam/desmarcam favoritos na própria tabela, sem abrir a página principal; nenhuma marcação dupla acidental.
- **Layout:** bloco Passagens aparece acima de Telemetria orbital; contagem regressiva de próxima passagem dentro de Telemetria orbital, sem banner superior adicional.
- **Atualizador:** apenas indicador no menu superior. Salvar opções de atualização não inicia download nem instalação; somente clicar na versão disponível aciona o fluxo.
- **Importante:** CI testa CAT simulado, não substitui a validação física do TS-2000.

## Novidades v1.3.9 — Satélites, Passagens e telemetria TS-2000

- **Passagens:** colunas AOS/TCA/LOS e Max ° dimensionadas pelo conteúdo; colunas Satélite e Modos distribuem todo o espaço livre do painel. Cabeçalhos/valores alinhados e conteúdo integral disponível por tooltip.
- **Satélites:** seleção do catálogo por clique na linha, sem coluna/checkbox “Selecionado”. Registros selecionados ficam com **fundo amarelo e letras pretas** (inclusive após nova pesquisa e reinício). Duplo clique mantém acesso à operação.
- **Baixar/atualizar frequências:** inclui **todos os NORAD IDs do catálogo orbital carregado**, independentemente de favoritos, seleção individual ou filtro de pesquisa. O processo em lote continua cancelável, com progresso, resumo de falhas e confirmação antes de consultas numerosas.
- **Cartões de frequência RX/TX:** exibir modo e frequência corrigida, removendo a linha de deslocamento Doppler desses cartões; a informação orbital/Doppler e o diagnóstico continuam disponíveis em outras seções.
- **Informações reais do TS-2000:** telemetria CAT somente leitura a cada cerca de 2 segundos (enquanto Auto CAT está ativo), incluindo controle MAIN/SUB, TRACE, VFO/MEM, modo MAIN, SUB RX/FC, S-meter MAIN/SUB e potência configurada/medidor quando a resposta for válida. Leitura da potência **não significa medição da saída RF**. As leituras não enviam PTT e não substituem o loop rápido FA/FB de Doppler.
- **Homologação pendente:** verificar a responsividade das leituras com TS-2000 físico e eventual limitação da porta COM; os testes CI usam emulação de protocolo.

## Novidades v1.3.8 — SO-50 FM V/U e diagnóstico do bloqueio CAT

## Ajustes adicionais v1.3.8 — CAT online e agenda automática

- **Doppler CAT em tempo real:** motor CAT com timer independente de 250 ms, sem depender da atualização do mapa. Intervalo de escrita configurável entre **0,25 e 15 segundos**, respeitando a variação mínima em Hz; não promete confirmação subsegundo se a porta serial ou rádio forem mais lentos.
- **Leitura real FA/FB:** cada ajuste usa readback rápido SA/FA/FB, evitando consultar FC/modo/medidores a cada escrita. Exibe diferença em Hz entre o destino CAT enviado e o confirmado, tempo de comando e status sincronizado/divergente; mantém consultas periódicas de telemetria separadas.
- **Seleção de satélite e transponder:** troca pela tabela ou pela lista de passagens aciona a sintonia automática, se Auto CAT estiver autorizado. Seleção manual do serviço é preservada quando o catálogo é atualizado.
- **Próxima passagem e lista:** ambas refletem o satélite selecionado, não o próximo satélite da lista global. O topo usa o canal/transponder atualmente escolhido; datas e contador atualizados automaticamente. A lista de 36 horas é recalculada ao trocar de satélite e de cinco em cinco minutos; **removido o botão Recalcular passagens**. Painel lateral ampliado e sem quebra de linha em horários.
- **Atualização de versões:** não há mais pop-up de aviso ou notas de novidades. A versão nova aparece apenas no botão da barra superior; clicar inicia download verificado por SHA256, com progresso, seguido de instalação. Sem versão disponível, o botão indica Última versão. Erros mantêm o aplicativo aberto.
- **Teste físico pendente:** confirmar CAT em TS-2000 real, latência serial, qualidade de sincronização e segurança durante eventual transmissão.



- Ao selecionar SO-50/NORAD 27607, o canal FM de referência AMSAT passa a ser o perfil padrão, com downlink RX **436,795 MHz** e uplink TX **145,850 MHz**. A ordenação de registros SatNOGS de telemetria ou com canais antigos não poderá substituir esse par na seleção inicial.
- Em outros satélites, transponders completos e crossband passam à frente de entradas RX-only ou da mesma banda. A seleção explícita do operador é preservada durante atualização do catálogo.
- O bloqueio CAT mostra exatamente as frequências **RX/TX**, o **NORAD**, o **nome do transponder** e o **motivo da recusa**; o LOG inclui a mesma evidência para diagnóstico. Não desliga a proteção para pares realmente incompatíveis nem envia PTT.
- O acompanhamento Doppler contínuo a cada segundo da v1.3.7 foi mantido. Ainda é necessário verificar no TS-2000 real.

## Novidades v1.3.7 — Auto CAT contínuo, sem botão de sintonia

- **Auto CAT online em 1 segundo:** com o TS-2000 conectado e SAT ON, o satélite e transponder selecionados são programados uma vez, e FA/downlink e FB/uplink seguem automaticamente as correções Doppler a cada ciclo de 1 segundo quando há variação mínima de 1 Hz. O botão redundante **Sintonizar agora** foi removido da operação principal.
- **Ativação:** a preferência persistente Auto CAT é a autorização do operador; funciona tanto ao conectar o rádio (inclusive conexão automática após reiniciar) quanto ao selecionar satélite/transponder ou ativar SAT. Auto CAT desativado mantém o rádio intocado. A seleção e o controle exigem configuração de localização e elementos orbitais válidos.
- **Migração:** configurações antigas nos valores padrão de 2 segundos/20 Hz passam automaticamente a 1 segundo/1 Hz, sem sobrescrever ajustes personalizados nem reativar Auto CAT desabilitado pelo operador.
- **Uma única rotina:** a caixa antiga de Doppler que podia competir com o acompanhamento contínuo saiu da interface; a barra informa Auto CAT ONLINE quando o primeiro readback é confirmado. Verificação de voo e confirmação dependem da latência do rádio e da porta serial, portanto 1 segundo é o alvo do agendamento e não uma garantia de uma escrita RF por segundo.
- **Segurança:** nunca envia PTT/TX. Não ativa SAT, MAIN/SUB ou TRACE sem a confirmação existente; não reescreve frequências quando a variação é menor que 1 Hz; pausa por mudança manual do operador, falha de leitura/escrita ou perfil mesma banda. Reativar a preferência ou escolher novamente o satélite reinicia o acompanhamento.
- **Edições:** instalador/portátil Windows 7 SP1 x86 e Windows 10 1809+/11 x64. A homologação de CAT contínuo com TS-2000 real permanece pendente.

## Novidades v1.3.6 — correção das respostas CAT fragmentadas (16/10/2026)

- **Evidência de rádio real:** exportação de logs da v1.3.4 mostrou respostas COM1 como `RX F` + `RX A00436799891;`, `RX M` + `RX D4;`, e respostas `SA` fragmentadas. Anteriormente, o driver descartava os fragmentos independentes e gerava falso `TimeoutError`.
- **Enquadramento serial:** o driver agora concatena os segmentos recebidos até o terminador `;`, com limite de tempo total de 4 segundos, máximo de 48 leituras e 256 caracteres. Quadros não correspondentes (`?;`) são ignorados sem invalidar respostas válidas posteriores; respostas sem quadro completo continuam falhando de forma explícita.
- **Segurança:** a correção não repete nem retransmite comandos CAT de escrita; não envia PTT/TX, não ativa SAT automaticamente e preserva `FA` downlink SAT, `FB` uplink SAT e `FC` como VFO independente do sub-receptor, corrigidos na v1.3.5.
- **Verificação:** testes simulados de frames `SA/FA/FB/FC/MD` fragmentados, confirmação pós-sintonia `FA/FB`, falha por resposta incompleta e ausência de repetição de comandos de escrita. Build para Win7 SP1 x86 e Windows 10 1809+/11 x64 (Setup e Portable).
- **Pendente:** validação física do novo parser com TS-2000 e interface USB/COM1 em condições de atraso ou ruído. Latência serial elevada também pode ter origem em driver, cabo, adaptador ou configuração baud/COM; não há prova de qual componente originou a fragmentação.

## Novidades v1.3.5 — correção do uplink SAT no Kenwood TS-2000

- **Correção do protocolo SAT:** conforme o manual oficial Kenwood TS-2000, apêndice p. 135, **FA = downlink SAT** e **FB = uplink SAT**. **FC = VFO independente do sub-receptor**, e não deve ser usado como comando de uplink SAT. O código v1.3.3/v1.3.4 interpretava FC incorretamente. A v1.3.5 usa `FA`/`FB` com readback obrigatório para sintonia SAT e acompanhamento Doppler; lê `FC` para diagnóstico separado. [Manual Kenwood (PDF)](https://www.kenwood.com/usa/Support/pdf/TS-2000-Owner-Manual.PDF).
- **Estado CAT mais transparente:** a interface distingue RX SAT (FA), uplink SAT (FB) e frequência VFO SUB (FC). O diagnóstico continua somente leitura (ID/SA/FA/FB/FC/MD) e não confunde SUB VFO com uplink.
- **Proteção da sintonia manual:** se o operador alterar FA/FB no painel além do limiar de segurança, o rastreio automático é pausado e exige seleção explícita para retomar, evitando disputa de frequências.
- **Segurança:** leitura no boot; nenhuma emissão PTT, TX, SAT, TRACE ou SPLIT automática; a orientação MAIN RX/SUB TX deve estar confirmada antes de gravar VFO. Perfis mesma banda continuam bloqueados para sintonia CAT SAT.
- **Compatibilidade:** Windows 7 SP1 x86 e Windows 10 1809+/11 x64 (Setup e Portable). **Pré-lançamento:** a sintonia SAT com FA/FB precisa de prova de campo no TS-2000 real; não se declara homologada pelos testes simulados do CI.

> **Nota sobre versões antigas:** as notas abaixo referentes ao uso de FC como uplink em v1.3.3 e v1.3.4 descrevem o comportamento histórico, posteriormente corrigido na v1.3.5. Não devem ser utilizadas como instrução CAT atual.

## Novidades v1.3.4 — Auto CAT, acompanhamento contínuo e exportação de logs

- **Conexão CAT automática na abertura** quando houver COM previamente salva e preferência ligada. A conexão inicial **somente lê o rádio** (ID/SA/FA/FC/MD), não sintoniza, não muda SAT e não ativa PTT.
- **Indicador superior conectado/desconectado clicável:** usa a mesma rotina de conexão do botão inferior. Conexão e reconexão feitas em worker Qt, com erro sem bloquear a aplicação. O indicador não mostra falha de conexão quando ocorre apenas erro de sintonia.
- **Auto CAT habilitado por padrão em perfis novos**, preservando preferências ON/OFF já salvas. Ao **selecionar explicitamente** satélite/transponder, arma rastreio de frequências calculadas: aplica MAIN/FA e SUB/FC com confirmação por leitura, usa a cadência configurável de Doppler, limiar Hz e política de visibilidade; o botão **Sintonizar agora** permanece para diagnóstico. O sistema evita comandos para perfil mesma-banda em modo SAT, registra bloqueios e pausa após falhas, sem PTT.
- **LOGs / CAT → Baixar log completo (ZIP):** grava RX/TX e eventos em jornal local rotativo (retém as três gerações mais recentes) e exporta arquivos de sessão, mensagens da tela e relatórios de falha para o local escolhido; o ZIP não é enviado para a Internet. Atenção: logs podem conter indicativo e coordenadas; revise antes de compartilhar. Dados de versões anteriores não persistidos não são recuperáveis.
- **Compatibilidade:** builds de Windows 7 SP1 x86 e Windows 10/11 x64, incluindo Setup e Portable. A validação em equipamento físico TS-2000 ainda é indispensável. A inversão **MAIN TX / SUB RX**, modos da SUB e rastreio em perfil SAT same-band/SPLIT permanecem em backlog; não houve implementação de comandos CAT de inversão sem homologação.

## Correção de controle CAT v1.3.3 — **sub-receptor FC em vez de VFO B FB**

- O protocolo CAT do TS-2000 distingue **FA** (VFO A/MAIN), **FB** (VFO B principal) e **FC** (VFO da sub-banda). Nas versões até v1.3.2, o Sat Tool programava o uplink SUB com `FB`, portanto podia alterar um VFO diferente do usado pelo satélite.
- O driver agora lê `FA` como RX MAIN e `FC` como TX SUB a cada polling; programa `FA` e `FC` com **confirmação obrigatória por leitura de retorno**. Para mudar modo MAIN, exige SAT P3=1 e CTRL MAIN (P4=0); recusa em silêncio apenas se faltarem requisitos, com mensagem no painel CAT. **Não envia PTT**.
- O diagnóstico somente leitura consulta **ID, SA, FA, FB, FC, MD**, exibindo `FB = VFO B` separado de `FC = sub-receptor / uplink`. O operador deve comparar `FC` com o display da sub-banda do TS-2000 antes de autorizar sintonia.
- Testes de simulação usam frequências propositalmente diferentes entre FB e FC para detectar qualquer regressão de VFO. O CI Windows 7 e Windows 10/11 valida o software, **não substitui homologação CAT em rádio físico**.
- Teste real sugerido: SAT ON, SO-50, **primeiro** diagnóstico somente leitura, gire manualmente SUB e observe `FC`; com autorização, clique **Sintonizar agora** e compare os retornos `FA` e `FC`.

## Diagnóstico CAT v1.3.2 — leitura TS-2000 e SAT/MAIN/SUB

- **RÁDIO REAL (CAT):** a tela Operação mostra agora RX (FA), TX (FB) e modo MAIN (MD) efetivamente lidos do TS-2000, separados das frequências orbitais calculadas.
- **SAT/MAIN/SUB:** status SA interpretado e alerta explícito quando o rádio está SAT ON, porém MAIN=UPLINK e SUB=DOWNLINK, orientação que o controlador automático anterior bloqueia.
- **Diagnosticar comunicação CAT · somente leitura:** botão na aba Operação para consultar `ID;`, `SA;`, `FA;`, `FB;`, `MD;`; mostra comandos, respostas e eventuais timeouts na aba LOGs / CAT e em popup. **Não escreve frequências, não altera modo SAT e não transmite.**
- A leitura CAT com falha deixa de parecer uma frequência orbital válida; status indica leitura vencida ou indisponível.
- **Importante:** esta edição serve para obter evidência do rádio real e diagnosticar a regressão reportada de sincronização bidirecional. Não afirmar correção definitiva da sintonia até validar respostas SA/FA/FB/MD físicas. O modo SUB TX ainda requer conferência manual.

## Correção v1.3.1 — sintonia automática CAT ao conectar (15/10/2026)

- Corrigido o caminho em que o TS-2000 **já estava conectado** ao habilitar Auto CAT, ou em que o usuário conectava o rádio **depois** de selecionar satélite/transponder: agora inicia sintonia automaticamente se a opção estiver autorizada, o rádio estiver em SAT e houver TLE recente/frequências válidas.
- Após ativar SAT em **Configurações → Conexão CAT**, a seleção corrente também é aplicada quando Auto CAT está habilitado.
- Botão **Sintonizar agora** junto ao botão de conexão: confirmação explícita mesmo quando Auto CAT está desabilitado; feedback persistente informa “SAT OFF”, “OMM antigo”, “sem transponder” ou erro CAT.
- Troca rápida de satélites: aguarda a transação anterior e aplica a seleção mais recente quando Auto CAT estiver habilitado. Sem PTT, sem habilitar SAT automaticamente.
- **Limite do driver:** controla FA/FB e modo **MAIN (RX)**. O modo SUB (TX) requer conferência manual até implementação e validação específica no TS-2000 real.
- Mantém instaladores Win7 x86 e Win10 1809+/Win11 x64; validação física com o rádio permanece pendente.

## Novidades v1.3.0 — catálogo ampliado, AOS e CAT inteligente (15/10/2026)

- **Catálogo orbital em lote:** CelesTrak grupos `amateur`, `stations`, `cubesat`, `starlink`, `oneweb`, `weather`, `science` e `visual`. Grupos configuráveis e cache de duas horas por fonte; dados unificados pelo NORAD. Starlink não aciona downloads automáticos de frequências SatNOGS para todos os satélites.
- **Pesquisa SO-50:** aliases de SO-50/SAUDISAT 1C (NORAD 27607), FO-29, RS-44 e ISS; filtro por categoria. A grade Satélites mostra **Selecionado** na primeira coluna e renderiza no máximo 350 itens, com busca no catálogo inteiro.
- **Página principal simplificada:** editor anterior de Satélite e Transponder transferido a Configurações; RX/TX compactos no mesmo grupo, sem mostrar os desvios Doppler, mas mantendo as frequências previstas em tempo real. Versão exibida no título, hora UTC em destaque e estado do rádio CAT visível no topo.
- **Auto CAT por seleção:** configurável, desligado por padrão, exige autorização e TS-2000 em SAT; ajusta RX/TX e modo MAIN por CAT, com verificação de leitura. **Modo SUB/TX depende de conferência no rádio; sem PTT.** Sinaliza falhas e serializa alterações.
- **Alarme AOS:** popup e beep 30 segundos antes da próxima entrada no horizonte do satélite **selecionado** (considera elevação mínima da estação); opção para desligar áudio/alarme, registro único por passagem.
- **Progresso/ETA:** atualização orbital por categorias e frequências SatNOGS mostram estimativa do tempo restante e decorrido, percentuais e quantidades.
- **Ainda pendente:** testes com TS-2000 físico e Windows 7 real, validação de modo SUB, outras fontes (AMSAT/SatNOGS orbitais/Space-Track), exportação KML, rotor e melhorias adicionais no backlog. O release permanece **pré-lançamento** até validação operacional.

## Novidades v1.2.0 — interface de operação de satélites (15/10/2026)

- **Operação em dois passos:** satélite e serviço/transponder selecionáveis na área superior da tela principal, com modos evidentes.
- **Frequências RX e TX corrigidas por Doppler em cartões permanentes:** atualização de 1 em 1 segundo mesmo sem CAT ou com satélite fora da visada. Exibe modo e desvio em Hz; canais somente RX não inventam uplink. Frequências nominais na linha de detalhes e no tooltip.
- **CAT sem poluição visual:** apenas botão Conectar/Desconectar e status compacto na página principal; porta COM, baud, stop bits, SAT/TRACE e leituras físicas do rádio em **Configurações → Conexão CAT**.
- **Mapa mais limpo:** duração/direção da trajetória em **Configurações → Mapa e Trajetória**. Marcação de posição permanece em Estação Terrena; a previsão futura e o mapa offline continuam operando.
- **Catálogo:** **Satélites → Baixar/atualizar frequências** mostra barra de progresso central, com NORAD em processamento, N/M, percentual, falhas, cancelamento cooperativo e resumo. **Configurações → Satélites visíveis** agora tem filtro por nome/NORAD sem alterar a seleção persistida.
- **Estabilidade:** correção de uma condição que impedia a troca real de satélite quando já havia uma seleção ativa. Controles de sintonia CAT continuam exigindo autorização; nenhum PTT é enviado.
- **Próximas etapas (backlog):** curva de elevação por passagem, controle opcional de rotor e integração opcional por KML/KMZ com Google Earth. **Esses recursos NÃO fazem parte da v1.2.0.**
- **Validação:** CI compilando Win7 SP1 x86 e Win10 1809+/Win11 x64; é preciso testar layout/DPI e CAT com equipamento físico.

## Novidades v1.1.3 — marcação de satélites e Doppler contínuo (14/10/2026)

- Na aba **Satélites**, a seleção agora tem coluna **Selecionado** com checkboxes. **Marcar todos** e **Desmarcar todos** salvam os NORAD IDs, inclusive antes de haver frequências em cache, e atualizam imediatamente as tabelas de rastreamento.
- **Baixar/atualizar frequências** utiliza, por padrão, o escopo **Habilitados** — assim, após **Marcar todos**, uma única ação dispara a atualização sequencial e cancelável via SatNOGS, com contadores e erros. Para um satélite apenas, altere o escopo para **Selecionado**; não é necessário dar duplo clique.
- O painel **PREVISÃO Doppler** mostra RX/downlink, TX/uplink e offsets em Hz a cada segundo, também para satélites **fora da visada**. Isso não comprova recepção RF.
- A sincronização **CAT do TS-2000** permanece restrita a passagens visíveis por padrão. Na seção **Doppler e Segurança**, o operador pode permitir explicitamente CAT fora da visada, mas ainda precisa ativar Doppler CAT e confirmar a autorização; nenhum PTT é enviado.
- **Segurança:** TLE/OMM vencido, SAT desligado ou CAT desconectado bloqueiam atualização automática do rádio. A prévia é independente de conexão CAT.
- **Validação:** testes de seleção, escopo, Doppler aproximando/afastando e autorização CAT adicionados ao CI. Compilação e autoteste em Windows não equivalem a validação de campo com Kenwood TS-2000.

## Correção de estabilidade v1.1.2 — fechamento inesperado / travamento

- **Thread-safety Qt:** mensagens do CAT produzidas em threads de segundo plano são entregues à interface via `Signal(str)` e `@Slot(str)`, em vez de chamar `QPlainTextEdit` diretamente fora da thread principal. Essa violação anterior era uma causa plausível de encerramentos imprevistos.
- O painel **LOGs/CAT** retém as últimas **4.000 linhas**, impedindo crescimento ilimitado da memória.
- Nova pasta de diagnóstico persistente: `%LOCALAPPDATA%\\PT2VHF\\SatTool\\diagnostics`. Contém `events.log` (últimos eventos e exceções, sem tráfego CAT bruto), `events.log.previous` quando houver rotação, `native-crash.log` (pilhas Python em falhas nativas detectáveis) e `session.json` (último batimento da sessão e indicação de fechamento normal).
- Exceções em workers, na inicialização e no evento principal passam a ser registradas em arquivo. Encerramento inesperado do renderizador QtWebEngine do mapa também é registrado; o aplicativo tenta recarregar a página.
- Permanecem as versões **Windows 7 SP1 x86 (Qt5)** e **Windows 10 1809+/Windows 11 x64 (Qt6)**, com instaladores e portáteis .exe diretos.
- **Pendente:** identificar por logs e teste físico se a falha foi resolvida integralmente. Um travamento pode ter causas adicionais, como processamento orbital, drivers de vídeo/QtWebEngine ou comandos CAT síncronos. O CI Windows Server não substitui ensaio prolongado no computador afetado.

**Se encerrar novamente:** abra a pasta de diagnóstico acima e guarde `events.log`, `native-crash.log`, `session.json`. Consulte também o **Visualizador de Eventos → Logs do Windows → Aplicativo** e anote evento 1000/1001, módulo com falha e código de exceção (quando existirem). Não é necessário enviar configurações da estação ou seus dados pessoais.

## Histórico v1.1.1 — Windows 10 (13/10/2026)

**Erro corrigido:** a edição x64 da v1.1.0 tinha uma restrição de instalação `MinVersion=10.0.22000` (Windows 11), fazendo a mensagem *“This program does not support the version of Windows your computer is running”* aparecer em Windows 10. O instalador x64 da v1.1.1 aceita agora **Windows 10 versão 1809/build 17763 ou mais recente, ou Windows 11, ambos x64**, de acordo com a plataforma suportada pelo Qt6.

**Atenção ao nome do arquivo:** para manter a atualização automática compatível com a v1.1.0, o nome da edição moderna continua `Win11-x64`, mas o Setup **v1.1.1 Win11-x64 também é para Windows 10 x64 1809+**. O painel do Windows mostra a edição como `Windows 10/11 x64`.

- **Windows 10 x64 versão 1809+**: use o Setup ou Portable **Win11-x64 v1.1.1**. Não instale a versão v1.1.0 x64, pois o instalador foi configurado com mínimo do Windows 11.
- **Windows 10 x86 (32 bits) ou mais antigo que versão 1809**: use a edição legada **Win7-x86 v1.1.1**, baseada em PySide2/Qt5. O teste real nessa edição permanece necessário.
- **Windows 11 x64**: continue usando Win11-x64 v1.1.1 normalmente.

Para conferir versão e arquitetura, execute `winver` e abra **Configurações → Sistema → Sobre → Tipo de sistema**. Erros de inicialização depois de instalar são diferentes do bloqueio de versão e devem ser relatados com a versão de Windows e a captura da mensagem.

A v1.1.1 mantém as funções da v1.1.0 sem mudar a interface principal. **Build no Windows Server 2022 não substitui teste de execução no Windows 10 real** nem teste físico CAT com TS-2000.

## Histórico v1.1.0 — frequências, Doppler, idiomas e TS-2000

- **Doppler ao selecionar satélite:** o painel de previsão RX/downlink e TX/uplink atualiza imediatamente ao trocar de satélite ou transponder, mesmo sem rádio conectado. Exibe offsets em Hz e cálculo baseado na estação **salva**; RX-only não recebe TX fictício. Trocar satélite ou canal **suspende ajuste automático CAT anterior** até reativação e consentimento explícitos, sem retunar o rádio inesperadamente.
- **Formato estilo rádio:** `426.252.12 MHz` (10 Hz), `426.252.120 MHz` (1 Hz) ou `426,252120 MHz`, selecionáveis em **Configurações → Idioma e formato de frequência**. Os valores CAT e de previsão são apenas apresentados no formato escolhido; a precisão interna permanece em Hz. Os campos de entrada aceitam tanto os valores convencionais quanto os segmentados, com validação estrita.
- **Satélites:** ações **Marcar todos / Desmarcar todos** na própria aba, opcionais para todos ou somente resultados filtrados. A seleção é salva uma única vez e a agenda é recalculada sem comandos CAT.
- **SatNOGS:** download e atualização das frequências para satélite selecionado, habilitados ou filtrados, com progresso e cancelamento. Tratamento de páginas múltiplas, deduplicação, HTTPS exclusivo e cache atômico para preservar os dados anteriores se uma solicitação falhar. Atualizações são sequenciais para respeitar a API.
- **Kenwood TS-2000:** telemetria de **S-meter MAIN/SUB** (`SM0/SM1`), **potência configurada** (`PC`) e medidor atualmente selecionado (`RM`: SWR/COMP/ALC). São somente consultas CAT, com amostragem opcional limitada a cada cinco segundos; a leitura de potência configurada não é medida RF. **O estado PTT/TX real não é inferido**: aparece como indisponível até existir leitura CAT validada do hardware.
- **Idiomas:** seletor com Português (Brasil), English, Español, Français, Deutsch e Italiano. Traduções iniciais dos comandos, abas, títulos e campos operacionais principais, selecionáveis durante a execução com preferência persistente. **A auditoria das mensagens dinâmicas e de todos os textos do mapa/atualizador ainda está pendente**, para não apresentar internacionalização parcial como completa.
- **Layout:** a organização principal da **v1.0.2 foi preservada**, conforme preferência do operador. A proposta de redesenho está apenas no backlog e não foi aplicada.
- **Verificação:** testes automatizados em Windows 7 x86 (Python 3.8/Qt5) e Windows 11 x64 (Python 3.11/Qt6), compilação de Setup/Portable em `.exe`, checksums. O hardware TS-2000 real e o mapa no Windows 7 físico ainda exigem homologação.

## Novo na versão 1.0.2 — marcar estação no mapa offline

- Em **Configurações → Estação terrena**, clique em **Marcar estação no mapa**. O mesmo botão aparece na barra do mapa na aba **Operação**.
- O aplicativo muda para o mapa vetorial offline e entra em modo de marcação. **Clique** no ponto da antena, **arraste o marcador** para ajustar, ou digite latitude e longitude (WGS-84) diretamente no painel de edição. Use zoom/pan normalmente.
- Botões **Copiar**, **Restaurar anterior**, **Confirmar posição** e **Cancelar**. Coordenadas do ponto são apresentadas com 7 casas decimais; isso é resolução numérica, não promessa de precisão cartográfica do mapa 1:110m.
- **Confirmar posição** mostra posição anterior e proposta, mantém a altitude existente e preenche os campos da aba Configurações. A estação somente muda quando você clicar separadamente em **Salvar estação**.
- Enquanto a posição está sendo editada, os cálculos de órbitas, próximas passagens, AOS/TCA/LOS e Doppler **permanecem ligados às coordenadas salvas**, mesmo que os campos estejam temporariamente diferentes. Nenhum comando é enviado ao rádio.
- Após salvar, o aplicativo atualiza o marcador e recalcula a agenda, a geometria de recepção e o Doppler.
- Não requer acesso à Internet, ao serviço de localização do Windows ou ao provedor de tiles OSM. A precisão depende de identificar visualmente o local na base geográfica; para localização fina use coordenadas obtidas por GPS/referência cartográfica.

**Atenção:** o mapa offline Natural Earth é de escala mundial e não contém ruas. A marcação é conveniente para estimativa/seleção geográfica; para posicionar a antena com precisão, digite suas coordenadas GPS conhecidas.

## Novo na versão 1.0.1 — localização corrigida (Windows 7/11)

Na aba **Configurações → Estação terrena**, a origem de coordenadas pode ser escolhida explicitamente:

1. **Localização do Windows** (QtPositioning), apenas se o sistema disponibilizar um provedor. Se não houver, a aplicação explica como continuar; não depende desse serviço para funcionar.
2. **Localização aproximada por IP**, solicitada somente depois de **consentimento explícito**. Serviço externo [ipwho.is](https://ipwho.is/) via HTTPS; recebe IP público e metadados normais da requisição. O resultado pode representar somente cidade/região, nunca a posição real da antena. A consulta não roda no início do aplicativo.
3. **Receptor GPS por porta COM dedicada**, NMEA RMC/GGA com checksum e indicação de fix válido; escolha porta e baud independentes do CAT. O programa **somente lê** a porta GPS, não transmite nem modifica rádio.
4. **Entrada manual**, sempre disponível e sem rede; indicada para coordenadas conhecidas da estação.

O resultado da localização é mostrado para conferência, incluindo origem, altitude quando fornecida e indicação de precisão não informada. **Somente após confirmar** os campos são preenchidos; **a estação não muda** até clicar separadamente em **Salvar estação**. Cancelamentos, timeout, ausência de provedor e erros de Internet deixam intactas as coordenadas existentes.

**Recomendação:** para Doppler e previsão precisa de passagens, utilize as coordenadas reais da antena, não uma estimativa pelo IP.

A release também preserva a agenda FM/SSB/CW, as frequências previstas de Doppler por TLE/OMM, o mapa vetorial offline e o CAT do Kenwood TS-2000 com autorização explícita.

## Histórico: v1.0.0 — planejamento por passagem e Doppler

- **Próxima passagem automaticamente selecionada:** somente satélites habilitados e canais SatNOGS compatíveis com o perfil da estação FM/SSB/CW e bandas RX/TX. Satélite, modo e situação de RX apenas/RX-TX ficam explícitos.
- **Cronômetro ao vivo:** antes de AOS, tempo até a passagem; durante, tempo restante até LOS, barra de progresso e horários locais AOS/TCA/LOS. Quando a passagem termina, o indicador troca para a próxima elegível.
- **Frequência prevista com Doppler:** RX/downlink e TX/uplink previstos em MHz, diferenças assinadas em Hz, atualizadas com a velocidade radial da órbita SGP4/TLE/OMM. Antes da passagem a previsão é calculada para AOS; durante a passagem usa a posição atual. O uplink é indisponível para serviços exclusivamente de recepção.
- **Segurança CAT:** a previsão **não altera automaticamente o TS-2000**. Frequências lidas do rádio aparecem apenas no painel CAT após conexão e leitura confirmada; ajuste dos VFOs exige autorização operacional separada. TLE/OMM com época acima de sete dias não gera previsão apresentada como válida nem habilita Doppler automático.
- **Controle de trajetória do mapa:** opções *Última passagem*, 2 h, 5 h, 10 h, 24 h e Personalizado (0,5 a 48 h); direção Passado, Futuro ou Ambos. Passado tem linha sólida, futuro linha tracejada. O mapa permanece offline e os cálculos usam cache orbital; mudança de período não baixa TLE. Preferências persistem entre sessões.
- **Mapa no Windows 7:** substituição de CSS `inset:0` por coordenadas `top/right/bottom/left` para acomodar o QtWebEngine legado e evitar o mapa pequeno no canto. Precisa de confirmação visual em Windows 7 físico.
- **Localização:** a mensagem de solicitação de cadastro da estação é apagada após renderização bem-sucedida do mapa.
- **Compatibilidade:** instalador e portátil, cada um em um arquivo EXE para Win7 x86 e Win11 x64. Atualização automática conservadora, com SHA-256 e confirmação.

*Limitações:* o catálogo de canais pode exigir conexão e atualização do SatNOGS. Se o canal for desconhecido ou incompatível, o aplicativo não inventa um transponder e exibe ausência de previsão operacional compatível. As fontes e a época orbital precisam ser verificadas antes de qualquer transmissão.

## Interface operacional renovada — v1.0.2

**A versão adota a identidade visual PT2VHF Sat Tool** em tons de azul-marinho, ciano e verde-água. O aplicativo mantém as três colunas:
- **Esquerda:** lista de satélites habilitados, modos, seleção e detalhes/transponders.
- **Centro:** mapa-múndi vetorial offline com posição da estação, posição do satélite, órbita (ground track), área de cobertura, zoom e arraste.
- **Direita:** AOS/TCA/LOS e elevação máxima nas passagens, métricas orbitais e painel destacado de **CAT real** com RX FA, TX FB, modo e SAT, incluindo sinalização de desconexão, erro e leitura antiga.

### Mapa corrigido (HTTP 418)
A versão v0.2.0 consultava os tiles públicos da OpenStreetMap Foundation por um QtWebEngine sem identidade de requisição apropriada, e mostrou **418 Access blocked** em uso real. A v1.0.2 **remove essas solicitações** e usa geografia 1:110m do [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), domínio público, integrada ao aplicativo. A base geográfica funciona sem Internet; a atualização de TLE/OMM e dados SatNOGS continua exigindo rede.

O mapa offline tem estilo cartográfico simplificado (não exibe ruas). Orbitas e posições são calculadas a partir dos elementos orbitais ativos; são dados reais, não linhas ilustrativas.

### Ícone oficial em todos os executáveis
- Logo PT2VHF Sat Tool no cabeçalho do aplicativo e README.
- Arquivos `assets/branding/icon-256.png` e `app-icon.ico` gerados durante a compilação a partir da marca oficial.
- O ícone é aplicado ao EXE instalado, ao EXE portátil, à janela e ao Setup Inno, nas versões Win7 e Win11.
- Autotestes do pacote validam que mapa e marca estão incorporados aos EXEs.
- A arte é proposta inicial; [guia de identidade visual](docs/BRANDING.md).

### Importante sobre validação
Os testes automatizados incluem o carregamento das dependências nativas e a inclusão dos ativos visuais no pacote. **Não** equivalem a confirmar renderização correta do QtWebEngine, o comportamento do mapa em Win7 real nem a operação do rádio TS-2000 físico. Mantenha o CAT desconectado para o primeiro teste visual.

## Seleção inteligente e agenda orbital
- Em **Configurações**, selecione os modos da estação (**FM, SSB e CW**) e as bandas disponíveis. O TS-2000 está disponível como modelo inicial em **Rádio / Conexão CAT**; a porta COM pode ser selecionada ou digitada.
- Ao abrir, os satélites candidatos são sugeridos por capacidades e dados conhecidos; hipóteses históricas são rotuladas **não confirmadas** e não autorizam transmissão. A disponibilidade operacional depende dos dados de transponders.
- Em **Satélites para a página principal**, confirme favoritos ou exclusões por NORAD. A agenda lateral mostra apenas habilitados, ordenada por AOS, com TCA, LOS, elevação máxima e modos; o mapa central acompanha o selecionado.
- Na área do mapa, o painel CAT mostra as frequências realmente lidas **FA RX / FB TX**, SAT e modo MAIN, independentemente das frequências nominais ou calculadas por Doppler. A consulta CAT é assíncrona, aproximadamente a cada segundo, com alerta quando a leitura está desatualizada.
- A seção **TLE / Efemérides** permite ajustar a cadência (mínimo de 2 h); a aba **Sobre** apresenta versão, fontes e licença.
- Fotos são pesquisadas no **Wikimedia Commons** por título correspondente, com autoria/licença; quando não identificáveis, mostra-se um aviso em vez de uma imagem não verificada.

## Publicação e verificações dos EXEs
- O GitHub Actions gera dois instaladores `*-Setup.exe` e dois portáteis `*-Portable.exe`, um par por plataforma.
- O portable usa PyInstaller **--onefile** e executa seu próprio teste de inicialização NumPy/Skyfield/Qt antes da release. Os checksums SHA-256 são publicados separadamente.
- O GitHub Actions roda em Windows Server 2022; isso **não comprova execução em Windows 7 SP1 real**, funcionalidade do QtWebEngine em todo hardware, conexão serial TS-2000 ou homologação CAT/Doppler.
- O aplicativo não transmite nem envia PTT; conecte o rádio somente após conferir alimentação, cabo serial/nível elétrico, parâmetros CAT, frequências e permissões.

## Descrição do aplicativo

Aplicação independente para Windows, voltada ao rastreamento de satélites amadores e ao controle CAT do **Kenwood TS-2000** pela porta serial. **Versão 1.0.0 — MVP ainda sem homologação em TS-2000 físico.**

## Principais funcionalidades

- Mapa-múndi central (OpenStreetMap/Leaflet) com estação, posição orbital, ground track e área de visibilidade aproximada.
- Catálogo de satélites amadores via **CelesTrak OMM JSON e TLE** (OMM prioritário e TLE como fallback); evita a limitação do TLE clássico para NORAD > 99.999.
- Catálogo de transponders/modos via **SatNOGS DB** com associação a NORAD.
- Seleção de satélite, canal, modo e frequências; suporta entradas manuais.
- Próximas passagens pela estação cadastrada em 36h (AOS, elevação máxima, LOS).
- Leitura CAT: `ID`, `SA`, `FA`, `FB`, `MD` (e comando explícito para habilitar SAT sem TRACE).
- Correção Doppler geométrica com atualização controlada de `FA` (RX) e `FB` (TX), quando autorizada pelo operador.
- Configurações persistentes, porta COM, velocidade, stop bits, captura de localização pelo sistema e log CAT.

## Requisitos

- **Windows 10 (1809+) ou 11 x64**, Linux x64 ou macOS Apple Silicon; porta serial RS-232 do Kenwood TS-2000 com cabo/interface elétrica apropriada; mesma configuração de baud rate no rádio e no aplicativo.
- Internet para atualizar efemérides, transponders e carregar as camadas do mapa; dados em cache permanecem disponíveis para cálculo orbital, sujeitos ao vencimento.
- Para executar em desenvolvimento: Python 3.11 + PySide6 e `requirements.txt` (ou `requirements-win11.txt`). A edição Windows 7 (PySide2) foi aposentada na v1.9.9.

## Uso e segurança

1. Em **Configurações**, informe indicativo, latitude (sul negativa), longitude (oeste negativa), altitude e elevação mínima. Ou tente capturar a localização no Windows; confira precisão e salve.
2. Clique em **Atualizar órbitas (OMM + TLE)** e selecione o satélite desejado. OMM JSON é preferido; TLE é baixado para interoperabilidade e contingência.
3. Selecione transponder e modo, confirme frequências RX/TX publicadas. Alguns satélites e canais são só de recepção. Verifique se o modo realmente está ativo e se há autorização de uso.
4. Em CAT, configure COM/baud/stop bits compatíveis com o rádio e clique **Conectar**. O software exige a resposta `ID019;` do TS-2000.
5. Clique **Ativar SAT / desativar TRACE** e confirme. O software reconfigura o estado SAT, preservando o canal de memória mas podendo alterar o roteamento MAIN/SUB; não avance sem conferir o rádio.
6. Clique **Aplicar RX/TX** para uma programação inicial com confirmação. O ajuste leva em conta o Doppler calculado.
7. Caso queira ajustes contínuos, habilite **Doppler automático** durante uma passagem visível. Essa opção é desligada ao iniciar, em perda de conexão, fora da passagem e com OMM de idade superior a 7 dias.

**Importante:** O programa **nunca transmite nem envia PTT**. Alterar a frequência TX, porém, pode afetar a próxima transmissão por PTT físico. Confirme faixa, licenciamento, tom, modo, potência e transponder ativo no rádio antes de transmitir. Modo TX SUB ainda é apenas uma indicação na interface; a gravação automática de MD atua somente sobre o modo MAIN.

## Publicação do código e das releases

O repositório `alexpmr/PT2VHF-Sat-Tool` começou com `README.md` e `LICENSE` MIT. A publicação no `main` dispara a compilação e, somente após os autotestes dos EXEs, publica a release v1.0.2 com os quatro arquivos e respectivos checksums.

## Fontes, créditos e licenças

- [Manual oficial Kenwood TS-2000](https://www.kenwood.com/usa/Support/pdf/TS-2000-Owner-Manual.PDF), Apêndice CAT (comandos SA/FA/FB/MD).
- [CelesTrak](https://celestrak.org/NORAD/elements/): dados OMM dos objetos do grupo amateur, sujeitos à política de uso do provedor.
- [SatNOGS DB](https://db.satnogs.org/): dados de transponders sob **CC BY-SA 4.0**; confirmar atribuição e compartilhamento apropriado de derivados.
- Mapa [OpenStreetMap](https://www.openstreetmap.org/copyright) e Leaflet 1.9.4 (BSD-2-Clause); os tiles públicos não são destinados a uso massivo.
- Python Skyfield/SGP4 para cálculo orbital.

## Atualização automática dentro do aplicativo

- O indicador de versão fica na **barra superior**: verde quando nenhuma versão nova é encontrada, laranja quando há nova release, cinza quando a edição atual é de desenvolvimento. Ao clicar, a aplicação consulta o GitHub.
- Verificação automática no início e a cada **15 minutos** (personalizável em Configurações); opção de incluir ou não pré-lançamentos; aviso único por versão e **changelog**.
- A seleção de download respeita obrigatoriamente o **sistema-alvo e o tipo de distribuição** (Win11-x64, Linux ou macOS; Setup ou Portable). A atualização de um canal jamais substitui automaticamente o outro.
- Após consentimento do operador, baixa o pacote e valida o SHA-256 divulgado pela release; sem hash válido, falha fechada. Desliga Doppler, desconecta CAT e encerra o aplicativo antes da instalação. A edição **Setup** abre o instalador; a edição **Portable** atualiza seus arquivos sem apagar `data/`.
- O atualizador do Windows usa o PowerShell do sistema e HTTPS/TLS moderno.
- Atualizar o software **não significa** habilitar transmissão. As frequências/autorizações operacionais continuam sob responsabilidade do radioamador.

## Satélites correntes e suas características

A aba **Satélites** é gerada a partir do **catálogo atual CelesTrak OMM/TLE**; não existe lista fixa congelada no código. Apresenta nome, identificador NORAD, inclinação orbital, período orbital, frequências de downlink e modos de modulação existentes no cache SatNOGS, além da indicação do estado dos canais publicados. A seleção abre o satélite diretamente na aba de operação, mostrando também excentricidade, época orbital e transponders. A busca aceita nome, NORAD, frequência e modo.

**Critério de qualidade:** presença em OMM/TLE é **objeto rastreável**, não comprovação de transponder ativo. Canal cadastrado como ativo no SatNOGS não garante que esteja no ar naquele momento. Algumas informações só aparecem após a consulta do transmissor ao SatNOGS. Não presumir permissão de TX com base apenas no cadastro comunitário.

## Limitações conhecidas

- Não houve teste físico do TS-2000, nem compilação/execução do aplicativo em Windows neste ambiente.
- O provedor de geolocalização depende do Windows e das permissões; não é GPS garantido.
- O mapa depende de Internet para CDN/tiles; previsão e CAT podem usar cache quando disponível.
- Alguns satélites do grupo amateur não têm transponder amador ativo; entradas do SatNOGS são comunitárias.
- O roteiro do transponder invertido usa interpolação linear; operador deve validar sinais e offsets.



## Diagnóstico de inicialização (v1.0.2)

O build anterior apenas verificava a existência do EXE. Agora o GitHub Actions **executa os binários congelados**, verificando importação nativa do NumPy, BLAS, Skyfield, Qt e da aplicação. Se falhar, o pipeline bloqueia a release.

Se persistir erro ao abrir, na pasta do aplicativo execute:

```powershell
# a partir da v1.7.2 o EXE leva a versão no nome (ex.: PT2VHF-Sat-Tool-v1.7.2.exe)
$exe = Get-ChildItem .\PT2VHF-Sat-Tool*.exe | Select-Object -First 1
& $exe.FullName --self-test "$env:TEMP\PT2VHF-Sat-Tool-diagnostics.json"
Get-Content "$env:TEMP\PT2VHF-Sat-Tool-diagnostics.json"
```

O JSON mostra o traceback e as versões usadas. O Win7 SP1 requer atualizações do sistema e runtime Visual C++/UCRT apropriados. Instalar Python ou NumPy no PC não corrige um aplicativo congelado. Não baixe DLLs de sites não oficiais. NumPy travado em 1.23.5 (Win7) e 1.26.4 (Win11); o teste no runner não substitui homologação no Windows real.
