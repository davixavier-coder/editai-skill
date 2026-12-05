"""Vídeo longo -> um Reel (método do Ambrósio, `metodo/cortes.md`).

Recorta [de, ate] de um vídeo longo (live, podcast, aula) e cria um projeto novo com o trecho em brutos/, pronto pro
pipeline normal de edição. Vídeo deitado (16:9) vira 1080x1920 seguindo o rosto: o YuNet acha o rosto 2x por segundo, a
posição é suavizada e a "câmera" só anda quando o rosto sai de uma zona morta no meio (parece operada, não tremida).
HDR vira SDR bt709 aqui mesmo (o resto do pipeline recebe um arquivo comum). Intermediário quase sem perda (x264 CRF 8).
Saída: <destino>/<nome>/brutos/<nome>.mov + <destino>/<nome>/edit/corte.json (de onde veio).
"""
from __future__ import annotations
import json, subprocess
import numpy as np
from pathlib import Path
from .common import Project, run, tool, die, video_info
from .face import tonemap_chain, _detector

OUT_W, OUT_H = 1080, 1920
SAMPLE_HZ = 2          # detecções por segundo
DEAD = 0.07            # zona morta: a câmera só anda se o rosto se afastar mais que isso (fração da largura do quadro)
MOVE_S = 0.6           # duração de cada movimento da câmera


def _face_track(src: Path, de: float, dur: float, info: dict, aw: int, ah: int) -> list[float | None]:
    """Centro x do maior rosto (0..1 da largura) em cada amostra; None quando não acha."""
    w = 640; h = int(round(w * ah / aw / 2) * 2)
    pre, vf = tonemap_chain(info, w, h)
    raw = subprocess.run([tool('ffmpeg'), '-v', 'error', *pre, '-ss', f'{de:.3f}', '-t', f'{dur:.3f}', '-i', str(src),
                          '-vf', f'{vf},fps={SAMPLE_HZ},format=bgr24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    det = _detector(w, h); xs = []
    for i in range(n):
        img = np.frombuffer(raw, np.uint8, w * h * 3, i * w * h * 3).reshape(h, w, 3)
        _, f = det.detect(img)
        if f is None or len(f) == 0:
            xs.append(None); continue
        # shortcut: maior rosto ganha; num podcast com 2 pessoas a câmera fica em quem está maior no quadro, não em quem fala
        b = max(f, key=lambda r: r[2] * r[3])
        xs.append(float((b[0] + b[2] / 2) / w))
    return xs


def camera_path(xs: list[float | None], half: float) -> list[float]:
    """Centro x da janela vertical (0..1) por amostra: segura o último rosto visto, mediana de 5, zona morta, limite das bordas."""
    held, last = [], None
    for x in xs:
        last = x if x is not None else last
        held.append(last)
    first = next((x for x in held if x is not None), 0.5)
    held = [first if x is None else x for x in held]
    med = [float(np.median(held[max(0, i - 2):i + 3])) for i in range(len(held))]
    cam, cur, goal, t_start, frm = [], med[0] if med else 0.5, None, 0, None
    step = int(MOVE_S * SAMPLE_HZ) or 1
    for i, m in enumerate(med):
        if goal is None and abs(m - cur) > DEAD:
            goal, frm, t_start = m, cur, i
        if goal is not None:
            k = min(1.0, (i - t_start + 1) / step)
            cur = frm + (goal - frm) * (0.5 - 0.5 * np.cos(np.pi * k))
            if k >= 1:
                goal = None
        cam.append(min(1 - half, max(half, cur)))
    return cam


def main(p: Project, de: float, ate: float, nome: str, destino: str | None = None, arquivo: str | None = None):
    vids = sorted(f for f in p.brutos.iterdir() if f.suffix.lower() in ('.mp4', '.mov', '.mkv', '.m4v', '.webm')) if p.brutos.is_dir() else []
    src = next((f for f in vids if f.name == arquivo), None) if arquivo else (vids[0] if len(vids) == 1 else None)
    if not src:
        die(f'escolha o vídeo com --arquivo (em {p.brutos}: {[f.name for f in vids]})')
    if not 0 <= de < ate:
        die('use --de e --ate em segundos, com de < ate')
    info = video_info(src)
    aw, ah = (info['h'], info['w']) if abs(info['rot']) in (90, 270) else (info['w'], info['h'])
    ate = min(ate, info['dur'] or ate); dur = ate - de
    dest = Path(destino).expanduser() if destino else p.root.parent
    q = Project(str(dest / nome)); q.ensure()
    out = q.brutos / f'{nome}.mov'                              # .mov: guarda o áudio PCM sem perda
    deitado = aw / ah > 0.7
    sh = OUT_H; sw = int(round(OUT_H * aw / ah / 2) * 2) if deitado else OUT_W
    pre, vf = tonemap_chain(info, sw, sh) if deitado else tonemap_chain(info, OUT_W, OUT_H)
    if not deitado:
        vf = vf.replace(f'scale={OUT_W}:{OUT_H}', f'scale={OUT_W}:{OUT_H}:force_original_aspect_ratio=increase,crop={OUT_W}:{OUT_H}')
    cam = []
    if deitado:
        xs = _face_track(src, de, dur, info, aw, ah)
        half = OUT_W / sw / 2
        cam = camera_path(xs, half)
        cmds = q.edit / 'corte_cmds.txt'
        lines = []
        for i in range(int(dur * 10) + 1):                       # 10 Hz, interpolado entre as amostras
            t = i / 10; j = t * SAMPLE_HZ; a = min(int(j), len(cam) - 1); b = min(a + 1, len(cam) - 1)
            c = cam[a] + (cam[b] - cam[a]) * (j - int(j)) if cam else 0.5
            lines.append(f'{t:.2f} crop x {int(round(c * sw - OUT_W / 2))};')
        cmds.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        x0 = lines[0].split(' x ')[1].rstrip(';')
        rel = cmds.relative_to(q.root).as_posix()                # caminho relativo: o filtro do ffmpeg quebra com "C:" e acento
        vf += f",sendcmd=f='{rel}',crop={OUT_W}:{OUT_H}:{x0}:0"
    run([tool('ffmpeg'), '-nostdin', '-y', '-v', 'error', *pre, '-ss', f'{de:.3f}', '-t', f'{dur:.3f}', '-i', src,
         '-vf', vf, '-r', f"{info['fps']:.3f}", '-c:v', 'libx264', '-crf', '8', '-preset', 'medium', '-pix_fmt', 'yuv420p',
         '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
         '-c:a', 'pcm_s16le', out], cwd=q.root)
    achou = sum(x is not None for x in xs) / len(xs) if deitado and xs else None
    (q.edit / 'corte.json').write_text(json.dumps({'origem': str(src), 'de': de, 'ate': ate, 'deitado': deitado,
                                                   'rosto_achado': achou}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'-> {out}  ({dur:.1f} s{", seguindo o rosto" if deitado else ""}'
          f'{f", rosto em {achou:.0%} das amostras" if achou is not None else ""})')
    if achou is not None and achou < 0.6:
        print('aviso: o rosto sumiu em boa parte do trecho; a câmera ficou parada nesses pontos. Confira o enquadramento.')
    return 0
