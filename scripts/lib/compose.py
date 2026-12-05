"""Composição final: rosto (face_fx) + motion com alfa + silhueta por cima nas flutuantes + legendas (alfa) + preto no soco.

Camadas opcionais: film/out/motion_alpha.mov, edit/matte.mkv, film/out/captions_alpha.mov (usa as que existirem).
Música (som.musica): "" (sem) | caminho de arquivo | "editonny:<clima>" (calm, chill-beat, emotional, groove, hiphop, upbeat)
| "editonny:<id da faixa>" (biblioteca CC0 do editonny). Volume som.musica_volume (padrão 7,5 %), entra no segundo
som.musica_inicio_s ("auto" = onde a faixa ganha energia; ou o fillAtSeconds da faixa do editonny), corta seco no preto. Voz + música + efeitos -> limitador.
-> final/<nome>.mp4 (x264 CRF 12, AAC 320k, bt709)
"""
from __future__ import annotations
import json
from pathlib import Path
from .common import Project, MUSIC, EDITONNY_SHA, run, tool, die


def pick_music(p: Project) -> tuple[Path | None, float]:
    m = (p.cfg['som'].get('musica') or '').strip()
    if not m:
        return None, 0
    if m.startswith('editonny:'):
        key = m.split(':', 1)[1]
        cat = json.loads((MUSIC / 'catalog.json').read_text(encoding='utf-8'))['tracks']
        tr = next((t for t in cat if t['id'] == key), None) or next((t for t in cat if t['mood'] == key), None)
        if not tr:
            die(f'música {m} não existe. Climas: {sorted({t["mood"] for t in cat})}')
        f = MUSIC / tr['file']
        if not f.is_file():                     # versão leve: a faixa baixa do repositório do editonny (CC0) na primeira vez
            import urllib.request
            url = f"https://raw.githubusercontent.com/soumatheusgomes/editonny/{EDITONNY_SHA}/skills/editonny/visuals/library/music/{tr['file']}"
            print(f"baixando a faixa {tr['title']} (CC0) …", flush=True)
            f.parent.mkdir(parents=True, exist_ok=True)
            try:
                f.write_bytes(urllib.request.urlopen(url, timeout=120).read())
            except Exception as e:  # noqa: BLE001
                die(f'não consegui baixar a música ({e}). Confira a internet ou use um arquivo seu em som.musica.')
        return f, float(tr.get('fillAtSeconds', 0))
    f = Path(m).expanduser()
    if not f.is_file():
        die(f'arquivo de música não encontrado: {f}')
    ini = p.cfg['som'].get('musica_inicio_s', 'auto')
    return f, (energy_start(f) if ini == 'auto' else float(ini))


def energy_start(f: Path, need_s: float = 60.0) -> float:
    """Segundo em que a faixa sai da introdução calma: primeira janela de 2 s cuja energia chega a 3 dB do nível
    típico das partes cheias (percentil 75). Garante que sobram need_s depois dele; se não sobrar, volta pra 0."""
    import array, math, subprocess
    raw = subprocess.run([tool('ffmpeg'), '-v', 'error', '-i', str(f), '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True).stdout
    a = array.array('h', raw); win = 4000                                    # 0,5 s
    db = []
    for i in range(0, len(a) - win, win):
        s = sum(x * x for x in a[i:i + win]) / win
        db.append(10 * math.log10(s + 1e-9))
    if len(db) < 8:
        return 0.0
    ref = sorted(db)[int(len(db) * 0.75)]
    dur = len(db) * 0.5
    for i in range(len(db) - 3):
        if sum(db[i:i + 4]) / 4 >= ref - 3:
            t = i * 0.5
            return t if t + need_s <= dur else max(0.0, dur - need_s)
    return 0.0


def main(p: Project, out: str | None = None):
    J = p.j('edl.json'); fps = p.fps
    BLACK, TOTAL = J['black'], J['total']; VDUR, TDUR = BLACK / fps, TOTAL / fps
    name = out or (p.root.name + ' (final).mp4')
    dst = p.final / name; p.final.mkdir(parents=True, exist_ok=True)
    music, start = pick_music(p); vol = float(p.cfg['som']['musica_volume'])
    ins = ['-i', p.edit / 'voice_master.wav']; parts = ['[0:a]']; k = 1
    fc = ''
    if music:
        ins += ['-ss', f'{start:.3f}', '-i', music]
        fc += f"[{k}:a]aresample=48000,atrim=0:{VDUR:.4f},volume={vol},afade=t=out:st={VDUR - .04:.4f}:d=0.04[m];"; parts.append('[m]'); k += 1
    if (p.edit / 'sfx.wav').is_file():
        ins += ['-i', p.edit / 'sfx.wav']; fc += f'[{k}:a]aresample=48000,atrim=0:{VDUR:.4f}[s];'; parts.append('[s]'); k += 1
    fc += (f"{''.join(parts)}amix=inputs={len(parts)}:duration=first:normalize=0,alimiter=limit=0.84:attack=2:release=60:level=false,"
           f"apad=whole_dur={TDUR:.4f},atrim=0:{TDUR:.4f}[a]")
    run([tool('ffmpeg'), '-y', '-v', 'error', *ins, '-filter_complex', fc, '-map', '[a]', '-c:a', 'pcm_s24le', p.edit / 'mix_master.wav'])
    face = p.edit / ('face_fx.mp4' if (p.edit / 'face_fx.mp4').is_file() else 'face_track.mp4')
    motion, matte, caps = p.out / 'motion_alpha.mov', p.edit / 'matte.mkv', p.out / 'captions_alpha.mov'
    vin = ['-i', face]; n = 1
    pad = TOTAL - BLACK
    v = (f"[0:v]settb=1/{fps},setpts=N,scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int,format=gbrp,"
         f"tpad=stop={pad}:stop_mode=clone,split[f1][f2];")
    cur = '[f1]'
    if motion.is_file():
        vin += ['-i', motion]; v += f"[{n}:v]settb=1/{fps},setpts=N,format=gbrap[mo];{cur}[mo]overlay=format=gbrp:eof_action=pass[c1];"; cur = '[c1]'; n += 1
        if matte.is_file():
            vin += ['-i', matte]
            v += (f"[{n}:v]settb=1/{fps},setpts=N,format=gray,tpad=stop={pad}:stop_mode=add:color=black,format=gbrp[mt];"
                  f"{cur}[f2][mt]maskedmerge[c2];"); cur = '[c2]'; n += 1
        else:
            v += '[f2]nullsink;'
    else:
        v += '[f2]nullsink;'
    if caps.is_file():
        vin += ['-i', caps]; v += f"[{n}:v]settb=1/{fps},setpts=N,format=gbrap[cap];{cur}[cap]overlay=format=gbrp:eof_action=pass[c3];"; cur = '[c3]'; n += 1
    v += (f"{cur}drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='gte(n,{BLACK})',"
          f"scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p[v]")
    run([tool('ffmpeg'), '-y', '-v', 'error', *vin, '-i', p.edit / 'mix_master.wav', '-filter_complex', v, '-map', '[v]', '-map', f'{n}:a',
         '-frames:v', str(TOTAL), '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-profile:v', 'high', '-x264-params', 'aq-mode=3',
         '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
         '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', dst])
    ev = p.out / 'motion_alpha.mov.events.json'
    if ev.is_file():
        (dst.parent / (dst.name + '.events.json')).write_text(ev.read_text(encoding='utf-8'), encoding='utf-8')
    print(run([tool('ffprobe'), '-v', 'error', '-show_entries', 'format=duration,size:stream=codec_name,width,height,nb_frames', '-of', 'compact', dst]).stdout.strip())
    print(f'-> {dst}  (música: {music.name if music else "sem"})')
