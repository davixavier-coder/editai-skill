"""Silhueta da pessoa por cima do motion nas cenas FLUTUANTES (o elemento passa atrás da cabeça).

Modelo: MediaPipe Selfie Multiclass 256x256 (Google, Apache-2.0), já incluso no editonny, rodando pelo segmentador dele
(OnnxSegmenter, em blocos). Aqui: suavização no tempo (média exponencial) reiniciada a cada corte, borda macia,
e zero nas telas cheias (eventos 'full' do motion). face_fx.mp4 -> matte.mkv (cinza, FFV1 sem perda).
"""
from __future__ import annotations
import subprocess, sys, time
import numpy as np
from .common import Project, tool, ENGINE


def main(p: Project):
    import cv2
    sys.path.insert(0, str(ENGINE / 'helpers'))
    import matte as em                      # editonny/engine/helpers/matte.py
    seg = em.OnnxSegmenter()
    J = p.j('edl.json'); W, H, fps = p.W, p.H, p.fps
    N = J['black']
    full = p.full_windows()
    cuts = {e['gstart'] for e in J['edl']} | {b for a, b in full}
    inside = lambda n: any(a <= n < b for a, b in full)
    work = (W // 2, H // 2)
    ff = tool('ffmpeg')
    src = p.edit / ('face_fx.mp4' if (p.edit / 'face_fx.mp4').is_file() else 'face_track.mp4')
    dec = subprocess.Popen([ff, '-v', 'error', '-i', str(src), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen([ff, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                            '-c:v', 'ffv1', str(p.edit / 'matte.mkv')], stdin=subprocess.PIPE)
    prev = None; t0 = time.time(); zero = bytes(W * H)
    for n in range(N):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            print('fim antecipado do vídeo em', n); break
        if n in cuts:
            prev = None
        if inside(n):
            enc.stdin.write(zero); prev = None; continue
        prob = seg.person_prob(np.frombuffer(buf, np.uint8).reshape(H, W, 3), work)
        prev = prob if prev is None else prev * .35 + prob * .65
        a = np.clip((prev - .30) / .40, 0, 1)
        a = cv2.resize(cv2.GaussianBlur(a, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_LINEAR)
        enc.stdin.write((a * 255 + .5).astype(np.uint8).tobytes())
        if n % 150 == 0:
            print(f'silhueta {n}/{N}  {n / max(1e-3, time.time() - t0):.1f} fps', flush=True)
    enc.stdin.close(); enc.wait(); dec.kill()
    print(f'silhueta pronta ({len(full)} telas cheias sem silhueta) em {time.time() - t0:.0f} s')
