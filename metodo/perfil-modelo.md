# Modelo de perfil

Copie este modelo pra `~/.ambrosio-edit-viral/perfil.md` (global) ou `<projeto>/.ambrosio/perfil.md` (projeto/série,
só com o que muda). Exemplo real completo: `metodo/perfil-exemplo-ambrosio.md`. A parte em texto é pra você (agente) ler antes de roteirizar e editar. O bloco ```json é lido pelos
scripts (`aev.py perfil` mostra o resultado final). Atualize só com o sim da pessoa.

```markdown
# Perfil de produção — <nome / @>

Atualizado em: AAAA-MM-DD

## Quem e o quê
- Nicho / público: …
- Formato: série "<nome>" (frase: "Dia N de 30 ideias pra …") | avulsos
- Conteúdo: Motor A (ferramentas/tutorial) | Motor B (autoridade)
- Plataformas: Reels · TikTok · Shorts

## Voz
- Tratamento: tu | você | mistura
- Frase de follow fixa: "…"
- CTA padrão: comentário-ímã "Comenta aqui embaixo PALAVRA que eu te mando o link pelo direct."
- Final: (soquinho na tela)
- Nunca falar: …

## Gravação
- Como grava: 1 take longo pausando entre frases (regrava a frase quando erra)
- Câmera: iPhone HDR, vertical · cenário: cortina clara · topo da cabeça ~ y 560–600

## Estética
- Mundo: cores da ferramenta de cada vídeo | identidade fixa (cores …, fontes …)
- Motion: muito · telas cheias alternando com o rosto · palavra do CTA gigante em tela cheia · telas reais da ferramenta
- Mascote: gato 2D no "pulo do gato" (sim/não)
- Transições: dissolve suave com desfoque · cortes de rosto: desfoque
- Legendas: minimalista, branco pintando na cor do vídeo, até 3 palavras

## Som e rosto
- Efeitos: sutis · clique nos cortes: não
- Música: biblioteca "upbeat" | arquivo próprio … · volume 7,5 %
- Rosto: brilho automático pela pele

## Entrega e regras
- Entrega: pasta final/ (+ Drive, se pedir)
- Sempre mostrar preview antes de entregar.
- Regras pessoais: nunca cortar fala minha sem perguntar; …

```json
{
  "formato": {"largura": 1080, "altura": 1920, "fps": 30},
  "rosto": {"brilho": "auto", "alvo_pele": 0.58, "punch_in": 1.08, "alternar_zoom": true, "saturacao": 1.06, "contraste": 1.04},
  "legendas": {"ativas": true, "fonte": "Inter", "peso": 800, "tamanho": 56, "max_palavras": 3, "max_letras": 17,
               "cor_base": "#ffffff", "cor_destaque": "#34d399", "y": 1525, "caixa_alta": false, "correcoes": {}},
  "cortes": {"juntar_pausa_s": 0.35, "folga_inicio_s": 0.10, "folga_fim_s": 0.14},
  "transicoes": {"tela_cheia": "dissolve", "corte_rosto": "desfoque"},
  "som": {"voz_lufs": -14, "musica": "editonny:upbeat", "musica_volume": 0.075, "musica_inicio_s": "auto", "efeitos": "sutis", "clique_nos_cortes": false},
  "final": {"soco": true, "preto_s": 0.4}
}
```
```

## O que cada chave faz
| chave | valores | efeito |
|---|---|---|
| `rosto.brilho` | `"auto"` · número (ex. `0.62`) · `"off"` | auto = mediana da pele no `alvo_pele`; número = alvo fixo; off = sem ajuste |
| `rosto.alvo_pele` | 0.50–0.66 (padrão 0.58) | "mais claro" = +0.04, "mais escuro" = −0.04 |
| `rosto.contraste` / `saturacao` | 1.00–1.10 / 1.00–1.15 (padrão 1.04 / 1.06) | "mais vivo" sobe um pouco; "mais natural" desce |
| `rosto.punch_in` / `alternar_zoom` | 1.0–1.12 / true-false | zoom alternado entre frases (esconde o corte) |
| `legendas.*` | fonte (Inter, Montserrat, Figtree, Anton, Caveat ou um arquivo em film/assets/fonts), tamanho px, cores hex, y px | estilo da camada de legenda |
| `legendas.correcoes` | `{"cloud": "Claude", "barra founder board": "/founder-board"}` | grafias fixas da pessoa (nomes, marcas) |
| `transicoes.tela_cheia` | `dissolve` · `up` · `left` · `iris` | como as telas cheias entram e saem (motion) |
| `transicoes.corte_rosto` | `desfoque` · `zoom` · `nenhum` | corte entre duas frases com o rosto visível |
| `som.musica` | `""` · caminho · `"editonny:<clima>"` | trilha de fundo |
| `som.musica_inicio_s` | `"auto"` · segundos | onde a faixa (arquivo próprio) começa; `auto` pula a introdução calma |
| `som.efeitos` | `sutis` · `presentes` · `nenhum` | volume dos efeitos dos motions |
| `final.soco` | true/false | acha o soquinho e corta pro preto depois do impacto |
