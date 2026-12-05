<p align="center">
  <img src="docs/banner.svg" alt="ambrosio-edit-viral: do roteiro ao Reels pronto, no teu jeito" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Claude%20Code-skill-934eef?labelColor=141413" alt="Claude Code">
  <img src="https://img.shields.io/badge/Codex-skill-5b8cff?labelColor=141413" alt="Codex">
  <img src="https://img.shields.io/badge/Windows%20%7C%20Mac-funciona-34d399?labelColor=141413" alt="Windows e Mac">
  <img src="https://img.shields.io/badge/vers%C3%A3o-1.0.1-ffffff?labelColor=141413" alt="versão 1.0.0">
</p>

<p align="center"><b>O método do Ambrósio (@ambrosiomkt) dentro do teu Claude Code ou Codex.</b><br>
Tu grava. Ele escreve o roteiro, corta os takes, acerta o teu rosto, legenda, anima, põe som e entrega o Reels pronto.</p>

---

## 🎬 O que sai do outro lado

<p align="center"><img src="docs/vitrine-dia9.jpg" alt="Frames de um Reels editado pela skill: gancho, série, tela real do app, pulo do gato, palavra do CTA e follow com soquinho" width="100%"></p>
<p align="center"><sub>Frames reais de um Reels da série "30 dias, 30 ideias" (Dia 9), editado com este método.</sub></p>

## ⚡ O que ela faz

| | |
|---|---|
| 🧠 **Te conhece primeiro** | Na primeira vez faz uma entrevista curta (formato, estética, legenda, som, final) e **salva o teu jeito de produzir**, se tu quiser. Série ou vídeo avulso, qualquer nicho: nada é engessado. |
| ✍️ **Roteiro viral** | Gancho forte, passo a passo, "pulo do gato" e CTA com palavra-chave, com os **fatos checados na fonte** (estrelas, licença, recursos reais). Termina no `(soquinho na tela)`. |
| 🎥 **Guia de gravação** | Grava um take só, pausando entre as frases. Errou? Fala a frase de novo. A edição fica com a última versão completa. |
| ✂️ **Takes no automático** | Transcreve cada trecho, tira as frases cortadas no meio e as regravadas e **te mostra a lista antes**. Nunca corta palavra tua sozinha. |
| 💡 **Brilho automático do rosto** | Mede a tua pele e deixa ela natural, sem estourar, **igual em todo vídeo**. Converte o HDR do iPhone. |
| 💬 **Legenda palavra por palavra** | Minimalista, até 3 palavras, a palavra falada se pintando na cor do vídeo, longe da tua boca. |
| ✨ **Motion graphics** | No mundo da marca que tu tá mostrando: telas reais do app, números reais, a palavra do CTA gigante em tela cheia, elementos passando **atrás da tua cabeça** e o gatinho do pulo do gato (opcional). |
| 🔊 **Som e transições** | Dissolve suave, efeitos sonoros discretos (102 sons livres) e música baixinha (sua ou da biblioteca livre). |
| 👊 **Final no soquinho** | Acha o soco na lente e corta pro preto logo depois do impacto. |

## 🧭 Como funciona

```mermaid
flowchart LR
    A["🧠 Entrevista<br/>(1ª vez)"] --> B["💾 Teu perfil<br/>global + projeto"]
    B --> C["✍️ Roteiro<br/>fatos checados"]
    C --> D["🎥 Tu grava<br/>1 take, pausando"]
    D --> E["✂️ Takes + brilho<br/>+ soquinho"]
    E --> F["✨ Motion + legenda<br/>+ som"]
    F --> G["👀 Preview<br/>tu aprova"]
    G --> H["📦 Reels pronto"]
```

## 💡 Brilho que se ajusta sozinho

<p align="center"><img src="docs/brilho-antes-depois.jpg" alt="Antes: vídeo cru do celular com a pele quase estourada. Depois: brilho automático com a pele natural." width="70%"></p>

Ela acha o teu rosto, mede a pele e leva sempre pro mesmo ponto: natural, sem estourar e sem apagar. Achou claro ou escuro? É só pedir "rosto mais claro" e ela pergunta se salva no teu perfil.

## 🚀 Instalar em 3 passos

**1.** Descompacte o ZIP em qualquer pasta.

**2.** Abra o **Claude Code** ou o **Codex** nessa pasta e peça:

```text
Instala a skill ambrosio-edit-viral rodando "python install.py" e me diz se ficou tudo pronto.
```

<sub>Ou rode tu mesmo no terminal: <code>python install.py</code>. Ele confere o que falta e te diz como instalar.</sub>

**3.** Abra uma **conversa nova** e chame `/ambrosio-edit-viral` (Claude Code) ou `$ambrosio-edit-viral` (Codex).

## 💬 Primeiros pedidos

```text
Faz meu perfil de produção.
```
```text
Faz um roteiro sobre https://github.com/usuario/repositorio
```
```text
Subi os vídeos em C:\videos\meu-video\brutos, pode editar.
```
```text
Rosto mais claro · legenda maior · sem música · troca a transição pra corte seco
```

<details>
<summary><b>📋 Requisitos</b></summary>

| | Windows | Mac |
|---|---|---|
| Python 3.9+ | python.org ou `winget install Python.Python.3.12` | já vem / `brew install python` |
| uv | `pip install uv` | `brew install uv` |
| ffmpeg "full" | `winget install Gyan.FFmpeg` | `brew install ffmpeg` |
| Node.js 22+ | `winget install OpenJS.NodeJS.LTS` | `brew install node` |
| Google Chrome | chrome.google.com | chrome.google.com |
| Espaço | ~5 GB (pacote + ambiente + modelo) | igual |

Recomendado: 16 GB de RAM (funciona com 8 GB, mais devagar). **Não precisa de placa de vídeo.**

**Versão leve do ZIP (~70 MB):** vem sem as músicas e sem os vídeos/objetos 3D das cenas prontas do editonny. A música baixa sozinha na primeira vez que for usada. Pra ter tudo offline, rode `python install.py --midia-completa` (baixa ~450 MB).

Precisa de internet na instalação: o instalador baixa o ambiente Python, o modelo de transcrição e o GSAP (biblioteca de animação, licença própria da GreenSock, baixada do npm oficial e não distribuída neste pacote).
</details>

<details>
<summary><b>❓ Perguntas frequentes</b></summary>

- **Preciso fazer série de 30 dias?** Não. Na entrevista tu escolhe: série, vídeos avulsos ou os dois.
- **E se eu não quiser o gatinho, a legenda ou a música?** Tudo é opção do teu perfil: liga, desliga e muda quando quiser.
- **Funciona com Android ou webcam?** Sim. Grave na vertical. O HDR do iPhone é convertido sozinho.
- **Meu fundo é escuro.** Diz isso na entrevista: o motion que flutua acima da cabeça fica claro.
- **Quanto demora?** Depende do computador. O processamento do rosto e o render são as partes mais longas (dezenas de minutos num notebook). Roda tudo no teu PC, sem pagar API.
- **Ela posta por mim?** Não. Ela sempre te mostra o preview, e subir ou postar só com o teu "pode".
- **Posso usar clone de rosto/voz de outra pessoa?** Só com autorização dela. O método trata rosto e voz só da própria pessoa.
</details>

<details>
<summary><b>🗂️ Onde fica cada coisa</b></summary>

- **O pacote:** `~/.local/share/ambrosio-edit-viral` (o Claude Code e o Codex apontam pra lá).
- **O teu perfil:** `~/.ambrosio-edit-viral/perfil.md`. O de uma série/projeto: `<pasta>/.ambrosio/perfil.md`.
- **Cada vídeo:** uma pasta com `brutos/` (teus vídeos), `edit/`, `film/` (o motion) e `final/` (o Reels pronto).
- **Dentro do pacote:**
  - `SKILL.md` + `metodo/`: o método (entrevista, roteiro, gravação, edição, motion, regras de ouro);
  - `scripts/aev.py`: os comandos de edição;
  - `motion/`: motion;
  - `editonny/`: engine, sons e músicas.
</details>

## 🙌 Créditos

Método, roteiro e scripts de edição: **Ambrósio ([@ambrosiomkt](https://instagram.com/ambrosiomkt))**.

Construído sobre dois projetos abertos incríveis:
- **[motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing)**, de Tejas Makwana (Apache-2.0): o runtime e a régua de qualidade do motion.
- **[editonny](https://github.com/soumatheusgomes/editonny)**, de Matheus Gomes (MIT): o engine local, os sons e as músicas livres.

Licenças, modificações e componentes de terceiros: [`NOTICE.md`](NOTICE.md) · Licença do método: [`LICENSE.md`](LICENSE.md).
