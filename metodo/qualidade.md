# Regras de ouro (aprendidas na série 30 dias)

Valem pra todo vídeo, salvo se o perfil da pessoa disser o contrário.

1. **Qualidade inegociável.** Nada de recompressão destrutiva: intermediários quase sem perda (x264 CRF 8, ProRes 4444,
   FFV1), final x264 CRF 12 + AAC 320k. Ao subir/entregar, confira que o arquivo chegou inteiro (mesmo tamanho em bytes).
2. **Preview antes de entregar ou publicar.** Sempre. Subir/postar/mandar mensagem só com o sim da pessoa.
3. **Nunca cortar fala da pessoa por conta própria.** Fica a última versão completa de cada frase; dentro dela, nenhuma
   palavra sai. Viu um erro (número, "dia 8" no lugar de 9)? Avise e deixe a pessoa escolher.
4. **O motion segue a fala gravada**, não o roteiro (a pessoa muda o texto na hora).
5. **Fatos só da fonte.** Números, recursos, licença e estrelas conferidos no repositório/site. Diga "segundo a empresa"
   quando a afirmação é dela. Ilustrativo é declarado no NOTE.md.
6. **Brilho do rosto automático**: natural, igual de um vídeo pro outro, nunca estourado nem apagado. Mostre o antes/depois.
7. **A palavra do CTA ganha cena própria em tela cheia** (padrão do método).
8. **Legenda nunca cobre a boca**: fica entre o queixo e a interface do Instagram; texto curto (até 3 palavras).
9. **Pouco glow** no motion; cartões legíveis; nada de chrome (contadores "01/05", labels de canto, barras de progresso).
10. **Música baixa** (7,5 %, máximo 8 %), entra no meio da faixa e corta seco no preto. Só música com direito de uso.
11. **Final no soquinho:** o preto entra logo DEPOIS do impacto (punho cobrindo a lente) e segura 0,4 s; o motion some
    quando o punho toma a tela.
12. **Cortes no movimento e transições suaves** do perfil; efeitos sonoros discretos que reforçam, não chamam atenção.
13. **Respeito à imagem:** clone, voz e rosto só da própria pessoa ou de quem autorizou. Nada de imitar marca/pessoa real.
14. **Sem cadastro/compra/credencial no lugar da pessoa.** Instalações e downloads explicados antes.
15. **Zona segura do Reels (1080×1920):** nada importante nos 210 px de cima, nos 310 px de baixo nem nos 84 px da
    direita na metade de baixo (botões de curtir/comentar). O `lint.mjs` avisa como Z1; título que cai ali, desça.
