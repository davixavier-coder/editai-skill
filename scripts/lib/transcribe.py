"""Transcrição por trecho de fala (método do Ambrósio).

O aluno grava 1 take longo pausando entre as frases (ou 1 take por frase). Cortamos nos silêncios pela energia do áudio e
transcrevemos CADA pedaço sozinho: num trecho longo o whisper "engole" as repetições e esconde os recomeços.
Saída: edit/chunks.json = [{take, a, b, text, words:[{w,s,e}]}] (segundos do take).
"""
from __future__ import annotations
import json, os, platform, sys, wave
import numpy as np
from .common import Project, run, tool, die

SR = 16000
MODEL = os.environ.get('AEV_WHISPER', 'large-v3-turbo')


def extract_wav(p: Project, src) -> 'Path':
    out = p.edit / 'wav' / (src.stem + '.wav')
    if not out.is_file() or out.stat().st_mtime < src.stat().st_mtime:
        run([tool('ffmpeg'), '-nostdin', '-y', '-v', 'error', '-i', src, '-vn', '-ac', '1', '-ar', str(SR), out])
    return out


def energy(path) -> tuple[np.ndarray, np.ndarray]:
    w = wave.open(str(path)); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = SR // 100; n = len(x) // hop
    return x, np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1))


def threshold(e: np.ndarray) -> float:
    return max(.012, float(np.percentile(e, 95)) * .10)


def speech_spans(e: np.ndarray, thr: float, min_sil=.22, min_len=.25) -> list[tuple[float, float]]:
    on = e > thr; out = []; i = 0; n = len(e)
    while i < n:
        if not on[i]:
            i += 1; continue
        j = i
        while j < n:
            if on[j]:
                j += 1; continue
            k = j
            while k < n and not on[k]:
                k += 1
            if (k - j) * .01 >= min_sil or k >= n:
                break
            j = k
        if (j - i) * .01 >= min_len:
            out.append((i * .01, j * .01))
        i = j
    return out


class Whisper:
    def __init__(self):
        self.kind = None
        apple = sys.platform == 'darwin' and platform.machine() == 'arm64'
        if apple:
            try:
                import mlx_whisper  # noqa: F401
                self.kind = 'mlx'
                self.repo = {'large-v3-turbo': 'mlx-community/whisper-large-v3-turbo', 'large-v3': 'mlx-community/whisper-large-v3-mlx'}.get(MODEL, MODEL)
                return
            except ImportError:
                pass
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            die('nenhum whisper instalado no ambiente do engine. Rode o instalador de novo (install.py).')
        name = {'large-v3-turbo': 'mobiuslabsgmbh/faster-whisper-large-v3-turbo'}.get(MODEL, MODEL)
        try:
            self.m = WhisperModel(name, device='cuda', compute_type='int8_float16'); self.kind = 'faster-cuda'
            segs, _ = self.m.transcribe(np.random.default_rng(0).normal(0, .01, SR).astype(np.float32), language='pt'); list(segs)   # força rodar (gerador preguiçoso)
        except Exception:
            self.m = WhisperModel(name, device='cpu', compute_type='int8', cpu_threads=os.cpu_count() or 4); self.kind = 'faster-cpu'

    def words(self, clip: np.ndarray, lang: str) -> list[dict]:
        if self.kind == 'mlx':
            import mlx_whisper
            r = mlx_whisper.transcribe(clip, path_or_hf_repo=self.repo, language=lang, word_timestamps=True, condition_on_previous_text=False)
            return [{'w': w['word'].strip(), 's': float(w['start']), 'e': float(w['end'])} for s in r.get('segments', []) for w in s.get('words', [])]
        segs, _ = self.m.transcribe(clip, language=lang, word_timestamps=True, vad_filter=False, beam_size=5, condition_on_previous_text=False)
        return [{'w': w.word.strip(), 's': float(w.start), 'e': float(w.end)} for s in segs for w in (s.words or [])]


def main(p: Project, lang='pt', only=None):
    p.ensure()
    takes = p.takes()
    if only:
        takes = [t for t in takes if t.stem in only]
    if not takes:
        die(f'nenhum vídeo em {p.brutos}')
    wsp = Whisper()
    print(f'transcrevendo {len(takes)} arquivo(s) com {wsp.kind} ({MODEL})', flush=True)
    res = []
    for t in takes:
        wav = extract_wav(p, t)
        x, e = energy(wav)
        for a, b in speech_spans(e, threshold(e)):
            a0, b0 = max(0, a - .12), min(len(x) / SR, b + .15)
            words = wsp.words(x[int(a0 * SR):int(b0 * SR)], lang)
            for w in words:
                w['s'] = round(a0 + w['s'], 3); w['e'] = round(a0 + w['e'], 3)
            text = ' '.join(w['w'] for w in words)
            res.append({'take': t.stem, 'a': round(a, 2), 'b': round(b, 2), 'text': text, 'words': words})
            print(f"{t.stem} [{a:7.2f}-{b:7.2f}] {text}", flush=True)
    p.save('chunks.json', res)
    print(f'{len(res)} trechos -> {p.edit / "chunks.json"}')
