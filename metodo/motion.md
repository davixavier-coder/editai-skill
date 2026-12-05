# Motion (método do Ambrósio + motion/SKILL.md)

O motion **mostra** o que a pessoa fala, frase por frase, no mundo visual certo. Não é um visual pronto: a estética vem
do perfil (identidade fixa da pessoa, ou o mundo da marca de cada vídeo) e a ideia vem do conteúdo. O craft (timing,
eases, gates, "never ship") é o do `motion/SKILL.md`: leia antes do primeiro motion e siga os gates.

## 1. Mundo visual
- **Cores da ferramenta** (padrão do método): `node <PACOTE>/motion/scripts/brand.mjs <site> PROJ/film/brand` → paleta, fontes,
  logo, telas. Telas reais do produto: imagens do README do repositório, prints do app. Verifique a cor de destaque no
  `board.png` (botão principal, não cor de link).
- **Identidade fixa:** cores/fontes do perfil; a marca da ferramenta entra só nas telas reais.
- Um mundo por vídeo: claro (lavanda, branco) ou escuro (verde-escuro, grafite), com luz suave e textura discreta.
  **Pouco glow.** Nada de neon estourado.
- A **cor de destaque** do vídeo vira a cor da legenda (`legendas.cor_destaque`): grave no `edit/video.json` ou no perfil do projeto.

## 2. Cenas pela fala (não pelo roteiro)
Liste as palavras com frame (`aev.py timeline`) e desenhe 1 cena por frase ou par de frases, alternando:
- **FLUTUA:** sem chão, acima da cabeça, sobre o vídeo da pessoa. Meça o topo da cabeça num frame do `face_track.mp4`
  (normalmente y 540–620): o conteúdo fica entre y 120 e o topo − 40. Fundo claro → elementos escuros/cartões brancos com sombra.
- **TELA CHEIA:** chão próprio cobrindo tudo (a voz continua). Conteúdo entre y 200 e 1440 (a faixa da legenda fica livre).
  Chão claro: escureça a base (degradê escuro de y ~1300 pra baixo, como no `starter.html`) pra legenda branca não sumir.
- Ritmo do método: gancho flutuante → série/nome em tela cheia → alterna a cada 1–2 frases → CTA em tela cheia → follow
  flutuante → soco.
- Cada beat "compra" 1 crença (motion/SKILL.md): mostre a coisa acontecendo (UI real, número real), não um slide.
- Timing: elementos entram 0–2 frames antes da palavra (`F('estrelas')`), contadores terminam no número real, cortes no movimento.

## 3. Repertório do método (use o que o perfil pedir)
- **Palavra do CTA gigante em tela cheia** (degradê na cor do vídeo), com a caixa de comentário digitando a palavra e o
  aviãozinho do direct. Padrão do método.
- **Dispositivo da série** (se for série): uma grade de N itens no estilo da marca, o item do dia acende; a câmera mergulha
  nele e vira a cena do nome.
- **Telas reais:** a captura do app/README numa janela; textos da UI copiados do código/README (não invente botão).
- **Pulo do gato:** mascote opcional (`film/cat.js`, `catSVG(prefixo, largura, {body, eye})`): sobe de trás da cabeça
  (a silhueta passa por cima), pula num cartão, cai com squash no comando/elemento da virada. Reaproveite no follow
  (senta no botão "Seguindo").
- **Retrato da pessoa estilizado** (retícula/linhas na cor do vídeo) quando o tema é avatar/clone/rosto: gere a partir de um
  frame do próprio vídeo; nunca use rosto de terceiros.
- **Carimbos, contadores, gráficos** só com números reais (da fonte checada). O resto é ilustrativo e vai declarado no NOTE.md.

## 4. Transições e som
- Telas cheias: `fullScene(sc, tw, a, b)` com `TRANS` do perfil (`dissolve` suave, `up`, `left`, `iris`). Duas telas
  cheias seguidas: a segunda entra por cima (`kin=true`) e a primeira sai sem transição (`kout=false`).
  `fullScene` marca as janelas `full` → a silhueta desliga nelas e os cortes de rosto ficam de fora.
- Duas ou mais telas cheias seguidas: em vez de dissolve, faça um elemento atravessar (`metodo/lancamento.md` seção
  "A ideia central") e confira com `node <PACOTE>/scripts/continuidade.mjs film/index.html --at <fronteiras em s>`.
- Som: marque com `sfx(frame, id)` só o que tem significado. Aparição `pop-ui-1..4`, item de lista `bubble-pop-1..3`,
  clique do cursor `click-1`, digitação `typing-2`, carimbo `mouth-pop-4`, título `title-swoosh-4`, deu certo `success-4`/`ding-3`,
  erro/falta `soft-error-1`, troca/saída `swish-1..4`. Os volumes saem do perfil (`som.efeitos`).
- **Soquinho:** `if (TL.punch) [...cenas].forEach(s => M.hide(s, TL.punch.cover))` — o punho cobre tudo.

## 5. Conferir antes do render final
- Stills com a placa (`preview.html` + `data-plate`) a cada ~2 s → folha de frames → descreva cada quadro.
- `lint.mjs` (G5). Falsos positivos aceitáveis e explicados no NOTE: cartões de conteúdo na faixa acima da cabeça (C6) e
  selos pequenos (C1). Corrija o resto (texto que estoura o cartão, "label · valor", kicker).
- Erros comuns: elemento sem `position:absolute` (use o `el()` da base), texto digitado com quebra (o `M.type` usa `white-space:pre`:
  quebre a linha à mão), palavra gigante maior que a tela (≤ 0,9 da largura), 2 renders de Chrome ao mesmo tempo.
