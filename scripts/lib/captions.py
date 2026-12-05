"""Legendas palavra por palavra (camada própria com alfa, por cima de tudo).

Texto = palavras da EDL. Correções de grafia: legendas.correcoes do perfil (valem sempre, ex.: o nome da pessoa) +
edit/video.json "correcoes" (deste vídeo). Chave com espaço troca uma sequência de palavras: "barra founder board" -> "/founder-board".
A palavra do CTA (edit/video.json "palavra_cta") sai em CAIXA ALTA. Grupos: até legendas.max_palavras palavras e
legendas.max_letras letras, quebra em pontuação, pausa > 0,3 s ou troca de segmento; "o dia 10" e comandos ficam juntos.
Estilo (fonte, tamanho, cores, y) vem do perfil. -> film/captions_data.js + film/captions.html
"""
from __future__ import annotations
import json, re, shutil
from pathlib import Path
from .common import Project, TEMPLATES


def video_json(p: Project) -> dict:
    f = p.edit / 'video.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.is_file() else {}


def strip(w: str) -> str:
    return re.sub(r'^[^\wÀ-ÿ/@#$%]+|[^\wÀ-ÿ%?!]+$', '', w)


def main(p: Project, render: bool = True):
    lc = p.cfg['legendas']; J = p.j('edl.json'); V = video_json(p)
    fixes = {**lc.get('correcoes', {}), **V.get('correcoes', {})}
    W = []
    for s in J['edl']:
        for w in s['words']:
            if w['f'] < J['black']:
                W.append({'t': w['w'], 'f': w['f'], 'e': max(w['e'], w['f'] + 3), 'seg': s['gstart']})
    # correções (sequências mais longas primeiro)
    keys = sorted(fixes, key=lambda k: -len(k.split()))
    i = 0
    while i < len(W):
        for k in keys:
            ks = k.lower().split(); n = len(ks)
            if [strip(x['t']).lower() for x in W[i:i + n]] == ks:
                tail = re.search(r'[.,?!]+$', W[i + n - 1]['t'])
                W[i]['t'] = fixes[k] + (tail.group(0) if tail and not fixes[k].endswith(tail.group(0)) else '')
                W[i]['e'] = W[i + n - 1]['e']; del W[i + 1:i + n]
                break
        i += 1
    kw = (V.get('palavra_cta') or '').strip()
    if kw:                       # CAIXA ALTA só no CTA: depois do "comenta" (ou só a última vez que aparece)
        hits = [k for k, w in enumerate(W) if strip(w['t']).lower() == kw.lower()]
        start = next((k for k, w in enumerate(W) if strip(w['t']).lower().startswith('coment')), None)
        for k in ([h for h in hits if h > start] if start is not None else hits[-1:]):
            W[k]['t'] = W[k]['t'].replace(strip(W[k]['t']), kw.upper())
    if lc.get('caixa_alta'):
        for w in W: w['t'] = w['t'].upper()
    keep = set()
    for k in range(len(W) - 2):
        if strip(W[k]['t']).lower() in ('o', 'a') and strip(W[k + 1]['t']).lower() == 'dia' and strip(W[k + 2]['t'])[:1].isdigit():
            keep.add(k)
    groups, cur = [], []
    def flush():
        nonlocal cur
        if cur: groups.append(cur); cur = []
    maxw, maxl = int(lc['max_palavras']), int(lc['max_letras'])
    for k, w in enumerate(W):
        t = w['t']
        if t.startswith('/'):
            if cur and strip(cur[-1]['t']).lower() in ('o', 'a') and w['f'] - cur[-1]['f'] < 6:
                art = cur.pop(); flush(); groups.append([art, w])
            else:
                flush(); groups.append([w])
            continue
        if cur and (k in keep or len(cur) >= maxw or sum(len(x['t']) + 1 for x in cur) + len(t) > maxl
                    or w['f'] - cur[-1]['e'] > 9 or w['seg'] != cur[-1]['seg']):
            if not (cur and any(j in keep for j in range(k - 2, k)) and len(cur) < 3):
                flush()
        cur.append(w)
        if re.search(r'[.,?!]$', t):
            flush()
    flush()
    out = []
    for gi, g in enumerate(groups):
        a = max(0, g[0]['f'] - 1)
        nxt = groups[gi + 1][0]['f'] - 1 if gi + 1 < len(groups) else J['black']
        b = min(nxt, g[-1]['e'] + 10)
        out.append({'a': a, 'b': b, 'w': [{'t': (x['t'] if x['t'].endswith('?') else re.sub(r'[,.]$', '', x['t'])), 'f': x['f'], 'e': x['e']} for x in g]})
    p.film.mkdir(parents=True, exist_ok=True)
    (p.film / 'captions_data.js').write_text('window.CAPS = ' + json.dumps(out, ensure_ascii=False) + ';\n', encoding='utf-8')
    html = (TEMPLATES / 'captions.html').read_text(encoding='utf-8')
    ff = ''
    if lc['fonte'].lower() != 'inter':             # fonte do perfil: procura nas fontes do editonny ou em film/assets/fonts
        import glob
        from .common import ENGINE
        key = lc['fonte'].lower().replace(' ', '')
        cands = [f for d in (ENGINE / 'assets' / 'fonts', p.film / 'assets' / 'fonts') for f in glob.glob(str(d / '**' / '*.*'), recursive=True)
                 if f.lower().endswith(('.ttf', '.otf', '.woff2', '.woff')) and key in f.lower().replace(' ', '').replace('-', '')]
        if cands:
            (p.film / 'assets').mkdir(parents=True, exist_ok=True)
            dst = p.film / 'assets' / ('cap_' + Path(cands[0]).name); shutil.copyfile(cands[0], dst)
            ff = f'@font-face {{ font-family: "{lc["fonte"]}"; src: url(assets/{dst.name}); font-weight: 100 900; }}'
        else:
            print(f'aviso: fonte {lc["fonte"]} não encontrada; usando Inter')
    html = html.replace('{{FONTFACE}}', ff)
    for k, v in {'{{FONT}}': lc['fonte'], '{{WEIGHT}}': lc['peso'], '{{SIZE}}': lc['tamanho'], '{{BASE}}': lc['cor_base'], '{{HL}}': lc['cor_destaque'],
                 '{{Y}}': lc['y'], '{{W}}': p.W, '{{H}}': p.H, '{{FPS}}': p.fps, '{{TOTAL}}': J['total']}.items():
        html = html.replace(k, str(v))
    (p.film / 'captions.html').write_text(html, encoding='utf-8')
    rt = p.film / 'runtime'
    if not rt.is_dir():
        from .common import copytree
        copytree(TEMPLATES.parent / 'motion' / 'runtime', rt)
    for g in out:
        print(f"{g['a']:5d}-{g['b']:5d}  {' '.join(x['t'] for x in g['w'])}")
    print(f'{len(out)} grupos -> {p.film / "captions_data.js"}')
