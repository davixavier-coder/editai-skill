"""Transições nos cortes rosto -> rosto (as telas cheias já entram/saem pelo motion).

Os cortes vêm da EDL (início de cada segmento) e ficam de fora os que caem dentro de uma tela cheia (eventos 'full' do motion).
transicoes.corte_rosto: 'desfoque' (sobe no fim do take A e baixa no começo do B, zoom de 1-3 %) | 'zoom' (punch com
desfoque radial, mais energia) | 'nenhum'. face_track.mp4 -> face_fx.mp4 (bt709 fixo na ida e na volta).
"""
from __future__ import annotations
import shutil, subprocess, time
import numpy as np
from .common import Project, tool

STYLES = {
    'desfoque': ([(1.006, 2.0), (1.014, 5.0), (1.024, 9.0)], [(1.024, 9.0), (1.014, 5.5), (1.007, 3.0), (1.002, 1.2)], 'blur'),
    'zoom': ([(1.035, .02), (1.09, .05), (1.17, .09)], [(1.16, .08), (1.09, .045), (1.045, .02), (1.018, .008), (1.005, 0)], 'radial'),
}


def face_cuts(p: Project) -> list[int]:
    J = p.j('edl.json'); full = p.full_windows()
    cuts = [e['gstart'] for e in J['edl'][1:]]
    return [c for c in cuts if not any(a - 4 <= c <= b + 4 for a, b in full)]


def main(p: Project):
    import cv2
    style = p.cfg['transicoes']['corte_rosto']
    src, dst = p.edit / 'face_track.mp4', p.edit / 'face_fx.mp4'
    cuts = face_cuts(p)
    if style not in STYLES or not cuts:
        shutil.copyfile(src, dst); print(f'sem transição de rosto ({style}, {len(cuts)} cortes) -> cópia'); return
    A, B, kind = STYLES[style]
    FX = {}
    for c in cuts:
        for k, v in enumerate(A): FX[c - len(A) + k] = v
        for k, v in enumerate(B): FX[c + k] = v
    W, H = p.W, p.H; C = (W / 2, H * .52)
    def zoom(img, s):
        M = np.float32([[s, 0, C[0] * (1 - s)], [0, s, C[1] * (1 - s)]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    def apply(img, s, b):
        if kind == 'blur':
            out = zoom(img, s); return cv2.GaussianBlur(out, (0, 0), b) if b > 0 else out
        if b <= 0: return zoom(img, s)
        acc = np.zeros(img.shape, np.float32)
        for j in range(9): acc += zoom(img, s * (1 + b * j / 8)).astype(np.float32)
        return np.clip(acc / 9 + .5, 0, 255).astype(np.uint8)
    ff = tool('ffmpeg')
    dec = subprocess.Popen([ff, '-v', 'error', '-i', str(src), '-vf', 'scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int',
                            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen([ff, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(p.fps), '-i', '-',
                            '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int', '-c:v', 'libx264', '-preset', 'slow',
                            '-crf', '8', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(dst)],
                           stdin=subprocess.PIPE)
    n = 0; t0 = time.time()
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if n in FX:
            buf = apply(np.frombuffer(buf, np.uint8).reshape(H, W, 3), *FX[n]).tobytes()
        enc.stdin.write(buf); n += 1
    enc.stdin.close(); enc.wait()
    print(f'{style}: {len(cuts)} cortes de rosto {cuts} · {n} frames em {time.time() - t0:.0f} s -> {dst.name}')
