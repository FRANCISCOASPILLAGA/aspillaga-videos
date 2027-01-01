"""Voces del drama: cada línea con su voz (em_alex narrador, em_santa Kevin y el jefe —grave—, ef_dora Mila)."""
import json, os, sys, subprocess
import soundfile as sf
sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas')
import voz
_orig = voz.sintetiza
carpeta = sys.argv[1]; solo = sys.argv[2].split(',') if len(sys.argv) > 2 else None
L = json.load(open(f'{carpeta}/guion.json'))
os.makedirs(f'{carpeta}/voz', exist_ok=True)
durp = f'{carpeta}/voz/duraciones.json'
dur = json.load(open(durp)) if os.path.exists(durp) else {}
for ln in L:
    if solo and ln['id'] not in solo:
        continue
    v = ln.get('voz', 'em_alex')
    voz.sintetiza = lambda texto, speed=0.95, voice='em_alex', ph=None, _v=v: _orig(texto, speed=speed, voice=_v, ph=ph)
    out = f"{carpeta}/voz/{ln['id']}.wav"
    d = voz.genera_linea(ln['tts'], out, ln.get('speed', 1.0), ln.get('ph'))
    if ln.get('grave'):   # el jefe: em_santa unos 2,4 semitonos más grave, mismo tempo
        tmp = out + '.g.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-af', 'asetrate=48000*0.87,aresample=48000,atempo=1.149', tmp], check=True)
        os.replace(tmp, out); a, sr = sf.read(out); d = len(a) / sr
    dur[ln['id']] = round(d, 3)
    print(f"{ln['id']:5s} {v:9s} {d:5.2f} s  {ln['tts']}")
json.dump(dur, open(durp, 'w'), indent=1)
print('total voz', round(sum(dur[l['id']] for l in L if l['id'] in dur), 2), 's')
