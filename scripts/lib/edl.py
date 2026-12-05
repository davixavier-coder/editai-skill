"""EDL a partir de edit/takes.json (+ edit/chunks.json).

Pedaços do mesmo take com pausa <= cortes.juntar_pausa_s viram 1 segmento (pausa natural); acima disso, corte.
Folga de início/fim pela energia (o whisper erra a 1ª palavra). Nunca corta palavra dentro de um trecho mantido.
Final no soquinho (final.soco): mede o brilho dos frames depois da última fala e acha
  cover  = 1º frame em que o punho já tapa boa parte da lente (o motion some aqui),
  impact = o frame de maior desvio logo depois (punho na lente),
  black  = impact + 2 frames (mostra o impacto e corta pro preto).
Saída: edit/edl.json {edl:[{take,in,out,gstart,frames,words:[{w,f,e}]}], black, total, punch:{cover,impact,black}}
"""
from __future__ import annotations
import numpy as np
from .common import Project, run, tool, die


def find_punch(src, speech_end: float, fps: int):
    """Tempos (s, do take) de cover/impact/black, ou None se não achar soco."""
    import subprocess
    t0 = max(0.0, speech_end - .5)
    out = subprocess.run([tool('ffmpeg'), '-v', 'error', '-ss', f'{t0:.3f}', '-i', str(src), '-t', '4', '-vf', f'fps={fps},scale=54:96,format=gray',
                          '-f', 'rawvideo', '-'], capture_output=True).stdout
    if not out:
        return None
    L = np.frombuffer(out, np.uint8).reshape(-1, 54 * 96).astype(np.float32).mean(1)
    base = float(np.median(L[:max(3, int(.5 * fps))]))
    dev = np.abs(L - base) / max(base, 1.0)
    big = np.flatnonzero(dev > .25)
    if len(big) == 0:
        return None
    c0 = int(big[0])
    win = range(c0, min(len(L), c0 + 10))
    imp = max(win, key=lambda k: dev[k])
    cover = next((k for k in range(c0 - 3, c0 + 1) if k >= 0 and dev[k] > .12), c0)
    return {'cover': t0 + cover / fps, 'impact': t0 + imp / fps, 'black': t0 + (imp + 2) / fps}


def main(p: Project, punch: str = 'auto'):
    C = p.j('chunks.json'); K = p.j('takes.json')
    cut = p.cfg['cortes']; fps = p.fps
    keys = {(k['take'], round(k['a'], 2)) for k in K['keep']}
    chunks = [c for c in C if (c['take'], round(c['a'], 2)) in keys]
    if not chunks:
        die('takes.json não tem nada em keep')
    groups = []
    for c in chunks:
        if groups and groups[-1][-1]['take'] == c['take'] and 0 <= c['a'] - groups[-1][-1]['b'] <= cut['juntar_pausa_s']:
            groups[-1].append(c)
        else:
            groups.append([c])
    src = {t.stem: t for t in p.takes()}
    pinfo = None
    last = groups[-1]
    if p.cfg['final']['soco'] and punch != 'none':
        if punch == 'auto':
            pinfo = find_punch(src[last[-1]['take']], last[-1]['b'], fps)
            if not pinfo:
                print('aviso: não achei o soquinho no fim do último take (o vídeo termina na última fala). Use --punch SEGUNDOS se houver.')
        else:
            t = float(punch); pinfo = {'cover': t - 2 / fps, 'impact': t, 'black': t + 2 / fps}
    edl, g = [], 0
    for gi, grp in enumerate(groups):
        tin = max(0.0, grp[0]['a'] - cut['folga_inicio_s'])
        tout = grp[-1]['b'] + cut['folga_fim_s']
        if gi == len(groups) - 1 and pinfo:
            tout = pinfo['black']
        fin = round(tin * fps) / fps; frames = round((tout - fin) * fps)
        ws = [w for c in grp for w in c['words']]
        words = [{'w': w['w'], 'f': g + max(0, round((w['s'] - fin) * fps)), 'e': g + round((w['e'] - fin) * fps)} for w in ws]
        edl.append({'take': grp[0]['take'], 'in': fin, 'out': fin + frames / fps, 'gstart': g, 'frames': frames, 'words': words})
        print(f"{grp[0]['take']:>12} in {fin:7.3f} out {fin + frames / fps:7.3f}  g {g:5d}-{g + frames:5d}  {' '.join(w['w'] for w in words)[:80]}")
        g += frames
    black_frames = round(p.cfg['final']['preto_s'] * fps) if pinfo else 0
    data = {'edl': edl, 'black': g, 'total': g + black_frames, 'fps': fps}
    if pinfo:
        seg = edl[-1]
        data['punch'] = {k: seg['gstart'] + round((v - seg['in']) * fps) for k, v in pinfo.items()}
        data['punch']['black'] = g
        print(f"soquinho: motion some em {data['punch']['cover']}, impacto {data['punch']['impact']}, preto {g}")
    p.save('edl.json', data)
    print(f"total {data['total']} frames = {data['total'] / fps:.2f} s -> {p.edit / 'edl.json'}")
