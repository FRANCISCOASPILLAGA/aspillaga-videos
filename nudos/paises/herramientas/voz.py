"""Voz común de Nudos: Kokoro (em_alex) por fonemas es-419, dicción pausada y tratamiento limpio.
Uso: python3 voz.py <carpeta_con_guion.json> [velocidad]
Genera voz/<id>.wav (48 kHz mono) y voz/duraciones.json.
"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

MOD = '/home/claude/comun/modelos'
_k = None
def kokoro():
    global _k
    if _k is None:
        _k = Kokoro(f'{MOD}/kokoro-v1.0.onnx', f'{MOD}/voices-v1.0.bin')
    return _k

def fonemas(texto):
    return kokoro().tokenizer.phonemize(texto, 'es-419')

def sintetiza(texto, speed=0.95, voice='em_alex', ph=None):
    k = kokoro()
    ph = ph or fonemas(texto)
    a, sr = k.create(ph, voice=voice, speed=speed, is_phonemes=True)
    return np.asarray(a, dtype=np.float32), sr

FILTRO = ('highpass=f=75,'
          'equalizer=f=170:t=q:w=1:g=2,'
          'equalizer=f=3300:t=q:w=1.4:g=2.5,'
          'deesser=i=0.35:m=0.5:f=0.5,'
          'acompressor=threshold=-20dB:ratio=2.6:attack=6:release=90:makeup=1.5,'
          'silenceremove=start_periods=1:start_threshold=-55dB:start_silence=0.02,'
          'areverse,silenceremove=start_periods=1:start_threshold=-55dB:start_silence=0.04,areverse')

def trata(a, sr, out):
    tmp = out + '.raw.wav'
    sf.write(tmp, a, sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', FILTRO, '-ar', '48000', '-ac', '1', out], check=True)
    os.remove(tmp)
    b, sr2 = sf.read(out, dtype='float32')
    fi, fo = int(sr2 * 0.004), int(sr2 * 0.035)
    nz = int(np.argmax(np.abs(b) > 1e-3)); b[:nz] = 0
    b[nz:nz + fi] *= np.linspace(0, 1, len(b[nz:nz + fi])); b[-fo:] *= np.linspace(1, 0, fo)
    sf.write(out, b, sr2)
    return b, sr2

def frases(texto):
    # se parte en frases (y tras «:») para que cada una lleve su pausa natural
    partes = re.split(r'(?<=[\.\?\!])\s+', texto.strip())
    return [p for p in partes if p]

def genera_linea(texto, out, speed=0.95, ph=None):
    sr = 48000; piezas = []
    for i, fr in enumerate(frases(texto)):
        a, sr0 = sintetiza(fr.replace('…', '.'), speed=speed, ph=ph)
        b, sr = trata(a, sr0, out + f'.p{i}.wav')
        os.remove(out + f'.p{i}.wav')
        pausa = 0.42 if fr.endswith('?') else (0.16 if fr.endswith(':') else 0.22)
        piezas += [b, np.zeros(int(sr * pausa), dtype=np.float32)]
    full = np.concatenate(piezas[:-1]) if len(piezas) > 1 else piezas[0]
    sf.write(out, full, sr)
    return len(full) / sr

if __name__ == '__main__':
    carpeta = sys.argv[1]; speed = float(sys.argv[2]) if len(sys.argv) > 2 else 0.95
    solo = sys.argv[3].split(',') if len(sys.argv) > 3 else None
    L = json.load(open(f'{carpeta}/guion.json'))
    os.makedirs(f'{carpeta}/voz', exist_ok=True)
    durp = f'{carpeta}/voz/duraciones.json'
    dur = json.load(open(durp)) if os.path.exists(durp) else {}
    for ln in L:
        if solo and ln['id'] not in solo:
            continue
        sp = ln.get('speed', speed)
        d = genera_linea(ln['tts'], f"{carpeta}/voz/{ln['id']}.wav", sp, ln.get('ph'))
        dur[ln['id']] = round(d, 3)
        print(f"{ln['id']:10s} {d:5.2f} s  {ln['tts']}")
    json.dump(dur, open(durp, 'w'), indent=1)
    print('total voz', round(sum(dur[l['id']] for l in L if l['id'] in dur), 2), 's')
