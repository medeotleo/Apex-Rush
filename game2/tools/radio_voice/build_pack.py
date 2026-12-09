# -*- coding: utf-8 -*-
"""Genera il pacchetto vocale della radio (assets/audio/radio_en.wav + radio_en.json).
Uso:  node extract_data.js && python3 build_pack.py      (modello: KOKORO_MODEL / KOKORO_VOICES; processi: RADIO_JOBS, default 2)
Ogni frase del copione (voice_script.py) e' registrata per intero con Kokoro (voce bm_george, en-gb), poi passa dal filtro radio (radiofx.py),
viene normalizzata, portata a 8 kHz e codificata IMA ADPCM 4 bit (WAV standard, formato 0x11, blocchi da 256 byte). Il manifest elenca i clip
(chiave -> offset, campioni) e, per ogni messaggio di LINES, la sequenza di frasi e pause."""
import sys, os, re, json, hashlib, struct, time
import numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import voice_script as V
from radiofx import radio_voice

VOICE, LANGC, SPEED = 'bm_george', 'en-gb', 1.06
OUTDIR = os.environ.get('RADIO_OUT', os.path.join(HERE, '..', '..', 'assets', 'audio'))
CACHE = os.path.join(HERE, 'cache'); os.makedirs(CACHE, exist_ok=True)
SR8, BLK, SPB = 8000, 256, 505
PAUSE, PAUSE_BOX = 150, 100
LINES = json.load(open(os.path.join(HERE, 'lines.json')))['en']
DATA = json.load(open(os.path.join(HERE, 'data.json')))
V.DOM['why'] = [(k, en) for k, (it, en) in DATA['PEN_WHY'].items()]

def cap(t): return t[:1].upper() + t[1:]
def spoken(group, combo):
    text, slots = V.G[group]
    for (slot, dom), (k, sp) in zip(slots, combo): text = text.replace('{' + slot + '}', sp)
    return cap(text)
def combos(group):
    slots = V.G[group][1]; out = [[]]
    for slot, dom in slots: out = [c + [kv] for c in out for kv in V.DOM[dom]]
    return out

# ---------- elenco clip: chiave -> testo ----------
clips = {}; static = {}
def stat(t):
    if t not in static: static[t] = 's%d' % len(static); clips[static[t]] = t
    return static[t]
tpl = {}; groups_used = {}
for key, arr in LINES.items():
    tpl[key] = []
    for n, t in enumerate(arr):
        items = V.S.get(key, {}).get(n)
        if items is None:
            if re.search(r'\{\w+\}', t): raise SystemExit('manca nel copione: %s#%d' % (key, n))
            items = [t.replace('tires', 'tyres')]
        prog = []; skip = False
        for it in items:
            if isinstance(it, int): prog.append(it); skip = True; continue
            if prog and not skip: prog.append(PAUSE_BOX if prog[-1] == stat('Box, box!') else PAUSE)
            skip = False
            if isinstance(it, str): prog.append(stat(it))
            else: prog.append(list(it)); groups_used[it[0]] = 1
        tpl[key].append(prog)
for g in groups_used:
    for c in combos(g): clips[g + '|' + '|'.join(k for k, _ in c)] = spoken(g, c)
print('clip:', len(clips), '(fisse %d, gruppi %d)' % (len(static), len(clips) - len(static)), file=sys.stderr, flush=True)

# ---------- ADPCM ----------
STEP = [7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
IDXT = [-1, -1, -1, -1, 2, 4, 6, 8]
def adpcm(x):
    n = len(x); nb = (n + SPB - 1) // SPB
    xs = [int(v) for v in x] + [int(x[-1])] * (nb * SPB - n)
    out = bytearray(); idx = 0
    for b in range(nb):
        blk = xs[b * SPB:(b + 1) * SPB]; pred = blk[0]
        out += struct.pack('<hBB', pred, idx, 0); codes = []
        for s in blk[1:]:
            step = STEP[idx]; diff = s - pred; sign = 8 if diff < 0 else 0; diff = -diff if diff < 0 else diff
            d = 0; vp = step >> 3
            if diff >= step: d |= 4; diff -= step; vp += step
            st = step >> 1
            if diff >= st: d |= 2; diff -= st; vp += st
            st >>= 1
            if diff >= st: d |= 1; vp += st
            pred += -vp if sign else vp
            pred = 32767 if pred > 32767 else -32768 if pred < -32768 else pred
            idx += IDXT[d]; idx = 0 if idx < 0 else 88 if idx > 88 else idx
            codes.append(d | sign)
        for i in range(0, len(codes), 2): out.append(codes[i] | (codes[i + 1] << 4))
    return bytes(out), n

def trim(x, sr, thr_db=-42, head=0.012, tail=0.04):
    env = np.abs(signal.sosfilt(signal.butter(2, 60, 'lowpass', fs=sr, output='sos'), np.abs(x)))
    th = np.max(env) * 10 ** (thr_db / 20); idx = np.where(env > th)[0]
    if len(idx) == 0: return x
    return x[max(0, idx[0] - int(head * sr)): min(len(x), idx[-1] + int(tail * sr))]
def process(raw, sr):
    x = radio_voice(raw, sr, heavy=1.0, noise=False, norm=True); x = trim(x, sr)
    fi = int(0.004 * sr); fo = int(0.012 * sr); x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
    act = np.abs(x) > np.max(np.abs(x)) * 10 ** (-30 / 20); rms = np.sqrt(np.mean(x[act] ** 2)) + 1e-9
    x = x * (0.15 / rms); x = np.tanh(x * 1.2) / np.tanh(1.2) * 0.95
    y = signal.resample_poly(x, SR8, sr)
    return np.clip(np.round(y * 32767), -32768, 32767).astype(np.int16)

K = None
def init():
    global K
    import onnxruntime as ort
    from kokoro_onnx import Kokoro
    so = ort.SessionOptions(); so.intra_op_num_threads = 1
    m = os.environ.get('KOKORO_MODEL', os.path.join(HERE, 'kokoro-v1.0.onnx')); v = os.environ.get('KOKORO_VOICES', os.path.join(HERE, 'voices-v1.0.bin'))
    K = Kokoro.from_session(ort.InferenceSession(m, sess_options=so, providers=['CPUExecutionProvider']), v)
def work(job):
    key, text = job
    h = hashlib.md5((VOICE + LANGC + str(SPEED) + text).encode()).hexdigest(); f = CACHE + '/' + h + '.npy'
    if os.path.exists(f): raw = np.load(f); sr = 24000
    else:
        a, sr = K.create(text, voice=VOICE, speed=SPEED, lang=LANGC); raw = np.asarray(a, dtype=np.float64); np.save(f, raw)
    pcm = process(raw, sr); data, n = adpcm(pcm)
    return key, data, n

if __name__ == '__main__':
    from multiprocessing import Pool
    jobs = list(clips.items()); t0 = time.time(); res = {}
    with Pool(int(os.environ.get('RADIO_JOBS', 2)), initializer=init) as p:
        for i, (key, data, n) in enumerate(p.imap_unordered(work, jobs, chunksize=4)):
            res[key] = (data, n)
            if i % 50 == 0: print(i, '/', len(jobs), round(time.time() - t0), 's', file=sys.stderr, flush=True)
    blob = bytearray(); index = {}
    for key, _ in jobs:
        data, n = res[key]; index[key] = [len(blob), n]; blob += data
    tot = sum(n for _, n in res.values())
    fmt = struct.pack('<HHIIHHHH', 0x11, 1, SR8, int(SR8 * BLK / SPB), BLK, 4, 2, SPB)
    body = b'fmt ' + struct.pack('<I', len(fmt)) + fmt + b'fact' + struct.pack('<II', 4, tot) + b'data' + struct.pack('<I', len(blob)) + bytes(blob)
    wav = b'RIFF' + struct.pack('<I', 4 + len(body)) + b'WAVE' + body
    G = {g: {'d': [d for _, d in V.G[g][1]]} for g in groups_used}
    vals = {'names': {}, 'cmp': {}, 'wheel': {}, 'why': {}, 'otr': {}, 'rf': {}}
    for a, k in {'aston m.': 'aston', 'aston martin': 'aston', 'audi': 'audi', 'williams': 'williams', 'alpine': 'alpine', 'mclaren': 'mclaren', 'mercedes': 'mercedes',
                 'rb racing': 'rb', 'ferrari': 'ferrari', 'haas': 'haas', 'red bull': 'redbull', 'cadillac': 'cadillac', 'nobody': 'nobody', 'nessuno': 'nobody'}.items(): vals['names'][a] = k
    for k, c in {'soft': 'S', 'morbida': 'S', 'medium': 'M', 'media': 'M', 'hard': 'H', 'dura': 'H'}.items(): vals['cmp'][k] = c
    WH_IT = ['anteriore sinistra', 'anteriore destra', 'posteriore sinistra', 'posteriore destra']
    for i in range(4): vals['wheel'][V.WH[i]] = vals['wheel'][WH_IT[i]] = str(i)
    for k, (it, en) in DATA['PEN_WHY'].items(): vals['why'][it.lower()] = vals['why'][en.lower()] = k
    for k, (it, en) in {'bat': ('Energia esaurita.', 'Energy used up.'), 'time': ('Tempo massimo.', 'Time limit.'), 'cond': ('Bandiera o condizioni: disattivato.', 'Flag or conditions: switched off.')}.items(): vals['otr'][it.lower()] = vals['otr'][en.lower()] = k
    for k, (it, en) in {'own': ('sul tuo migliore', 'on your best'), 'pole': ('sulla pole', 'on pole')}.items(): vals['rf'][it.lower()] = vals['rf'][en.lower()] = k
    man = {'v': 2, 'voice': VOICE, 'lang': LANGC, 'speed': SPEED, 'sr': SR8, 'fmt': 'ima-adpcm', 'blk': BLK, 'spb': SPB, 'clips': index, 'tpl': tpl, 'groups': G, 'vals': vals,
           'text': clips}
    os.makedirs(OUTDIR, exist_ok=True)
    open(OUTDIR + '/radio_en.wav', 'wb').write(wav)
    json.dump(man, open(OUTDIR + '/radio_en.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    print('fatto:', len(clips), 'clip,', len(wav) // 1024, 'KB, audio', round(tot / SR8), 's', file=sys.stderr)
