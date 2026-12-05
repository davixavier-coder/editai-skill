# Perfil de produção — Ambrósio (@ambrosiomkt) · EXEMPLO

Exemplo real de perfil, da série "30 dias, 30 ideias pra economizar dinheiro usando IA". Serve de referência pra montar
o perfil de outra pessoa (não copie: cada um tem o seu jeito).

## Quem e o quê
- Nicho: ferramentas de IA e repositórios grátis que substituem ferramenta paga.
- Formato: série "30 dias, 30 ideias pra você economizar dinheiro usando IA" (1 repositório por dia; frase "Dia N de 30 ideias…").
- Conteúdo: Motor A (F1 tutorial). Gancho H2/H2b/H8 ("pode cancelar o teu X", "para de pagar por X").

## Voz
- Tratamento: mistura "tu" e "você", informal.
- CTA: "Comenta aqui embaixo PALAVRA que eu te mando o link pelo direct." + "Já me segue pra não perder o dia N+1."
- Final: (soquinho na tela).

## Gravação
- 1 take longo pausando entre as frases; regrava a frase inteira quando erra.
- iPhone 4K HEVC HDR (HLG), vertical, cortina clara atrás, topo da cabeça ~ y 540–600.

## Estética
- Cada vídeo no mundo da marca da ferramenta (cores, fonte e telas reais do README/app).
- Muito motion: flutuantes acima da cabeça (com a silhueta passando por cima) alternando com telas cheias.
- Palavra do CTA gigante em degradê, em tela cheia. Gato 2D no "pulo do gato" (e sentado no "Seguindo" no fim).
- Pouco glow. Transições: dissolve com desfoque. Cortes de rosto: desfoque suave.
- Legendas minimalistas: Inter 800, 56 px, até 3 palavras, branco pintando na cor do vídeo, entre o queixo e a interface.

## Som e rosto
- Efeitos sutis nos motions. Música própria a 7,5 % (máx. 8 %), a partir do segundo 15, corta no preto.
- Rosto: brilho automático pela pele (sem estourar).

## Regras pessoais
- Nunca cortar fala minha sem perguntar. Preview sempre antes de subir pro Drive. Qualidade inegociável.

```json
{
  "rosto": {"brilho": "auto", "alvo_pele": 0.58, "punch_in": 1.08, "alternar_zoom": true},
  "legendas": {"ativas": true, "fonte": "Inter", "peso": 800, "tamanho": 56, "max_palavras": 3, "cor_base": "#ffffff", "y": 1525,
               "correcoes": {"cloud": "Claude", "cloud code": "Claude Code"}},
  "transicoes": {"tela_cheia": "dissolve", "corte_rosto": "desfoque"},
  "som": {"musica": "C:/Users/<voce>/Downloads/minha-musica.mpeg", "musica_volume": 0.075, "musica_inicio_s": 15, "efeitos": "sutis", "clique_nos_cortes": false},
  "final": {"soco": true, "preto_s": 0.4}
}
```
