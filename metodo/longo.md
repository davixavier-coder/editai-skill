# Vídeo longo (5 a 15 min: YouTube, aula, VSL)

O método curto tenta prender nos 3 primeiros segundos e acabar antes da pessoa ir embora. No longo, o problema é outro:
**a atenção cai em pontos previsíveis**, e o vídeo precisa ter alguma coisa pronta em cada um deles. Este arquivo diz
o que muda em relação ao Reels. O resto (takes, brilho, legenda, motion, som) segue `metodo/edicao.md`.
`AEV` = `python <PACOTE>/scripts/aev.py`.

## 0. Antes de começar: formato e tempo
- **Formato:** YouTube = deitado. No perfil do projeto: `"formato": {"largura": 1920, "altura": 1080, "fps": 30}`.
  O pipeline lê esse valor, mas foi feito e testado em 9:16. No primeiro longo deitado, confira o enquadramento do rosto
  e a posição da legenda numa folha de frames antes do render inteiro.
- **Tempo de render:** motion pesado (3D, desfoque de movimento) roda perto de 1 quadro por segundo. 10 min assim = horas.
  Combine com a pessoa: motion **leve** (texto, cartões, setas, sem 3D) na maior parte, e motion caprichado só nos
  pontos de virada (seção 3). Renderize por capítulo (`AEV render PROJ motion --from S --to S`), um de cada vez.
- **Duração:** 8 a 12 min é onde a maioria dos temas rende. Mais que 15 só se o assunto pedir e o roteiro aguentar.

## 1. Roteiro em capítulos
Escreva o roteiro (`metodo/roteiro.md`, com checagem de fatos) já dividido assim:

| Bloco | Tempo | O que precisa ter |
|---|---|---|
| Abertura | 0:00–0:30 | O gancho, o que está em jogo e uma prévia do que vem. Tudo resolvido até 0:30, que é onde mais gente sai. |
| Capítulo 1 | até ~3:00 | A base. **Uma entrega de verdade antes dos 2 min** (o primeiro "valeu a pena ter ficado"). |
| Re-gancho | ~15 s | Uma pergunta ou promessa pro próximo bloco ("e aqui começa a parte que ninguém faz direito"). |
| Capítulos 2 a 4 | 2 a 4 min cada | Uma ideia por capítulo. Prova, exemplo ou demonstração em pelo menos um deles. |
| Respiro | ~15 s | Pausa visual, humor ou "deixa isso assentar" entre dois capítulos densos. |
| Conclusão + CTA | ~1 min | O que muda pra quem assistiu e o CTA. No YouTube, nada importante nos últimos 20 s (a tela final cobre). |

Regras do roteiro:
- **No máximo 5 ou 6 capítulos.** Mais que isso, o vídeo vira lista.
- **Laço aberto no primeiro minuto:** levante uma pergunta cedo e só responda lá pela metade.
- **Re-gancho a cada 3 ou 4 min**, de verdade (uma promessa que o próximo trecho cumpre), não frase de efeito vazia.
- Fale um pouco mais devagar que no Reels: dá pra respirar.

## 2. Gravação
`metodo/gravacao.md` vale igual. A mais: **grave por capítulo** (um arquivo por capítulo, pausando entre as frases).
Errou, refaz só a frase. O `AEV takes` continua escolhendo a última versão completa de cada frase.

## 3. Ritmo de edição (onde a atenção cai)
O vídeo longo tem três pontos de queda previsíveis. Planeje cada um no `film/STORYBOARD.md` antes do motion:

1. **0 a 30 s:** mudança visual a cada 3 a 5 s (corte de zoom, texto na tela, motion). É o único trecho com ritmo de Reels.
2. **2 a 3 min:** a curiosidade inicial acabou. Entregue algo antes dos 2 min, e lá pelo 1:45 faça uma **quebra
   grande**: troca de enquadramento, uma rajada de 5 a 10 cortes rápidos (10 a 15 s) ou um motion caprichado.
3. **55 a 65 % do vídeo:** segunda queda. Feche ali o laço aberto do começo e coloque outra quebra grande.

No resto:
- **Quebra pequena a cada 20 a 30 s:** texto na tela com o número ou a palavra-chave, um zoom, um efeito discreto.
- **Quebra grande a cada 60 a 90 s:** motion, mudança de cenário, música mudando de energia na troca de capítulo.
- **Nunca mais de 15 s sem mudar nada** na imagem.
- Nada de rajada o tempo todo: calmo, rajada, calmo. O contraste é o que segura.

## 4. Som
- **Música contínua** do começo ao fim, uns 18 a 20 dB abaixo da voz enquanto ela fala (ducking), voltando nas pausas.
- **Troca de faixa ou de energia só na troca de capítulo**, com 2 a 3 s de transição. Ritmo parecido entre as faixas.
- **Volume por capítulo:** confira o LUFS de cada capítulo. Diferença maior que 2 LU entre eles = alguém vai mexer no
  volume. Final em −14 LUFS e pico até −1,5 dBTP.

## 5. Conferir antes de mostrar
- `AEV check PROJ` (gates do `look.py`): duração, áudio, cortes.
- No `cuts.txt` do `look.py`, procure **intervalos maiores que 25 s sem corte**. Em cada um, tem que existir motion ou
  texto na tela (veja na folha de frames). Se não tem, é um buraco: avise e proponha uma quebra.
- Confira se a primeira entrega acontece antes dos 2:00 e se o laço aberto fecha perto da metade.
- Folha de frames por capítulo (uma por capítulo, não uma pro vídeo inteiro) e preview pra pessoa antes do render final.

## 6. Capítulos no YouTube e cortes pro Reels
- Gere a lista de capítulos pra descrição (`0:00 Abertura`, `0:30 …`) a partir dos inícios de capítulo na EDL.
- Depois de pronto, o vídeo longo vira matéria-prima de Reels: `metodo/cortes.md` (o melhor trecho de cada capítulo).

Ideias de estrutura e ritmo inspiradas no guia de vídeo longo do OpenMontage (AGPL-3.0). Nada do texto ou do código dele
foi copiado; os números são práticas comuns de retenção do YouTube.
