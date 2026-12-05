# NOTICE — ambrosio-edit-viral

**ambrosio-edit-viral** — método de roteiro e edição de vídeos virais do Ambrósio (@ambrosiomkt).

Este pacote junta o método do Ambrósio com duas ferramentas de código aberto, copiadas e adaptadas aqui. Cada parte
segue a sua licença. As licenças originais, abaixo, continuam valendo pra essas partes e vão junto em toda cópia.

## 1. Método do Ambrósio (partes próprias)
`SKILL.md`, `metodo/`, `scripts/`, `templates/`, `install.py`, `README.md` — licença em `LICENSE.md`.
`scripts/lib/matte.py` usa o segmentador do editonny; `scripts/lib/sfx.py` e `compose.py` usam a biblioteca de sons/música do editonny.

## 2. motionmaxxing — pasta `motion/`
```
motionmaxxing: looksmaxxing for motion graphics
Made by Tejas Makwana (x.com/makwanatejas170) · github.com/Tejashmakwana/motionmaxxing
Lives inside FinalMotion · finalmotion.video
```
Licença: **Apache License 2.0** (`motion/LICENSE`); avisos de terceiros em `motion/NOTICE` (mantido sem alteração).
Copiado do commit `8c8ec0f`. **Modificações feitas pelo ambrosio-edit-viral** (Apache-2.0, seção 4b):
- `motion/scripts/_cdp.mjs`: a busca do Chrome também procura Chrome/Edge no Windows e o chrome-headless-shell do cache
  do HyperFrames (marcado no arquivo).
- `motion/scripts/render.mjs` / `_cdp.mjs`: o `PAGE_LIB` (contrato de seek da página) saiu do `render.mjs` e foi pro
  `_cdp.mjs`, sem mudar o conteúdo, pra `scripts/continuidade.mjs` usar o mesmo (marcado nos arquivos).
- `motion/scripts/render_alpha.mjs`: arquivo novo, derivado de `render.mjs`, que renderiza com fundo transparente em
  ProRes 4444 com alfa (marcado no arquivo).
- `motion/scripts/lint.mjs`: regra nova Z1 (zona segura do Reels em vídeo 9:16, aviso), marcada no arquivo.
- Não foi copiada a pasta `docs/` (imagens e vídeos de demonstração do README original).

Componentes de terceiros dentro de `motion/` (detalhes em `motion/NOTICE`):
- **GSAP 3.12.5** — Copyright GreenSock. **Não é código aberto** (licença GreenSock Standard "No Charge", https://gsap.com/standard-license) e **não vem neste pacote**: o instalador (`install.py`) e o `aev.py` baixam do npm oficial (`gsap@3.12.5`) na máquina de cada pessoa. Quem usa é responsável por cumprir os termos dela.
- **three.js r186** (MIT), **opentype.js 1.3.4** (MIT), **fonte Inter** (SIL OFL 1.1).

## 3. editonny — pasta `editonny/`
```
MIT License — Copyright (c) 2026 Matheus Gomes
github.com/soumatheusgomes/editonny · instagram.com/matheusgomes
```
Licença: **MIT** (`editonny/LICENSE.md`). Copiado da versão 1.1.0 (commit `49714f2`), sem alterações nos arquivos.
Terceiros dentro de `editonny/` (detalhes em `editonny/engine/THIRD_PARTY_NOTICES.md` e `editonny/visuals/README.md`):
- código adaptado de **browser-use/video-use** (MIT);
- modelos **YuNet** (OpenCV Zoo, MIT) e **MediaPipe Selfie Multiclass** (Google, Apache-2.0; convertido para ONNX sem
  mudar os pesos) — licenças em `editonny/engine/assets/models/`;
- fontes Anton, Montserrat, Figtree, Caveat, JetBrains Mono (SIL OFL 1.1) e Permanent Marker (Apache-2.0);
- efeitos sonoros e músicas **CC0** (créditos em `editonny/visuals/library/effects/CREDITS.md` e no catálogo de música);
- o renderizador **HyperFrames** é baixado do npm na versão fixada quando o fluxo próprio do editonny é usado (não vem no pacote).

## 4. Inspiração (sem código copiado)
`metodo/lancamento.md` e `scripts/continuidade.mjs` são escritos do zero pelo ambrosio-edit-viral, a partir das ideias
publicadas do **onetake** (Patrick, github.com/feitangyuan/onetake): cada beat nasce do anterior, continuidade medida por
fronteira, ritmo com cenas de tamanhos bem diferentes. Nenhum arquivo, texto ou código do onetake está neste pacote (ele é
PolyForm Noncommercial e não pode ir num produto pago).

## 5. Baixados na instalação (não vêm no pacote)
- Dependências Python do engine (`editonny/engine/uv.lock`), cada uma na sua licença.
- Modelo de transcrição **whisper large-v3-turbo** (OpenAI Whisper, MIT; conversões `mobiuslabsgmbh/faster-whisper-large-v3-turbo`
  e `mlx-community/whisper-large-v3-turbo` no Hugging Face).

## Inspiração (sem código copiado)
- **OpenMontage** (OpenMontageInc, github.com/OpenMontageInc/OpenMontage, AGPL-3.0): ideias reimplementadas do zero,
  sem copiar código nem texto — cortes de vídeo longo em vários Reels com reenquadramento pelo rosto
  (`metodo/cortes.md`, `scripts/lib/corte.py`), zona segura do Reels na checagem de layout (regra Z1 em
  `motion/scripts/lint.mjs`), referência medida em números na edição normal e início automático da música pela energia
  (`scripts/lib/compose.py`, `som.musica_inicio_s: "auto"`), e a estrutura e o ritmo de vídeo longo (`metodo/longo.md`). As medidas da zona segura vêm da documentação pública das
  plataformas.
