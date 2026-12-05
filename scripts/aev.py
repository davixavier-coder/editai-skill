#!/usr/bin/env python3
"""aev: comandos do ambrosio-edit-viral. Uso: python <PACOTE>/scripts/aev.py <comando> [projeto] [opções]

  doctor                         confere ffmpeg, node, uv, Chrome, engine, modelos e HDR; diz o que falta
  perfil [projeto]               mostra o perfil em vigor (padrões <- global <- projeto) e onde estão os arquivos
  init <projeto>                 cria a pasta do vídeo (brutos/, edit/, film/, final/) com o kit do motion
  probe <projeto>                lista os brutos: duração, resolução, HDR, fps
  transcribe <projeto>           transcreve por trecho de fala -> edit/chunks.json
  takes <projeto>                propõe o que fica e o que sai (refeitos e cortados no meio) -> edit/takes.json
  edl <projeto> [--punch auto|none|SEG]   monta a EDL (+ acha o soquinho) -> edit/edl.json
  timeline <projeto>             escreve film/timeline.js (palavras, segmentos, soco em frames) pro motion ler
  face <projeto>                 rosto (HDR->SDR, BRILHO AUTOMÁTICO pela pele, zoom alternado) + voz -> edit/face_track.mp4
  render <projeto> motion|captions [--from S --to S]   camada com alfa -> film/out/*.mov (Chrome)
  fx <projeto>                   transições nos cortes rosto->rosto -> edit/face_fx.mp4
  matte <projeto>                silhueta por cima do motion nas flutuantes -> edit/matte.mkv
  captions <projeto>             legendas palavra por palavra -> film/captions.html (depois: render ... captions)
  sfx <projeto>                  efeitos sonoros dos motions -> edit/sfx.wav
  compose <projeto> [--out NOME] vídeo final -> final/
  check <projeto>                look.py + lint.mjs + folha de frames do final
  corte <projeto> --de S --ate S --nome NOME [--destino PASTA] [--arquivo F]   trecho de vídeo longo -> projeto novo
                                 em 9:16 seguindo o rosto (metodo/cortes.md)
  continuidade <projeto> [--at 4.4,9.5]   cada cena nasce da anterior? nota por fronteira + ritmo (film/index.html)
Ordem de um vídeo: transcribe -> takes -> edl -> timeline -> face -> (motion: film/index.html) -> render motion -> fx -> matte
                   -> captions -> render captions -> sfx -> compose -> check
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
NEEDS_ENGINE = {'transcribe', 'edl', 'face', 'fx', 'matte', 'sfx', 'check', 'corte'}


def reexec_in_engine(cmd: str):
    """Comandos pesados rodam no ambiente Python do engine (uv), que tem numpy/opencv/onnxruntime/whisper."""
    if cmd not in NEEDS_ENGINE or os.environ.get('AEV_IN_ENGINE'):
        return
    try:
        import numpy, cv2, onnxruntime  # noqa: F401
        return
    except ImportError:
        pass
    uv = shutil.which('uv')
    eng = HERE.parent / 'editonny' / 'engine'
    if not uv:
        print('erro: uv não encontrado. Rode o instalador (install.py) ou: python aev.py doctor', file=sys.stderr); sys.exit(1)
    env = dict(os.environ, AEV_IN_ENGINE='1', PYTHONIOENCODING='utf-8', PYTHONUTF8='1')
    sys.exit(subprocess.call([uv, 'run', '--quiet', '--project', str(eng), 'python', str(Path(__file__).resolve()), *sys.argv[1:]], env=env))


def doctor():
    from lib.common import PKG, HOME_DIR, GLOBAL_PROFILE, MOTION, ENGINE, EFFECTS
    ok = True
    def line(good, name, detail=''):
        nonlocal ok
        ok &= bool(good)
        print(f"{'OK  ' if good else 'FALTA'} {name}{(' · ' + detail) if detail else ''}")
    for t in ('ffmpeg', 'ffprobe', 'node', 'npx', 'uv'):
        line(shutil.which(t), t, shutil.which(t) or 'instale (README.md, seção Requisitos)')
    if shutil.which('node'):
        v = subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip()
        major = int(v.lstrip('v').split('.')[0] or 0)
        line(major >= 22, 'Node >= 22', v)
    if shutil.which('ffmpeg'):
        filt = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout
        for f in ('libplacebo', 'zscale', 'tonemap', 'maskedmerge', 'loudnorm'):
            line(f' {f} ' in filt, f'ffmpeg filtro {f}', '' if f' {f} ' in filt else 'use um ffmpeg "full" (gyan.dev no Windows, brew install ffmpeg no Mac)')
        enc = subprocess.run(['ffmpeg', '-hide_banner', '-encoders'], capture_output=True, text=True).stdout
        line('prores_ks' in enc and 'libx264' in enc, 'ffmpeg encoders prores_ks + libx264')
    chrome = subprocess.run(['node', '-e', f"import('{(MOTION / 'scripts' / '_cdp.mjs').as_uri()}').then(m=>console.log(m.findChrome()))"],
                            capture_output=True, text=True) if shutil.which('node') else None
    line(chrome and chrome.returncode == 0, 'Chrome (render do motion)', (chrome.stdout.strip() if chrome and chrome.returncode == 0 else 'instale o Google Chrome'))
    from lib.common import ensure_gsap
    line(ensure_gsap(), 'GSAP (baixado do npm, licença GreenSock)')
    line((ENGINE / '.venv').is_dir(), 'ambiente Python do engine', str(ENGINE / '.venv') if (ENGINE / '.venv').is_dir() else 'rode: python install.py')
    line((ENGINE / 'assets' / 'models' / 'selfie_multiclass_256x256.onnx').is_file(), 'modelo da silhueta (MediaPipe, Apache-2.0)')
    line((ENGINE / 'assets' / 'models' / 'face_detection_yunet_2023mar.onnx').is_file(), 'modelo de rosto (YuNet, MIT)')
    line((EFFECTS / 'effects.json').is_file(), 'biblioteca de efeitos (CC0)')
    print(f"perfil global: {GLOBAL_PROFILE} {'(existe)' if GLOBAL_PROFILE.is_file() else '(ainda não criado: a skill faz a entrevista)'}")
    if shutil.which('ffmpeg'):
        from lib.common import caps
        c = caps(); print(f"HDR do celular: {'libplacebo/Vulkan' if c['placebo'] else ('zscale' if c['zscale'] else 'SEM conversão (HDR vai ficar lavado)')}")
    print('PRONTO' if ok else 'Falta coisa: resolva os itens FALTA (o instalador resolve a maioria).')
    return 0 if ok else 1


def perfil(project):
    from lib.common import config, GLOBAL_PROFILE, project_profile_path
    print('global :', GLOBAL_PROFILE, '(existe)' if GLOBAL_PROFILE.is_file() else '(não existe)')
    if project:
        pp = project_profile_path(Path(project).resolve()); print('projeto:', pp, '(existe)' if pp.is_file() else '(não existe)')
    print(json.dumps(config(Path(project).resolve() if project else None), ensure_ascii=False, indent=1))


def init(project):
    from lib.common import Project, TEMPLATES, MOTION, copytree, ensure_gsap
    ensure_gsap()
    p = Project(project); p.ensure()
    rt = p.film / 'runtime'
    if not rt.is_dir():
        copytree(MOTION / 'runtime', rt)
    for f in ('cat.js', 'starter.html'):
        src = TEMPLATES / 'film' / f
        dst = p.film / ('index.html' if f == 'starter.html' else f)
        if src.is_file() and not dst.exists():
            shutil.copyfile(src, dst)
    for f in ('roteiro.md',):
        if not (p.root / f).exists():
            (p.root / f).write_text('# Roteiro\n\n(cole aqui o roteiro final, 1 frase por linha numerada)\n', encoding='utf-8')
    print(f'projeto pronto em {p.root}\n  coloque os vídeos em {p.brutos}\n  motion em {p.film / "index.html"}')


def probe(project):
    from lib.common import Project, video_info
    p = Project(project)
    for t in p.takes():
        i = video_info(t)
        print(f"{t.name:>16}  {i['dur']:7.2f}s  {i['w']}x{i['h']} rot {i['rot']:>4}  {i['fps']:.2f} fps  {'HDR ' + i['trc'] if i['hdr'] else 'SDR'}  {i['codec']}")


def render(project, which, extra):
    from lib.common import Project, MOTION, ensure_gsap
    p = Project(project)
    J = p.j('edl.json')
    page = p.film / ('index.html' if which == 'motion' else 'captions.html')
    out = p.out / ('motion_alpha.mov' if which == 'motion' else 'captions_alpha.mov')
    args = ['node', str(MOTION / 'scripts' / 'render_alpha.mjs'), str(page), str(out), '--width', str(p.W), '--height', str(p.H),
            '--fps', str(p.fps), '--duration', f"{J['total'] / p.fps:.6f}", *extra]
    ensure_gsap()
    print('renderizando', which, '(pode levar alguns minutos)…', flush=True)
    sys.exit(subprocess.call(args))


def check(project):
    from lib.common import Project, MOTION
    p = Project(project)
    J = p.j('edl.json')
    finals = sorted(p.final.glob('*.mp4'), key=lambda f: f.stat().st_mtime)
    if not finals:
        print('sem final ainda'); return 1
    f = finals[-1]
    py = sys.executable
    subprocess.call([py, str(MOTION / 'scripts' / 'look.py'), str(f), '--out', str(p.film / 'look-final'), '--expect', f"{J['total'] / p.fps:.2f}", '--expect-audio'])
    if (p.film / 'index.html').is_file():
        subprocess.call(['node', str(MOTION / 'scripts' / 'lint.mjs'), str(p.film / 'index.html')])
    print('folha de frames:', p.film / 'look-final' / 'sheet.jpg')


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help', 'help'):
        print(__doc__); return 0
    cmd = sys.argv[1]
    reexec_in_engine(cmd)
    a = sys.argv[2:]
    opt = lambda name, d=None: a[a.index(name) + 1] if name in a else d
    pos = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or not a[i - 1].startswith('--'))]
    if cmd == 'doctor': return doctor()
    if cmd == 'perfil': return perfil(pos[0] if pos else None)
    if not pos:
        print('informe a pasta do projeto. Ex.: python aev.py', cmd, '"C:/videos/meu-video"'); return 1
    proj = pos[0]
    from lib.common import Project
    if cmd == 'init': return init(proj)
    if cmd == 'probe': return probe(proj)
    if cmd == 'transcribe':
        from lib import transcribe; return transcribe.main(Project(proj), lang=opt('--lang', 'pt'))
    if cmd == 'takes':
        from lib import takes; return takes.main(Project(proj))
    if cmd == 'edl':
        from lib import edl; return edl.main(Project(proj), punch=opt('--punch', 'auto'))
    if cmd == 'timeline':
        p = Project(proj); J = p.j('edl.json'); p.film.mkdir(parents=True, exist_ok=True)
        tl = {'fps': p.fps, 'total': J['total'], 'black': J['black'], 'punch': J.get('punch'),
              'segs': [{'g': e['gstart'], 'n': e['frames'], 'take': e['take']} for e in J['edl']],
              'words': [{'w': w['w'], 'f': w['f'], 'e': w['e']} for e in J['edl'] for w in e['words']]}
        (p.film / 'timeline.js').write_text('window.TL = ' + json.dumps(tl, ensure_ascii=False) + ';\n', encoding='utf-8')
        for e in J['edl']:
            print(f"[{e['gstart']}-{e['gstart'] + e['frames']}] " + ' '.join(f"{w['w']}@{w['f']}" for w in e['words']))
        print('soco:', J.get('punch'), '-> film/timeline.js'); return 0
    if cmd == 'face':
        from lib import face; return face.main(Project(proj))
    if cmd == 'render':
        if len(pos) < 2 or pos[1] not in ('motion', 'captions'):
            print('uso: aev.py render <projeto> motion|captions [--from S --to S]'); return 1
        extra = [x for k in ('--from', '--to') if k in a for x in (k, opt(k))]
        return render(proj, pos[1], extra)
    if cmd == 'fx':
        from lib import fx; return fx.main(Project(proj))
    if cmd == 'matte':
        from lib import matte; return matte.main(Project(proj))
    if cmd == 'captions':
        from lib import captions; return captions.main(Project(proj))
    if cmd == 'sfx':
        from lib import sfx; return sfx.main(Project(proj))
    if cmd == 'compose':
        from lib import compose; return compose.main(Project(proj), out=opt('--out'))
    if cmd == 'check': return check(proj)
    if cmd == 'corte':
        if not (opt('--de') and opt('--ate') and opt('--nome')):
            print('uso: aev.py corte <projeto> --de S --ate S --nome NOME [--destino PASTA] [--arquivo F]'); return 1
        from lib import corte
        return corte.main(Project(proj), float(opt('--de')), float(opt('--ate')), opt('--nome'), opt('--destino'), opt('--arquivo'))
    if cmd == 'continuidade':
        from lib.common import ensure_gsap
        ensure_gsap()
        extra = [x for k in ('--at', '--janela') if k in a for x in (k, opt(k))]
        return subprocess.call(['node', str(HERE / 'continuidade.mjs'), str(Project(proj).film / 'index.html'), *extra])
    print('comando desconhecido:', cmd); print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main() or 0)
