# Vídeo de lançamento (plano-sequência)

Filme curto de produto feito só de motion: lançamento, teaser, demo de funcionalidade, anúncio de app/ferramenta/skill.
10 a 30 s (demo narrada até ~60 s). Pode ter a voz da pessoa ou narração por baixo, mas não tem o rosto dela na tela.
As regras de "atravessar" (seção 3) também valem pras sequências em **tela cheia** dos Reels normais (`metodo/motion.md`).

O craft (timing, eases, gates G0–G5, "never ship") continua sendo o do `motion/SKILL.md`. Este arquivo acrescenta o que
faz um lançamento parecer filme e não apresentação de slides: **cada cena nasce da anterior**, e isso é **medido**.

## A ideia central
Um filme de lançamento fraco é: título, some, tela do app, some, cartão de funcionalidade, some, logo. Cada cena pode
estar bonita e o todo ainda parece PowerPoint, porque uma cena **substitui** a outra.
Aqui, em toda fronteira entre dois beats, **alguma coisa que está na tela sobrevive e vira visivelmente a próxima cena**:
- a caixa de prompt **se abre** e vira a janela do app; a janela **se reorganiza** e vira o celular;
- a barra **se achata numa linha**, a linha **corre pela tela** e vira a primeira linha do próximo layout;
- a câmera **atravessa** um cartão até ele *ser* a próxima cena;
- um objeto **bate** noutro e é essa batida que começa o beat seguinte;
- no fim, os elementos **se recolhem** e formam o logo.
E uma câmera só segura tudo: ela não corta, ela acompanha.

## Antes: perguntas de lançamento (no lugar da entrevista)
Quem só quer um filme de lançamento **não faz a entrevista de Reels** (`metodo/entrevista.md` é sobre gravar o rosto).
Uma rodada, no máximo 4 perguntas: **o que é o produto** (link/PDF/prints) · **formato e duração** (vertical 15 s
recomendado) · **som** (música + efeitos · voz da pessoa · voz gerada por ela, ex. ElevenLabs · sem som) · **visual**
(cores da marca · identidade fixa · vídeo de referência). Depois, o briefing: o que o vídeo anuncia, o CTA, números
reais. Se já existe um filme anterior do mesmo produto na pasta, o novo **não repete** o conceito nem a câmera dele.

**Com narração**, a ordem é: texto (`metodo/roteiro.md`, ~2,6 palavras/s) → a pessoa grava ou gera a voz → o motion
segue o áudio. Pra não esperar, monte com tempos estimados numa tabela `LINES = [[início, fim], ...]` e prenda **todos**
os movimentos a ela; quando o áudio chegar, transcreva e troque só a tabela.

**Produto sem tela** (PDF, curso, prompt, serviço): o material real vira o mundo (as páginas, as frases, os números do
próprio material). Não invente interface de app que não existe.

## Passo a passo (nessa ordem)

### 1. Referência em números (se a pessoa mandar um vídeo que ela gosta)
`python <PACOTE>/motion/scripts/look.py ref.mp4 --out ref-look` → leia `cuts.txt`, `still.txt` e a folha de frames.
Anote: **quanto do vídeo fica parado** (bons lançamentos ficam ~1/3 do tempo quase parados), **quantos cortes e onde**
(costumam vir em rajadas, não espalhados), **tamanho dos elementos** (pequenos, com muito espaço vazio). O filme tem
que bater esses números. Sem referência, use os padrões do `motion/SKILL.md`.

### 2. Mundo da marca
Igual ao `metodo/motion.md` seção 1 (`brand.mjs`, telas reais, cor de destaque verificada no `board.png`).

### 3. Três conceitos — a pessoa escolhe
Um conceito é **uma frase sobre a imagem**, não sobre o produto. Escreva três que mudem a *ideia central*, não três
versões da mesma sequência de cartões. Tipos que funcionam:
- **um elemento que se transforma em tudo** (o cursor vira o menu, que vira o anel de carregamento, que vira o pingo do i do logo);
- **um zoom só através de escalas** (começa dentro do cursor, abre até o app, mergulha no botão, sai pelo resultado);
- **reação em cadeia** (cada beat é a colisão que começa o próximo);
- **antes × depois lado a lado**, uma metáfora física, uma superfície contínua, um sistema tipográfico.
Pra cada um: o frame do gancho, **o que atravessa cada fronteira**, o que ele proíbe (sem cartões? sem cortes?) e o
visual. Mostre os três e **deixe a pessoa escolher**. A "cadeia de transformação" está no "never ship" do motion como
*padrão automático*; aqui ela só entra se for o conceito escolhido.

### 4. Roteiro de beats com ritmo e passagem
`film/STORYBOARD.md`, uma linha por beat: `tempo · beat · o que se mexe · o que fica parado · câmera · o que atravessa pra próxima`.
- **Ritmo:** a cena mais longa tem **≥ 4×** a mais curta (palavras de 0,25 s ao lado de pausas de 2,5 s). Nunca no metrônomo.
- **Pausa:** pelo menos um trecho quase parado (0,6–1,5 s) antes do momento principal, na imagem e no som. É a pausa que
  faz o movimento seguinte bater.
- **Passagem:** se nada atravessa uma fronteira, é troca de slide, por melhor que seja o ritmo. Corte seco só numa
  rajada de batidas ou no cartão final.
- Elementos pequenos, chão grande. Tela cheia de vídeo/print é exceção (uma pausa calma), não regra.

### 5. Interface refeita, não gravada
A tela do produto é **reconstruída em HTML** a partir dos prints (textos copiados do app/README, nada inventado) e fica
no mesmo plano da câmera, pra dar zoom em qualquer nível sem pixelar. Mecânica de cursor, clique e digitação:
`motion/references/ui-demo.md`. **A causa tem que aparecer**: o cursor/mão/objeto que provoca cada reação.

### 6. Câmera operada (`M.camera`, `M.snap`, `M.whip`, `M.dive`, `M.drift` — `motion/runtime/README.md`)
- **Acompanhar:** ponha o keyframe da câmera ~3 frames **à frente** do objeto, com ease suave.
- **Chicotear:** pra um movimento rápido, a câmera chega **onde o objeto vai pousar antes** dele pousar (`M.whip`/`M.snap`).
- **Mão:** uma flutuação lenta e pequena (`M.drift`) nos trechos de movimento, **zero** nas pausas: parada é parada morta.
- **Batida:** um tremor curto quando algo pousa ou colide.
- **Nunca perder o sujeito:** o que importa não sai do quadro num chicote.

### 7. Montar a composição pra ser medida
- `AEV init <projeto>` cria as pastas, mas o `film/index.html` dele é o motion **por cima do rosto** (Reels). Pra
  lançamento, troque pelo `motion/templates/film.html` (ou uma página com `window.__seek(t)` pura) e `motion/runtime/` se usar. Formato padrão
  **1080×1920** (Reels); 1920×1080 só se a pessoa pedir.
- **O objeto que atravessa tem um `id` só, dos dois lados da fronteira** (a barra que vira janela é o mesmo elemento,
  crescendo; não dois elementos fazendo crossfade).
- Declare as fronteiras na página: `window.__beats = [4.4, 9.5, 12.1]` (segundos). Coisas desenhadas em canvas/3D entram
  por `window.__track = t => ({ id: [x, y, w, h] })`. Batida rápida (risco, carimbo, toque) entra como `{ t, hit: true }`:
  conta no ritmo e não precisa de passagem.
- **A passagem tem que atravessar o começo da frase.** Se a câmera ou a peça param antes da fala começar, a checagem
  vê duas cenas paradas. Comece o movimento ~0,3 s antes e termine depois.

### 8. Render e som
- Rascunho: `node <PACOTE>/motion/scripts/render.mjs film/index.html film/draft.mp4 --scale 0.5`.
- Final (só depois do sim): `... film/final.mp4 --audio film/audio/mix.wav --shutter 180 --subframes 8` — motion blur
  de verdade; movimento rápido sem blur vira cópias piscando.
- Som (`motion/references/sound-sync.md` + efeitos do editonny): **poucos eventos, um ambiente só**, música abaixo das
  batidas, silêncio antes do hit. Nunca um bip diferente pra cada evento.

### 9. Conferir antes de mostrar
```bash
node <PACOTE>/scripts/continuidade.mjs film/index.html            # passagem em cada fronteira + ritmo
python <PACOTE>/motion/scripts/look.py film/draft.mp4 --out film/look --expect <s>
node <PACOTE>/motion/scripts/lint.mjs film/index.html
```
`continuidade.mjs` dá, pra cada fronteira, o que atravessou e o que ficou fixo, e uma nota: **< 0,5 reprova** (é
slideshow), < 0,75 aviso, ≥ 0,75 ok. Também avisa se as cenas têm todas o mesmo tamanho. Reprovou → refaça a passagem
daquela fronteira, não discuta. Cite as notas no `NOTE.md`.
**Leitura dos gates num plano-sequência:** sem cortes, o `look.py` acha que o filme inteiro é o "último plano" e o G3
(último plano ≤ 25 %) falha. Ali, meça a parte do CTA pela frase do CTA (≤ 25 % do filme). No `lint.mjs`, trilhos e peças
de uma máquina podem cair em C1/C6 (barra na borda): confira no quadro e explique no NOTE. O resto do G5 vale. Depois folha de frames, descrição de cada quadro, e só então
o preview pra pessoa.

## Regras duras
- Nunca repita o visual do último filme (paleta, câmera, transições). As ferramentas se reaproveitam; o visual não.
- Nunca troque um beat por outro: **carregue**. `display:none` trocando cenas é slide, mesmo com ritmo perfeito.
- Nunca corte no metrônomo. Nunca deixe o quadro sempre em movimento.
- Nunca mostre uma página inteira em miniatura esperando que o movimento dela seja lido: tela cheia com a mão, ou só um
  pedaço dela vivo num cartão.
- Sem partículas, confete ou faíscas: leem como template.
- Tudo determinístico: o mesmo tempo dá o mesmo frame (`Math.random` só com semente).
- Fatos, números e telas: só reais (`metodo/qualidade.md`). Preview antes de entregar ou postar.
