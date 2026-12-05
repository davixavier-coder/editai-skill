"""Efeitos sonoros dos motions: os sons do editonny (visuals/library/effects, 102 efeitos CC0, créditos em CREDITS.md).

O motion marca M.mark(frame, 'sfx', '<id>') (ex.: 'pop-ui-3', 'swish-1', 'click-1', 'ding-3'); aqui cada som entra com o
impacto (anchorSeconds) exatamente nesse frame. Volume por família, medido pela janela de 100 ms mais alta, e pico
limitado. som.efeitos: 'sutis' (padrão, ~17 LU abaixo da voz) | 'presentes' (+5 dB) | 'nenhum'.
som.clique_nos_cortes: true = clique em cada corte de rosto (estilo do dia 8); false = swish baixinho.
-> edit/sfx.wav (48 kHz, estéreo, 24 bits)
"""
from __future__ import annotations
import json, subprocess, wave
import numpy as np
from .common import Project, EFFECTS, tool

SR = 48000
TARGET = {'swish': -33, 'whoosh': -34, 'title-swoosh': -30, 'pop-ui': -29, 'bubble-pop': -29, 'mouth-pop': -28, 'click': -31, 'typing': -33,
          'ding': -31, 'sparkle': -33, 'success': -31, 'soft-error': -31, 'notification': -31, 'cash-register': -30, 'cash-chaching': -30,
          'impact': -32, 'riser': -34, 'glitch': -33, 'timer': -32, 'clock': -32, 'pen': -32, 'pencil': -32, 'photo': -31, 'message': -31}


def main(p: Project):
    sc = p.cfg['som']; mode = sc['efeitos']
    J = p.j('edl.json'); fps = p.fps; N = int(J['total'] / fps * SR)
    mix = np.zeros((N, 2))
    if mode != 'nenhum':
        meta = json.loads((EFFECTS / 'effects.json').read_text(encoding='utf-8'))['effects']
        meta = meta if isinstance(meta, dict) else {x['id']: x for x in meta}
        boost = 5 if mode == 'presentes' else 0
        cache = {}
        def load(fid):
            m = meta[fid]
            raw = subprocess.run([tool('ffmpeg'), '-v', 'error', '-i', str(EFFECTS / m['file']), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout
            x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
            win = int(.1 * SR); e = np.convolve((x ** 2).mean(1), np.ones(win) / win, 'same')
            fam = fid.rsplit('-', 1)[0]
            g = 10 ** ((TARGET.get(fam, -31) + boost) / 20) / np.sqrt(e.max() + 1e-12)
            g = min(g, 10 ** ((-12 + boost) / 20) / (np.abs(x).max() + 1e-12))
            return x * g, float(m.get('anchorSeconds', 0))
        def put(fid, frame):
            if fid not in meta:
                print(f'aviso: efeito {fid} não existe (veja {EFFECTS / "effects.json"})'); return
            if fid not in cache: cache[fid] = load(fid)
            x, anchor = cache[fid]
            i = int(round((frame / fps - anchor) * SR))
            if i < 0: x = x[-i:]; i = 0
            j = min(N, i + len(x))
            if j > i: mix[i:j] += x[:j - i]
        marks = [(e['frame'], e['label']) for e in p.events() if e['type'] == 'sfx' and e['frame'] < J['black']]
        for f, fid in marks: put(fid, f)
        from .fx import face_cuts
        cuts = face_cuts(p)
        for c in cuts: put('click-2' if sc['clique_nos_cortes'] else 'swish-4', c - 1)
        print(f'{len(marks)} efeitos do motion + {len(cuts)} nos cortes de rosto ({mode})')
    pk = np.abs(mix).max()
    print('pico', round(20 * np.log10(pk + 1e-12), 1), 'dBFS')
    w = wave.open(str(p.edit / 'sfx.wav'), 'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 8388607).astype('<i4').view(np.uint8).reshape(-1, 4)[:, :3].tobytes()); w.close()
