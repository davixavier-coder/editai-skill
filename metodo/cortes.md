# Cortes: vídeo longo → vários Reels

Pra live, podcast, aula, entrevista ou palestra: achar os melhores trechos, recortar cada um em 9:16 seguindo o rosto e
editar no pipeline normal. `AEV` = `python <PACOTE>/scripts/aev.py`.

## 1. Transcrever o longo
- `AEV init LONGO` e coloque o vídeo em `LONGO/brutos/` (baixar de link só com permissão; arquivo original).
- `AEV transcribe LONGO` → `LONGO/edit/chunks.json` (cada trecho de fala com início/fim em segundos e palavras).
  Vídeo de 1 h leva alguns minutos: rode em segundo plano e avise a pessoa.

## 2. Escolher os trechos (você lê, a pessoa decide)
Leia o `chunks.json` inteiro e proponha **3 a 5 trechos**. Cada um precisa de:
- **Gancho nos 3 primeiros segundos:** a primeira frase já prende sozinha (uma afirmação forte, um número, uma pergunta,
  uma contradição). Se o trecho bom começa morno, procure uma frase de gancho logo antes ou depois.
- **Se sustenta sem contexto:** quem nunca viu a live entende. Nada de "como eu falei antes", "isso aí", nome que não
  foi apresentado.
- **Fechamento:** termina numa conclusão, virada ou frase de efeito, não no meio do raciocínio.
- **20 a 60 s**, começando no início de uma frase e terminando no fim de outra (regra 3: nunca cortar fala no meio).
- **Variedade:** misture tipos (dica prática, opinião forte, história, número/dado, erro comum), não 5 da mesma coisa.

Mostre numa tabela curta: nº · título provisório · de–até (mm:ss) · primeira frase · por que funciona. A pessoa escolhe,
muda os limites ou pede outros. Nada é recortado antes do sim.

## 3. Recortar cada trecho
`AEV corte LONGO --de S --ate S --nome NOME` (segundos; `--destino PASTA` muda onde o projeto novo nasce, padrão = ao
lado do LONGO; `--arquivo F` se houver mais de um vídeo em `brutos/`).
- Cria o projeto `NOME/` com o trecho em `brutos/NOME.mov`, já em 1080×1920.
- **Vídeo deitado (16:9):** a "câmera" segue o rosto. Acha o rosto 2× por segundo, suaviza e só anda quando ele sai do
  meio, com um movimento curto e suave (parece operada, não tremida). HDR vira SDR aqui mesmo.
- **Vídeo em pé:** só recorta.
- Confira `NOME/edit/corte.json`: `rosto_achado` abaixo de 0,6 = o rosto sumiu muito (tela compartilhada, plano aberto,
  duas pessoas). Olhe 3 quadros e avise a pessoa; nesses trechos a câmera fica parada.
- Podcast com duas pessoas: a câmera fica no rosto **maior** no quadro, não em quem está falando. Se a pessoa quiser
  alternar entre os dois, recorte em pedaços (um `corte` por fala) e junte na edição.

## 4. Editar cada um
Em cada `NOME/`, siga `metodo/edicao.md` a partir da etapa 1 (transcrever, takes, EDL, rosto, legenda, motion, som,
final). Diferenças de um corte de live:
- **Não há roteiro:** `takes` só propõe; quase sempre fica tudo (é fala corrida, sem refeitos).
- **Gancho escrito:** sugira um texto curto na tela nos primeiros 2 s (o tema em 3 a 6 palavras), já que a pessoa não
  gravou pensando em Reel.
- **CTA:** o fim da live raramente tem CTA. Pergunte se entra um cartão final (palavra do comentário, "parte 2") ou se
  fecha seco na última frase.
- **Áudio de live/podcast** costuma vir baixo ou com eco: o `AEV face` normaliza a voz; se ainda soar ruim, avise antes
  do preview.

Inspirado na ideia de "clip factory" do OpenMontage (AGPL-3.0). Nada do código ou dos textos dele foi copiado.
