# Entrevista: o jeito de produzir e editar da pessoa

O método não é um molde. Antes do primeiro vídeo você descobre como ESSA pessoa produz e edita, e salva isso no perfil
(com a permissão dela). Nos vídeos seguintes você só pergunta o que mudou.

## Como perguntar
- Use a ferramenta de perguntas do agente quando houver (no Claude Code: AskUserQuestion; no Codex: pergunte em lista
  curta e numerada). **No máximo 4 perguntas por rodada**, cada uma com 2–4 opções concretas + "outra".
- A opção recomendada vem primeiro, marcada "(recomendado)", e é a que o método do Ambrósio usa.
- Não pergunte o que a pessoa já disse na conversa, o que já está no perfil ou o que dá pra descobrir sozinho
  (ex.: se grava em HDR: rode `aev.py probe`).
- Quem não quer responder tudo: use os padrões do método e avise em 1 linha o que assumiu.

## Rodada 1 — quem e o quê
1. **Formato:** série com número ("Dia N de 30…") · vídeos avulsos · os dois. (Se série: nome e frase da série.)
2. **Conteúdo:** ferramentas/IA/tutorial (Motor A) · autoridade/opinião/lista (Motor B) · vendas/serviço · outro.
3. **Tratamento:** "tu" · "você" · mistura. E a frase de follow fixa, se tiver.
4. **CTA padrão:** comentário-ímã com palavra-chave (recomendado quando tem link/material) · seguir · link na bio · nenhum.

## Rodada 2 — gravação e final
1. **Como grava:** 1 take longo pausando entre as frases e regravando a frase quando erra (recomendado) · 1 arquivo por
   frase · roteiro decorado de uma vez.
2. **Câmera:** iPhone (HDR) · Android · webcam/câmera. Vertical sempre.
3. **Final:** soquinho na tela e corte pro preto (recomendado, padrão do método) · olhar pra câmera e corte · outro.
4. **Cenário:** fundo claro (cortina/parede clara) · escuro · variado. (Define se o motion flutuante é escuro ou claro.)

## Rodada 3 — estética
1. **Identidade visual:** cores da ferramenta de cada vídeo (recomendado: cada vídeo no mundo da marca que ele mostra) ·
   identidade fixa minha (cores/fontes) · misto (minhas fontes, cor da ferramenta).
   Se fixa: peça cores (hex ou print), fontes e um exemplo de post que a pessoa ame.
2. **Quanto motion:** muito (motion em quase toda frase, telas cheias alternando com o rosto, recomendado pro método) ·
   médio · pouco (só os momentos-chave).
3. **Elementos:** marque o que quer (múltipla escolha): palavra do CTA gigante em tela cheia · telas reais da ferramenta ·
   mascote do "pulo do gato" (gato 2D) · contadores com números reais · silhueta (elemento passando atrás da cabeça).
4. **Transições:** dissolve suave com desfoque (recomendado) · empurrão/chicote rápido · íris · corte seco.

## Rodada 4 — legenda, som e rosto
1. **Legendas:** minimalista palavra por palavra, branco pintando na cor do vídeo, até 3 palavras (recomendado) ·
   grande estilo "Hormozi" · sem legenda. Posição: entre o queixo e a interface (padrão) · centro.
2. **Efeitos sonoros nos motions:** sutis (recomendado) · presentes · só momentos-chave · nenhum. Clique nos cortes: sim/não.
3. **Música:** arquivo meu (peça o caminho; lembre que só use música com direito) · biblioteca livre do pacote por clima
   (calm, chill-beat, emotional, groove, hiphop, upbeat) · sem música. Volume padrão 7,5 % (bem baixo, máximo 8 %).
4. **Rosto:** brilho automático pela pele (recomendado) · mais claro · mais escuro. Zoom alternado entre frases: sim/não.

## Rodada 5 — entrega e regras
1. **Entrega:** só a pasta `final/` · também subir no Google Drive/outro (só com conector e permissão) · outro.
2. **Revisão:** sempre mostrar o preview antes de entregar/subir (padrão, não dá pra desligar a parte de mostrar).
3. **Regras pessoais:** algo que nunca pode acontecer na edição? (Ex.: "nunca cortar fala minha sem perguntar".)

## Depois da entrevista
Monte o perfil (modelo em `metodo/perfil-modelo.md`), mostre um resumo de 6–10 linhas e pergunte:
> "Quer que eu salve esse jeito de produzir? **A)** no teu perfil global (vale pra todos os vídeos) · **B)** só neste
> projeto/série · **C)** não salvar"

- Global: `~/.ambrosio-edit-viral/perfil.md`. Projeto/série: `<pasta>/.ambrosio/perfil.md` (só o que muda; ganha do global).
- **Toda vez** que a pessoa pedir algo que muda o jeito dela no meio do trabalho (ex.: "legenda maior", "sem música"),
  aplique no vídeo e pergunte em 1 linha: "Salvo isso no teu perfil (global/projeto) pra próxima?" Nunca grave sem o sim.
- Nunca guarde senha, chave de API, dado pessoal sensível ou caminho de arquivo de outra pessoa no perfil.

## Briefing de cada vídeo (sempre, curto)
Só o que o perfil não responde: tema/ferramenta e link · número do dia (se série) · palavra do CTA e o que vai no direct ·
alguma coisa específica deste vídeo (um dado, um print, um momento engraçado). Máximo 1 rodada.
