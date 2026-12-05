#!/usr/bin/env python3
"""Instalador do ambrosio-edit-viral (Windows e Mac; Claude Code e Codex).

  python install.py                 instala/atualiza e registra no Claude Code e no Codex
  python install.py --alvo claude   só Claude Code   (--alvo codex: só Codex)
  python install.py --sem-modelo    não baixa o modelo de transcrição agora (baixa no 1º uso, ~1,6 GB)
  python install.py --desinstalar   tira o registro (mantém arquivos e o teu perfil)

Uma cópia fica em ~/.local/share/ambrosio-edit-viral e os agentes apontam pra ela (link; no Windows sem modo de
desenvolvedor, junção de pasta). O perfil da pessoa fica em ~/.ambrosio-edit-viral/ e nunca é apagado.
"""
from __future__ import annotations
import argparse, os, platform, shutil, subprocess, sys
from datetime import datetime
from pathlib import Path

NAME = 'ambrosio-edit-viral'
SRC = Path(__file__).resolve().parent
HOME = Path.home()
STORE = HOME / '.local' / 'share' / NAME
SKIP = {'.git', '.venv', '__pycache__', 'node_modules', '.pytest_cache', '.DS_Store', 'Thumbs.db', 'dist'}
WIN, MAC = sys.platform.startswith('win'), sys.platform == 'darwin'


def say(*a): print(*a, flush=True)


def links(alvo: str) -> list[Path]:
    out = []
    if alvo in ('claude', 'ambos'):
        cfg = os.environ.get('CLAUDE_CONFIG_DIR')
        out.append((Path(cfg).expanduser() if cfg else HOME / '.claude') / 'skills' / NAME)
    if alvo in ('codex', 'ambos'):
        out.append(HOME / '.agents' / 'skills' / NAME)
        if (HOME / '.codex').is_dir():
            out.append(HOME / '.codex' / 'skills' / NAME)
    return out


def is_link(p: Path) -> bool:
    try:
        return p.is_symlink() or (WIN and hasattr(p, 'is_junction') and p.is_junction())
    except OSError:
        return False


def make_link(link: Path, target: Path):
    link.parent.mkdir(parents=True, exist_ok=True)
    if is_link(link):
        link.unlink() if link.is_symlink() else os.rmdir(link)
    elif link.exists():
        bak = link.with_name(link.name + '.backup-' + datetime.now().strftime('%Y%m%d-%H%M%S'))
        link.rename(bak); say(f'  (havia uma pasta {link.name}: guardei em {bak.name})')
    try:
        link.symlink_to(target, target_is_directory=True); return 'link'
    except OSError:
        if WIN and subprocess.run(['cmd', '/c', 'mklink', '/J', str(link), str(target)], capture_output=True).returncode == 0:
            return 'junção'
        shutil.copytree(target, link); return 'cópia (rode o instalador de novo após atualizar)'


def copy_package():
    if SRC.resolve() == STORE.resolve():
        say('rodando da instalação: só reconfigurando'); return
    stage = STORE.with_name(NAME + '.novo')
    if stage.exists(): shutil.rmtree(stage)
    say(f'copiando o pacote pra {STORE} …')
    lp = (lambda x: '\\\\?\\' + str(Path(x).resolve())) if WIN else str   # Windows: caminho longo (> 260 caracteres)
    shutil.copytree(lp(SRC), lp(stage), ignore=lambda d, names: [n for n in names if n in SKIP])
    venv_old = STORE / 'editonny' / 'engine' / '.venv'
    if venv_old.is_dir():                                        # reaproveita o ambiente Python já instalado
        shutil.move(str(venv_old), str(stage / 'editonny' / 'engine' / '.venv'))
    if STORE.exists():
        old = STORE.with_name(NAME + '.anterior')
        if old.exists(): shutil.rmtree(old, ignore_errors=True)
        STORE.rename(old)
    stage.rename(STORE)


def check_tools():
    falta = []
    for t, dica_win, dica_mac in [
        ('ffmpeg', 'winget install Gyan.FFmpeg', 'brew install ffmpeg'),
        ('node', 'winget install OpenJS.NodeJS.LTS  (versão 22 ou mais)', 'brew install node'),
        ('uv', 'pip install uv   (ou: winget install astral-sh.uv)', 'brew install uv'),
    ]:
        if not shutil.which(t):
            falta.append(f'  - {t}: {dica_win if WIN else dica_mac}')
    if falta:
        say('Faltam programas. Instale e rode o instalador de novo:'); say('\n'.join(falta))
        if not shutil.which('uv'):
            return False
    return True


def sync_engine():
    eng = STORE / 'editonny' / 'engine'
    say('preparando o ambiente Python do engine (uv sync, primeira vez demora) …')
    r = subprocess.run([shutil.which('uv'), 'sync', '--locked', '--directory', str(eng)])
    if r.returncode:
        say('erro no uv sync. Confira a internet e rode de novo.'); sys.exit(1)


def fetch_gsap():
    """GSAP (GreenSock, licença própria: https://gsap.com/standard-license) não vai no pacote: baixa do npm oficial."""
    import io, tarfile, urllib.request
    dst = STORE / 'motion' / 'runtime' / 'vendor' / 'gsap.min.js'
    if dst.is_file():
        return
    say('baixando o GSAP 3.12.5 do npm (licença GreenSock) …')
    try:
        data = urllib.request.urlopen('https://registry.npmjs.org/gsap/-/gsap-3.12.5.tgz', timeout=60).read()
        with tarfile.open(fileobj=io.BytesIO(data)) as t:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(t.extractfile('package/dist/gsap.min.js').read())
    except Exception as e:  # noqa: BLE001
        say(f'não consegui baixar o GSAP ({e}). Confira a internet e rode o instalador de novo.'); sys.exit(1)


LEVE = ['editonny/visuals/library/3d-objects', 'editonny/visuals/library/spinning-3d-objects', 'editonny/visuals/library/overlays',
        'editonny/visuals/library/backgrounds', 'editonny/visuals/assets/visuals']


def fetch_media_completa():
    """Versão leve: baixa as cenas/vídeos/objetos 3D do editonny (só servem pro catálogo de cenas dele). ~450 MB."""
    import io, urllib.request, zipfile
    sha = '49714f2fba6eafb76b903376e1fe9f50b685506a'
    say('baixando a mídia completa do editonny (~450 MB, MIT/CC0) …')
    data = urllib.request.urlopen(f'https://codeload.github.com/soumatheusgomes/editonny/zip/{sha}', timeout=600).read()
    pre = f'editonny-{sha}/skills/editonny/'
    n = 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for m in z.infolist():
            rel = m.filename[len(pre):] if m.filename.startswith(pre) else ''
            if m.is_dir() or not rel.startswith(('visuals/library/', 'visuals/assets/')):
                continue
            dst = STORE / 'editonny' / rel
            if dst.exists():
                continue
            dst.parent.mkdir(parents=True, exist_ok=True); dst.write_bytes(z.read(m)); n += 1
    say(f'{n} arquivos de mídia adicionados')


def preload_model():
    eng = STORE / 'editonny' / 'engine'
    code = ("import sys,platform\n"
            "if sys.platform=='darwin' and platform.machine()=='arm64':\n"
            "    import mlx_whisper, numpy as np; mlx_whisper.transcribe(np.zeros(16000,dtype=np.float32), path_or_hf_repo='mlx-community/whisper-large-v3-turbo')\n"
            "else:\n"
            "    from faster_whisper import WhisperModel; WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo', device='cpu', compute_type='int8')\n"
            "print('modelo de transcrição pronto')\n")
    say('baixando o modelo de transcrição (large-v3-turbo, ~1,6 GB, uma vez só) …')
    subprocess.run([shutil.which('uv'), 'run', '--quiet', '--project', str(eng), 'python', '-c', code])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--alvo', choices=['claude', 'codex', 'ambos'], default='ambos')
    ap.add_argument('--sem-modelo', action='store_true')
    ap.add_argument('--midia-completa', action='store_true', help='na versão leve, baixa também as cenas/vídeos/3D do editonny (~450 MB)')
    ap.add_argument('--desinstalar', action='store_true')
    a = ap.parse_args()
    if a.desinstalar:
        for l in links(a.alvo):
            if is_link(l):
                l.unlink() if l.is_symlink() else os.rmdir(l); say('registro removido:', l)
        say(f'arquivos mantidos em {STORE}; perfil mantido em {HOME / ".ambrosio-edit-viral"}'); return
    say(f'{NAME} {(SRC / "VERSION").read_text().strip()} · {platform.system()} {platform.machine()}')
    if sys.version_info < (3, 9):
        say('precisa de Python 3.9 ou mais'); sys.exit(1)
    ok = check_tools()
    copy_package()
    for l in links(a.alvo):
        say(f'registrado em {l} ({make_link(l, STORE)})')
    (HOME / '.ambrosio-edit-viral').mkdir(exist_ok=True)
    if not ok:
        say('Instale o que falta e rode de novo pra terminar (engine e modelo).'); sys.exit(1)
    fetch_gsap()
    if a.midia_completa:
        fetch_media_completa()
    sync_engine()
    if not a.sem_modelo:
        preload_model()
    subprocess.run([sys.executable, str(STORE / 'scripts' / 'aev.py'), 'doctor'])
    say(f'\nPronto. Abra uma conversa nova no Claude Code (/{NAME}) ou no Codex (${NAME}) e diga: "faz meu perfil de produção".')


if __name__ == '__main__':
    main()
