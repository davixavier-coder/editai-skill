"""Base comum do ambrosio-edit-viral: caminhos do pacote e do projeto, perfil (global + projeto), ffmpeg/ffprobe."""
from __future__ import annotations
import json, os, re, shutil, subprocess, sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[2]            # pasta do pacote (contém SKILL.md)
MOTION = PKG / 'motion'
EDITONNY = PKG / 'editonny'
ENGINE = EDITONNY / 'engine'
EFFECTS = EDITONNY / 'visuals' / 'library' / 'effects'
MUSIC = EDITONNY / 'visuals' / 'library' / 'music'
MODELS = ENGINE / 'assets' / 'models'
TEMPLATES = PKG / 'templates'
HOME_DIR = Path(os.environ.get('AEV_HOME', Path.home() / '.ambrosio-edit-viral'))
GLOBAL_PROFILE = HOME_DIR / 'perfil.md'
FPS_DEFAULT = 30
EDITONNY_SHA = '49714f2fba6eafb76b903376e1fe9f50b685506a'   # versão do editonny copiada neste pacote

DEFAULTS = {
    "formato": {"largura": 1080, "altura": 1920, "fps": 30},
    "rosto": {"brilho": "auto", "alvo_pele": 0.58, "punch_in": 1.08, "alternar_zoom": True, "olhos_y": 1000, "saturacao": 1.06, "contraste": 1.04},
    "legendas": {"ativas": True, "fonte": "Inter", "peso": 800, "tamanho": 56, "max_palavras": 3, "max_letras": 17,
                 "cor_base": "#ffffff", "cor_destaque": "#34d399", "y": 1525, "caixa_alta": False, "correcoes": {}},
    "cortes": {"juntar_pausa_s": 0.35, "folga_inicio_s": 0.10, "folga_fim_s": 0.14},
    "transicoes": {"tela_cheia": "dissolve", "corte_rosto": "desfoque"},
    "som": {"voz_lufs": -14, "musica": "", "musica_volume": 0.075, "musica_inicio_s": "auto", "efeitos": "sutis", "clique_nos_cortes": False},
    "final": {"soco": True, "preto_s": 0.4},
}


def long_path(p) -> str:
    """Windows: prefixo de caminho longo (pastas fundas passam de 260 caracteres)."""
    p = str(Path(p).resolve())
    pre = '\\\\?\\'
    return (pre + p) if os.name == 'nt' and not p.startswith(pre) else p


def copytree(src, dst):
    shutil.copytree(long_path(src), long_path(dst), dirs_exist_ok=True)


def die(msg: str, code: int = 1):
    print(f'erro: {msg}', file=sys.stderr)
    sys.exit(code)


def run(args, check=True, capture=True, **kw):
    kw.setdefault('encoding', 'utf-8'); kw.setdefault('errors', 'replace')   # Windows: saída com acento (caminho "Área") quebrava a leitura
    r = subprocess.run([str(a) for a in args], capture_output=capture, text=True, **kw)
    if check and r.returncode:
        tail = (r.stderr or '')[-2500:]
        die(f'comando falhou: {Path(str(args[0])).name} ...\n{tail}')
    return r


def tool(name: str) -> str:
    p = shutil.which(name)
    if not p:
        die(f'{name} não encontrado no PATH. Rode: python {PKG / "scripts" / "aev.py"} doctor')
    return p


def ffprobe_json(path: Path) -> dict:
    r = run([tool('ffprobe'), '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path])
    return json.loads(r.stdout)


def video_info(path: Path) -> dict:
    d = ffprobe_json(path)
    v = next((s for s in d['streams'] if s.get('codec_type') == 'video'), None)
    if not v:
        die(f'sem vídeo: {path}')
    rot = 0
    for sd in v.get('side_data_list', []) or []:
        if 'rotation' in sd:
            rot = int(sd['rotation'])
    num, den = (v.get('r_frame_rate') or '30/1').split('/')
    trc = v.get('color_transfer') or ''
    return {'path': str(path), 'w': int(v['width']), 'h': int(v['height']), 'rot': rot, 'fps': float(num) / float(den or 1),
            'dur': float(d['format'].get('duration') or v.get('duration') or 0), 'codec': v.get('codec_name'),
            'pix': v.get('pix_fmt'), 'trc': trc, 'hdr': trc in ('arib-std-b67', 'smpte2084'),
            'audio': any(s.get('codec_type') == 'audio' for s in d['streams'])}


# ---------- perfil ----------
_BLOCK = re.compile(r'```json\s*\n(.*?)\n```', re.S)


def _deep(a: dict, b: dict) -> dict:
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = _deep(out.get(k, {}), v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def read_profile_file(path: Path) -> dict:
    if not path.is_file():
        return {}
    m = _BLOCK.search(path.read_text(encoding='utf-8'))
    if not m:
        return {}
    try:
        return json.loads(m.group(1))
    except json.JSONDecodeError as e:
        die(f'o bloco json do perfil {path} está inválido: {e}')


def project_profile_path(project: Path) -> Path:
    return project / '.ambrosio' / 'perfil.md'


def config(project: Path | None) -> dict:
    """Padrões <- perfil global <- perfil do projeto (o do projeto ganha)."""
    cfg = _deep(DEFAULTS, read_profile_file(GLOBAL_PROFILE))
    if project:
        cfg = _deep(cfg, read_profile_file(project_profile_path(project)))
    return cfg


# ---------- projeto ----------
class Project:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.brutos = self.root / 'brutos'
        self.edit = self.root / 'edit'
        self.film = self.root / 'film'
        self.out = self.film / 'out'
        self.final = self.root / 'final'
        self.check = self.edit / 'check'
        self.cfg = config(self.root)
        self.fps = int(self.cfg['formato']['fps'])
        self.W = int(self.cfg['formato']['largura'])
        self.H = int(self.cfg['formato']['altura'])

    def ensure(self):
        for d in (self.brutos, self.edit, self.edit / 'wav', self.edit / 'seg', self.check, self.film / 'assets', self.out, self.final):
            d.mkdir(parents=True, exist_ok=True)

    def takes(self) -> list[Path]:
        exts = {'.mov', '.mp4', '.m4v', '.mkv', '.webm'}
        return sorted([p for p in self.brutos.iterdir() if p.suffix.lower() in exts]) if self.brutos.is_dir() else []

    def j(self, name: str):
        p = self.edit / name
        if not p.is_file():
            die(f'falta {p.name}: rode a etapa anterior')
        return json.loads(p.read_text(encoding='utf-8'))

    def save(self, name: str, data):
        p = self.edit / name
        p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
        return p

    def events(self) -> list[dict]:
        p = self.out / 'motion_alpha.mov.events.json'
        if not p.is_file():
            return []
        d = json.loads(p.read_text(encoding='utf-8'))
        return d['events'] if isinstance(d, dict) else d

    def full_windows(self) -> list[tuple[int, int]]:
        """Janelas [entrada, saída] das telas cheias: eventos 'full' do motion (label 'in <cena>'/'out <cena>'), ou edit/full.json."""
        p = self.edit / 'full.json'
        if p.is_file():
            return [tuple(x) for x in json.loads(p.read_text(encoding='utf-8'))]
        ins, outs = {}, {}
        for e in self.events():
            if e['type'] == 'full':
                kind, _, key = e['label'].partition(' ')
                (ins if kind == 'in' else outs)[key] = e['frame']
        spans = sorted((ins[k], outs[k]) for k in ins if k in outs)
        out = []
        for a, b in spans:                       # junta janelas que se encostam/sobrepõem (telas cheias encadeadas)
            if out and a <= out[-1][1] + 1:
                out[-1] = (out[-1][0], max(out[-1][1], b))
            else:
                out.append((a, b))
        return out


# ---------- capacidades do ffmpeg (HDR) ----------
def caps() -> dict:
    f = HOME_DIR / 'caps.json'
    if f.is_file():
        return json.loads(f.read_text())
    import subprocess
    ff = tool('ffmpeg')
    def ok(args):
        return subprocess.run([ff, '-v', 'error', *args, '-f', 'null', '-'], capture_output=True).returncode == 0
    c = {'placebo': ok(['-init_hw_device', 'vulkan', '-f', 'lavfi', '-i', 'color=c=gray:s=64x64:d=0.1', '-vf', 'libplacebo=w=32:h=32', '-frames:v', '1']),
         'zscale': ok(['-f', 'lavfi', '-i', 'color=c=gray:s=64x64:d=0.1', '-vf', 'zscale=t=linear:npl=100,format=gbrpf32le,tonemap=tonemap=hable,zscale=t=bt709', '-frames:v', '1'])}
    HOME_DIR.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(c))
    return c


# ---------- GSAP (baixado do npm, não embutido no pacote) ----------
GSAP_VERSION = '3.12.5'
GSAP_FILE = MOTION / 'runtime' / 'vendor' / 'gsap.min.js'


def ensure_gsap(quiet=False) -> bool:
    """O GSAP tem licença própria (GreenSock, https://gsap.com/standard-license): não vai no pacote; baixa do npm oficial."""
    if GSAP_FILE.is_file():
        return True
    import io, tarfile, urllib.request
    url = f'https://registry.npmjs.org/gsap/-/gsap-{GSAP_VERSION}.tgz'
    try:
        if not quiet:
            print(f'baixando o GSAP {GSAP_VERSION} do npm (licença GreenSock: https://gsap.com/standard-license) …', flush=True)
        data = urllib.request.urlopen(url, timeout=60).read()
        with tarfile.open(fileobj=io.BytesIO(data)) as t:
            f = t.extractfile('package/dist/gsap.min.js')
            GSAP_FILE.parent.mkdir(parents=True, exist_ok=True)
            GSAP_FILE.write_bytes(f.read())
        return True
    except Exception as e:  # noqa: BLE001
        print(f'aviso: não consegui baixar o GSAP ({e}). Confira a internet e rode: python aev.py doctor', file=sys.stderr)
        return False
