"""Escolha dos takes (método do Ambrósio): fica a ÚLTIMA versão completa de cada frase.

Um trecho sai quando um dos 4 trechos seguintes começa igual a ele (as 3 primeiras palavras, ou o texto dele é o começo
do outro): é uma frase cortada no meio ou regravada. Com roteiro.md, cada trecho que fica é ligado à frase mais parecida
do roteiro, e o relatório mostra frases faltando e frases que aparecem duas vezes (fica a última).
Saída: edit/takes.json {keep:[{take,a}], drop:[{take,a,text,reason}], map:[...]} — sempre revisar com a pessoa.
"""
from __future__ import annotations
import difflib, re, unicodedata
from .common import Project

LOOK = 4


def norm(t: str) -> str:
    t = unicodedata.normalize('NFKD', t.lower())
    t = ''.join(c for c in t if not unicodedata.combining(c))
    return ' '.join(re.sub(r'[^a-z0-9 ]+', ' ', t).split())


def retake_of(a: str, b: str) -> bool:
    """O trecho a é uma tentativa anterior de b?"""
    wa, wb = a.split(), b.split()
    if len(wa) < 2 or len(wb) < 2:
        return False
    if wa[:3] == wb[:3]:
        return True
    k = min(len(a), len(b))
    return len(wa) >= 3 and difflib.SequenceMatcher(None, a, b[:k]).ratio() > .82 and len(a) < len(b)


def script_lines(p: Project) -> list[str]:
    f = p.root / 'roteiro.md'
    if not f.is_file():
        return []
    out = []
    for line in f.read_text(encoding='utf-8').splitlines():
        m = re.match(r'\s*(\d+)[.)]\s+(.*)', line)
        if m:
            out.append(re.sub(r'\*\(.*?\)\*|\(.*?\)', '', m.group(2)).strip())
    return out


def main(p: Project):
    C = p.j('chunks.json')
    T = [norm(c['text']) for c in C]
    drop = {}
    for i in range(len(C)):
        for j in range(i + 1, min(len(C), i + 1 + LOOK)):
            if retake_of(T[i], T[j]):
                drop[i] = f"refeito logo depois ({C[j]['take']} {C[j]['a']:.2f}s)"
                break
        if i not in drop and len(C[i]['words']) == 0:
            drop[i] = 'sem fala reconhecida'
    keep = [i for i in range(len(C)) if i not in drop]
    lines = script_lines(p)
    mapping = []
    if lines:
        L = [norm(x) for x in lines]
        for i in keep:
            sc = [difflib.SequenceMatcher(None, T[i], l).ratio() for l in L]
            k = max(range(len(L)), key=lambda q: sc[q])
            mapping.append({'chunk': i, 'line': k + 1, 'score': round(sc[k], 2)})
    data = {'keep': [{'take': C[i]['take'], 'a': C[i]['a']} for i in keep],
            'drop': [{'take': C[i]['take'], 'a': C[i]['a'], 'text': C[i]['text'], 'reason': drop[i]} for i in sorted(drop)],
            'map': mapping}
    p.save('takes.json', data)
    print('FICAM:')
    for i in keep:
        m = next((x for x in mapping if x['chunk'] == i), None)
        tag = f"  [roteiro {m['line']} · {m['score']}]" if m else ''
        print(f"  {C[i]['take']} {C[i]['a']:7.2f}s  {C[i]['text']}{tag}")
    print('SAEM:')
    for i in sorted(drop):
        print(f"  {C[i]['take']} {C[i]['a']:7.2f}s  {C[i]['text']}   <- {drop[i]}")
    if lines:
        used = [x['line'] for x in mapping]
        missing = [k + 1 for k in range(len(lines)) if k + 1 not in used]
        dup = sorted({l for l in used if used.count(l) > 1})
        if missing:
            print('FRASES DO ROTEIRO SEM TAKE:', missing)
        if dup:
            print('FRASES QUE APARECEM MAIS DE UMA VEZ (conferir):', dup)
    print(f'-> {p.edit / "takes.json"}  (revise com a pessoa antes de seguir; dá pra editar keep/drop à mão)')
