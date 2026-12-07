# PT2VHF Support no Sat Tool — tela "Apoie o projeto"

Contribuição voluntária por Pix, Buy Me a Coffee e GitHub Sponsors. O PT2VHF Sat Tool continua **100% gratuito**,
sem publicidade, sem assinatura obrigatória e sem nenhuma diferença de funções entre quem contribui e quem não
contribui. Nenhuma função do programa consulta este módulo, e uma falha dele não trava, atrasa nem derruba o resto.

Este módulo é uma **porta** do PT2VHF Support publicado no **PT2VHF Mesh Analyzer v0.7.0** (repositório
`alexpmr/PT2VHF-Mesh-Analyzer`, tag `v0.7.0`). O contrato, a configuração assinada, a chave pública, o formato e as
regras de segurança são os mesmos. A documentação completa está lá, em `docs/support/`:

| Documento (Mesh Analyzer v0.7.0) | Assunto |
|---|---|
| `ARCHITECTURE.md` | componentes, fluxo de validação, limites e tempos |
| `SECURITY.md` | controles de segurança e o que o módulo nunca faz |
| `THREAT_MODEL.md` | ameaças e mitigações |
| `TEST_PLAN.md` | plano de testes |
| `KEY_MANAGEMENT.md`, `DEPLOYMENT.md`, `INCIDENT_RESPONSE.md` | chave, publicação e incidentes (só o mantenedor) |

Aqui ficam só uma cópia de `support.schema.json` e `support.example.json` (conferidas por teste contra o código) e
este arquivo, que descreve **o que é diferente no Sat Tool**.

## Configuração publicada (igual para todos os programas)

- `https://www.pt2vhf.com/api/support.json` e `https://www.pt2vhf.com/api/support.json.sig`
- Chave pública de produção Ed25519: `key_id c166fd0e203c8a4c`,
  `wq5Jb4iLSJ4G1O1eb8aH+rUFa2HTVQFMLYbb8PUE9GQ=` (o `key_id` são os 16 primeiros dígitos hexadecimais do SHA-256 da
  chave; conferido por teste). Lista de revogadas vazia.
- A ferramenta de assinatura (`tools/pt2vhf_support_signer.py`) existe só no Mesh Analyzer e só o mantenedor usa.
  Este repositório não tem chave privada, ferramenta de assinatura nem configuração própria.

## Diferenças em relação ao Mesh Analyzer

| Ponto | Mesh Analyzer v0.7.0 | Sat Tool |
|---|---|---|
| Pacote | `mesh_analyzer/support/` | `sat_tool/support/` (mesmos arquivos e regras) |
| Interface | página web (`ui.html`) + API local `/api/support/*` | janela Qt (`sat_tool/support_dialog.py`), chamada direta ao `SupportService`; **não há rotas HTTP** |
| Acesso pela rede | rotas só locais (CSRF + Host) | o painel web da LAN (`sat_tool/web_ui.py`) **não tem** tela nem rota de apoio (teste) |
| Contexto TLS | `mesh_analyzer.net.ssl_context()` (truststore/certifi) | `client.ssl_context()`: `ssl.create_default_context()` (CAs do sistema) + CAs do `certifi`, as mesmas que o `requests` usa no resto do programa; TLS 1.2+, cadeia e nome conferidos |
| User-Agent | `PT2VHF-Mesh-Analyzer/<versão>` | `PT2VHF-Sat-Tool/<versão>` (mesmo padrão dos outros acessos do programa) |
| QR Code | codificador do ReportLab | biblioteca `segno` (nível M, modo byte). O **texto do Pix Copia e Cola é idêntico** ao da referência (vetores de `test_support_pix.py`); a matriz do QR pode usar outra máscara, o que não muda o conteúdo lido pelo banco |
| Log | `pt2vhf.mesh` | `pt2vhf.sattool` (só códigos de motivo; nunca chave Pix, código, valor ou dado pessoal) |
| Pasta local | `<dados>/support/` | `<pasta de configurações do Sat Tool>/support/` (ao lado de `settings.json`; no portátil, `data/support/`) |
| Botões | barra superior, Ajuda e Sobre | botão **♥ Apoie o projeto** no topo da janela e na aba **Sobre** (o Sat Tool não tem tela de Ajuda) |
| Idiomas | pt, en, es | os 10 do programa (pt-BR, en, es, fr, de, it, ja, pl, nl, zh-Hans), no catálogo `sat_tool/locales/` |

## Bibliotecas

| Uso | Biblioteca | Por quê |
|---|---|---|
| Ed25519 | `cryptography==46.0.3` (Apache-2.0/BSD, PyCA) | a mesma da referência; Ed25519 existe desde a versão 2.6 e as rodas trazem OpenSSL 3, então funciona no Python 3.11 de todas as builds (Windows 10/11 x64, Linux x64, macOS arm64) |
| QR Code | `segno==1.6.6` (BSD-3-Clause) | Python puro, sem dependências, mantido; muito menor que trazer o ReportLab inteiro só para o QR |
| HTTPS | `urllib` + `ssl` da biblioteca padrão | mesmo cliente da referência: permite recusar qualquer redirecionamento, limitar tamanho e exigir TLS 1.2 de forma explícita |

## Comportamento (resumo do contrato)

1. Nada é consultado até o usuário clicar em **♥ Apoie o projeto**. A consulta roda numa thread; a janela só
   acompanha o andamento com um temporizador.
2. Assinatura Ed25519 sobre os bytes recebidos → JSON estrito → esquema fechado → validade → versão → cache.
3. Falha de rede: cache de até 24 h, revalidado. Falha de segurança: desabilita, apaga o cache e bloqueia até uma
   nova validação. Nova consulta só depois de 1 h; após falha, 60 s dobrando até 1 h.
4. Em qualquer falha a tela mostra "Contribuições temporariamente indisponíveis" e o programa segue normal. Se a
   biblioteca de criptografia não puder ser carregada, a tela fica indisponível e nada é baixado.
5. Pix Copia e Cola e QR Code gerados no aparelho; copiar usa o código em memória; o aviso do beneficiário fica
   sempre visível; o código é apagado da memória ao fechar a janela.
6. Links por comparação exata, conferidos de novo ao abrir, no navegador padrão, com o servidor ao lado do botão.

## Testes

- `tests/test_support_core.py` e `tests/test_support_pix.py`: portados da referência (assinatura, JSON estrito,
  esquema, URLs, rollback/replay, cache, recuo, cliente HTTPS, BR Code).
- `tests/test_support_app.py`: janela Qt (offscreen) com configuração assinada por **chave descartável**, botões do
  topo e da aba Sobre, troca de idioma, falhas, painel web sem apoio, traduções, dependências, âncora de produção e
  ausência de chave privada no repositório.
- Autoteste do binário (`--self-test`): confere Ed25519 (vetor da RFC 8032), QR Code e a âncora embutida.
