"""Trilha do rosto + voz (método do Ambrósio).

1. HDR do celular (HLG/PQ) -> SDR bt709: libplacebo (Vulkan) > zscale+tonemap > nada (avisa).
2. BRILHO AUTOMÁTICO PELA PELE: detecta o rosto (YuNet, OpenCV Zoo, MIT) em frames dos trechos usados de cada arquivo,
   mede a mediana e o pico (p98) da luminância da pele e monta uma curva monótona: mediana da pele -> alvo
   (rosto.alvo_pele, padrão 0,58), sombras mudam menos, pico da pele <= 0,86 (sem estourar), branco suave.
   Mesmo alvo em todo vídeo = o rosto fica igual de um dia pro outro, com qualquer luz.
3. Corte 1080x1920 (cobre), zoom alternado entre segmentos (rosto.punch_in) centrado na linha dos olhos detectada.
4. Voz: micro-fades + loudnorm em 2 passes até som.voz_lufs (padrão -14 LUFS).
Saídas: edit/face_track.mp4, edit/voice_master.wav, edit/exposure.json, edit/check/brilho_*.jpg (antes/depois).
"""
from __future__ import annotations
import json, math, os, subprocess
import numpy as np
from .common import Project, run, tool, die, MODELS, HOME_DIR, video_info, caps

TM_PLACEBO = "libplacebo=w={w}:h={h}:downscaler=ewa_lanczos:tonemapping=bt.2390:colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv:format=yuv420p"
TM_ZSCALE = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale={w}:{h}:flags=lanczos"
SDR = "scale={w}:{h}:flags=lanczos,format=yuv420p"


def tonemap_chain(info: dict, w: int, h: int) -> tuple[list, str]:
    if not info['hdr']:
        return [], SDR.format(w=w, h=h)
    c = caps()
    if c['placebo']:
        return ['-init_hw_device', 'vulkan'], TM_PLACEBO.format(w=w, h=h)
    if c['zscale']:
        return [], TM_ZSCALE.format(w=w, h=h)
    print('aviso: ffmpeg sem libplacebo/zscale: o HDR vai ficar lavado. Instale um ffmpeg completo (doctor).')
    return [], SDR.format(w=w, h=h)


def _detector(w, h):
    import cv2
    buf = np.frombuffer((MODELS / 'face_detection_yunet_2023mar.onnx').read_bytes(), np.uint8)   # bytes: caminho com acento quebra o OpenCV
    return cv2.FaceDetectorYN.create('onnx', buf, np.zeros(0, np.uint8), (w, h), 0.7)


def grab(src, t: float, info: dict, w=540, h=960) -> np.ndarray | None:
    pre, vf = tonemap_chain(info, w * 2, h * 2)
    out = subprocess.run([tool('ffmpeg'), '-v', 'error', *pre, '-ss', f'{t:.3f}', '-i', str(src), '-frames:v', '1',
                          '-vf', f'{vf},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=rgb24', '-f', 'rawvideo', '-'],
                         capture_output=True).stdout
    return np.frombuffer(out, np.uint8).reshape(h, w, 3) if len(out) == w * h * 3 else None


def skin_stats(img: np.ndarray, det) -> dict | None:
    import cv2
    _, f = det.detect(cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    if f is None or len(f) == 0:
        return None
    x, y, w, h = [int(v) for v in f[0][:4]]
    eye_y = float((f[0][5] + f[0][7]) / 2)
    core = img[max(0, y + h // 4):y + h * 3 // 4, max(0, x + w // 4):x + w * 3 // 4].astype(np.float32) / 255
    if core.size == 0:
        return None
    Y = core.reshape(-1, 3) @ np.array([.2126, .7152, .0722], np.float32)
    return {'med': float(np.median(Y)), 'hi': float(np.percentile(Y, 98)), 'eye_y': eye_y / img.shape[0]}


def _pchip(xs, ys, x):
    """Interpolação cúbica monótona (Fritsch-Carlson): a curva nunca volta pra trás nem passa do ponto."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    h = np.diff(xs); d = np.diff(ys) / h
    m = np.zeros_like(ys); m[0], m[-1] = d[0], d[-1]
    for k in range(1, len(xs) - 1):
        m[k] = 0 if d[k - 1] * d[k] <= 0 else (3 * (h[k - 1] + h[k])) / ((2 * h[k] + h[k - 1]) / d[k - 1] + (h[k] + 2 * h[k - 1]) / d[k])
    k = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    t = (x - xs[k]) / h[k]
    h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
    return h00 * ys[k] + h10 * h[k] * m[k] + h01 * ys[k + 1] + h11 * h[k] * m[k + 1]


def curve(med: float, hi: float, target: float, hi_max=.86) -> tuple[float, str]:
    """Curva da pele: mediana -> alvo; sombras mudam menos (r^0.5); pico da pele <= hi_max; branco suave. -> (r, pontos)"""
    med = min(max(med, .08), .94); hi = min(max(hi, med + .02), .99)
    r = target / med
    sx, sy = .5 * med, .5 * med * r ** .5
    hy = min(hi_max, target + (hi - med) * min(1.6, max(.4, r)))
    wy = min(.97, max(hy + .02, hy + (1 - hi) * 1.5))
    xs, ys = [0, sx, med, hi, 1], [0, sy, target, hy, wy]
    grid = np.linspace(0, 1, 17)
    pts = ' '.join(f'{x:.4f}/{min(1.0, max(0.0, y)):.4f}' for x, y in zip(grid, _pchip(xs, ys, grid)))
    return r, pts


def measure(p: Project, edl: list) -> dict:
    """Mede a pele por arquivo de origem nos trechos usados. -> {take: {med, hi, eye_y, g, pts}}"""
    target = float(p.cfg['rosto']['alvo_pele'])
    det = _detector(540, 960)
    srcs = {t.stem: t for t in p.takes()}
    res = {}
    for take in dict.fromkeys(e['take'] for e in edl):
        info = video_info(srcs[take])
        spans = [(e['in'], e['out']) for e in edl if e['take'] == take]
        times = []
        for a, b in spans:
            times += [a + (b - a) * q for q in (.3, .7)]
        times = times[:: max(1, len(times) // 8)][:8]
        st = [s for s in (skin_stats(im, det) for im in (grab(srcs[take], t, info) for t in times) if im is not None) if s]
        if not st:
            print(f'aviso: não achei rosto em {take}; uso o centro do quadro')
            med, hi, eye = .6, .85, 1000 / 1920
        else:
            med = float(np.median([s['med'] for s in st])); hi = float(np.median([s['hi'] for s in st])); eye = float(np.median([s['eye_y'] for s in st]))
        mode = p.cfg['rosto']['brilho']
        if mode == 'off':
            g, pts = 1.0, '0/0 1/1'
        else:
            tgt = target if mode == 'auto' else float(mode)
            g, pts = curve(med, hi, tgt)
        res[take] = {'med': round(med, 3), 'hi': round(hi, 3), 'eye_y': round(eye, 4), 'g': round(g, 3), 'pts': pts, 'hdr': info['hdr']}
        print(f'{take}: pele {med:.3f} (pico {hi:.3f}) -> alvo {med * g:.3f} (x{g:.2f}) {"[HDR]" if info["hdr"] else ""}')
    p.save('exposure.json', res)
    return res


def preview(p: Project, edl: list, exp: dict):
    """Antes/depois do brilho, 1 por arquivo: edit/check/brilho_<take>.jpg"""
    srcs = {t.stem: t for t in p.takes()}
    from PIL import Image
    for take, x in exp.items():
        seg = next(e for e in edl if e['take'] == take)
        info = video_info(srcs[take])
        a = grab(srcs[take], (seg['in'] + seg['out']) / 2, info)
        if a is None:
            continue
        lut = np.interp(np.arange(256) / 255, *zip(*[(float(u), float(v)) for u, v in (q.split('/') for q in x['pts'].split())]))
        b = np.clip(lut[a] * 255 + .5, 0, 255).astype(np.uint8)
        im = Image.new('RGB', (1080, 960)); im.paste(Image.fromarray(a), (0, 0)); im.paste(Image.fromarray(b), (540, 0))
        im.save(p.check / f'brilho_{take}.jpg', quality=88)


def main(p: Project):
    J = p.j('edl.json'); E = J['edl']; fps = p.fps; W, H = p.W, p.H
    rc = p.cfg['rosto']
    exp = measure(p, E)
    preview(p, E, exp)
    srcs = {t.stem: t for t in p.takes()}
    seg = p.edit / 'seg'; seg.mkdir(exist_ok=True)
    faces, wavs = [], []
    for i, e in enumerate(E):
        src = srcs[e['take']]; info = video_info(src); x = exp[e['take']]
        zoom = float(rc['punch_in']) if (rc['alternar_zoom'] and i % 2) else 1.0
        w, h = round(W * zoom / 2) * 2, round(H * zoom / 2) * 2
        eye = x['eye_y'] * H
        cx, cy = (w - W) // 2, int(max(0, min(h - H, round(eye * zoom) - eye)))
        pre, tm = tonemap_chain(info, w, h)
        vf = f"{tm},curves=all='{x['pts']}',eq=contrast={rc.get('contraste', 1.0)}:saturation={rc['saturacao']},crop={W}:{H}:{cx}:{cy},fps={fps},setsar=1"
        out = seg / f'face_{i:03d}.mp4'
        run([tool('ffmpeg'), '-nostdin', '-y', '-v', 'error', *pre, '-ss', f"{e['in']:.4f}", '-i', src, '-t', f"{e['frames'] / fps:.4f}",
             '-frames:v', str(e['frames']), '-vf', vf, '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '8', '-pix_fmt', 'yuv420p',
             '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out])
        n = run([tool('ffprobe'), '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out]).stdout.strip()
        if n != str(e['frames']):          # 1 frame a menos no fim do arquivo: repete o último
            fix = seg / f'face_{i:03d}_fix.mp4'
            run([tool('ffmpeg'), '-nostdin', '-y', '-v', 'error', '-i', out, '-vf', f"tpad=stop_mode=clone:stop={e['frames']},trim=end_frame={e['frames']}",
                 '-c:v', 'libx264', '-preset', 'slow', '-crf', '8', '-pix_fmt', 'yuv420p', fix]); os.replace(fix, out)
        dur = e['frames'] / fps
        wav = seg / f'aud_{i:03d}.wav'
        run([tool('ffmpeg'), '-nostdin', '-y', '-v', 'error', '-ss', f"{e['in']:.4f}", '-i', src, '-t', f'{dur:.4f}', '-vn',
             '-af', f'afade=t=in:d=0.012,afade=t=out:st={max(0, dur - .03):.4f}:d=0.03', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le', wav])
        faces.append(out); wavs.append(wav)
        print(f"{e['take']} seg {i}: zoom {zoom} frames {e['frames']}", flush=True)
    (seg / 'face.txt').write_text(''.join(f"file '{f.name}'\n" for f in faces))
    (seg / 'aud.txt').write_text(''.join(f"file '{f.name}'\n" for f in wavs))
    run([tool('ffmpeg'), '-nostdin', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', seg / 'face.txt', '-c', 'copy', p.edit / 'face_track.mp4'])
    vdur = J['black'] / fps
    run([tool('ffmpeg'), '-nostdin', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', seg / 'aud.txt', '-af',
         f'apad=whole_dur={vdur:.4f},atrim=0:{vdur:.4f}', '-c:a', 'pcm_s24le', p.edit / 'voice_raw.wav'])
    L = p.cfg['som']['voz_lufs']
    r = subprocess.run([tool('ffmpeg'), '-nostdin', '-hide_banner', '-i', str(p.edit / 'voice_raw.wav'), '-af',
                        f'highpass=f=70,loudnorm=I={L}:TP=-1.0:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
    af = (f"highpass=f=70,loudnorm=I={L}:TP=-1.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    run([tool('ffmpeg'), '-nostdin', '-y', '-v', 'error', '-i', p.edit / 'voice_raw.wav', '-af', af, '-c:a', 'pcm_s24le', p.edit / 'voice_master.wav'])
    print(f"voz {m['input_i']} -> {L} LUFS · rosto {p.edit / 'face_track.mp4'} · antes/depois em {p.check}")
