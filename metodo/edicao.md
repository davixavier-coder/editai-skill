# Edição (pipeline do método)

`AEV` = `python <PACOTE>/scripts/aev.py` (o próprio script entra no ambiente do engine quando precisa).
`PROJ` = a pasta do vídeo. Mostre à pessoa 1 linha por fase ("🎙️ transcrevendo", "✂️ cortando", "🎞️ renderizando"…),
sem comandos nem logs. Rode o que demora (face, render, fx, matte, compose) em segundo plano e não fique checando à toa.

## 0. Preparar
- `AEV doctor` (se faltar algo, explique e peça pra rodar o instalador ou instalar o item).
- `AEV init PROJ` → coloque os vídeos em `PROJ/brutos/` (baixar do Drive/link só com permissão; arquivos originais).
- `AEV probe PROJ` → duração, HDR, fps. Pegue um frame pra ver enquadramento e o topo da cabeça.
- **Referência ("quero igual esse Reel"):** se a pessoa mandar um vídeo que ela gosta (arquivo; baixar link só com
  permissão), meça antes de editar: `python <PACOTE>/motion/scripts/look.py ref.mp4 --out PROJ/edit/ref` → anote
  **cortes por segundo e duração média dos planos** (`cuts.txt`), **trechos parados** (`still.txt`), **movimento médio**
  (linha MOTION) e, na folha de frames, o tamanho/posição da legenda e do motion. Esses números viram a meta do vídeo:
  no fim rode o `look.py` no seu render e compare lado a lado com a pessoa. A referência dá o ritmo, não o conteúdo:
  nada de copiar texto, arte ou trilha dela.

## 1. Transcrever e escolher os takes
- `AEV transcribe PROJ` → `edit/chunks.json` (cada trecho de fala transcrito sozinho).
- `AEV takes PROJ` → proposta: **fica a última versão completa de cada frase; sai a frase cortada no meio ou regravada.**
  Com `PROJ/roteiro.md` (linhas numeradas) ele confere frase por frase e avisa frase faltando/duplicada.
- **Revise o relatório você mesmo** (o texto de cada trecho) e mostre à pessoa a lista do que sai, em 1 bloco curto.
  Ajuste `edit/takes.json` à mão se precisar.
- **Nunca** tire palavra de dentro de uma frase que fica. Se a pessoa falou algo errado (um número, "dia 8" em vez de 9),
  **avise e deixe ela decidir** (manter, regravar, cortar). Não corte por conta própria.
- Se a fala mudou em relação ao roteiro (comum!), o motion segue a FALA, não o roteiro.

## 2. EDL e linha do tempo
- `AEV edl PROJ` → `edit/edl.json`: segmentos, palavras com frame, e o **soquinho** (cover/impact/black) achado pelo
  brilho dos frames depois da última fala. Confira num contact sheet dos últimos ~30 frames:
  `ffmpeg -i <take> -ss <fim-1.5> -t 2.5 -vf "fps=30,scale=120:-1,tile=15x5" -frames:v 1 PROJ/edit/check/fim.jpg`.
  O preto entra **depois** que o punho cobre a lente inteira (2 frames de impacto). Ajuste com `--punch SEGUNDOS`.
- `AEV timeline PROJ` → `film/timeline.js` (o motion usa: `F('palavra')`, `SEG`, `TL.punch`).

## 3. Rosto e voz
- `AEV face PROJ` → mede a pele em cada arquivo e ajusta o brilho pro `rosto.alvo_pele` (sem estourar), converte HDR,
  corta 1080x1920 com zoom alternado e normaliza a voz (-14 LUFS). **Abra `edit/check/brilho_*.jpg`** (antes/depois) e,
  se a pessoa achar claro/escuro, ajuste `rosto.alvo_pele` (±0.04) e rode de novo (pergunte se salva no perfil).
- Pegue um frame do `face_track.mp4` como `film/assets/plate.png` (preview do motion).

## 4. Motion
Siga `metodo/motion.md` (ideia, marca, cenas pela transcrição) e o `motion/SKILL.md` (craft, gates).
- Base: `film/index.html` (veio do `starter.html` no init). Preview: copie pra `preview.html` com `<html data-plate>` e
  renderize stills: `node <PACOTE>/motion/scripts/render.mjs PROJ/film/preview.html --still 1,3.5,… PROJ/film/stills`.
  Monte uma folha com os stills e **olhe** (descreva cada quadro em 1 frase) antes do render final.
- `node <PACOTE>/motion/scripts/lint.mjs PROJ/film/index.html` (gate G5).
- `AEV render PROJ motion` → `film/out/motion_alpha.mov` (+ `.events.json` com cortes, telas cheias e sons).
  Pra corrigir só um trecho: `--from S --to S` e emende no ProRes com `-c copy` (todo frame é keyframe).
  Máquina com pouca RAM (≤ 8 GB): 1 render de Chrome por vez.

## 5. Transições, silhueta, legendas, som
- `AEV fx PROJ` → transição nos cortes rosto→rosto (`transicoes.corte_rosto`).
- `AEV matte PROJ` → silhueta (o motion flutuante passa atrás da pessoa). Desligada nas telas cheias automaticamente.
  Opcional: sem silhueta, o motion fica por cima de tudo.
- Legendas: crie `edit/video.json` com `{"palavra_cta": "CLONE", "correcoes": {"cloud": "Claude"}}` (grafias que o
  whisper erra: nomes, marcas, comandos). `AEV captions PROJ` (confira os grupos impressos) → `AEV render PROJ captions`.
- `AEV sfx PROJ` → efeitos dos motions (marcas `sfx`) + cortes. Sons: `editonny/visuals/library/effects/effects.json`.

## 6. Final e revisão
- `AEV compose PROJ --out "NOME (final).mp4"` → `final/`. Música do perfil (arquivo ou biblioteca CC0 por clima).
- `AEV check PROJ` → gates do `look.py` (duração, áudio -14 LUFS, pico ≤ -1 dBTP; o preto final de 0,4 s é intencional)
  e o lint. **Olhe frames-chave do final:** cada transição, a silhueta no meio de uma flutuante, as legendas e o soco
  (o motion some quando o punho toma a lente; preto depois do impacto).
- **Mostre o preview à pessoa ANTES de entregar ou subir.** Ajuste o que ela pedir; pergunte se salva no perfil.
- Entrega: a pasta `final/`. Subir em Drive/rede só com conector + permissão explícita, e confira o tamanho em bytes depois.
- Escreva `PROJ/NOTE.md`: o que foi removido da fala, o que é real × ilustrativo no motion, os números dos gates.
