"""Voces del drama: cada línea con su voz (em_alex narrador, em_santa Rodrigo, ef_dora Lucía)."""
import json, os, sys
sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas')
import voz
_fon = voz.fonemas
voz.fonemas = lambda t: _fon(t).replace('ˈaβeas', 'ˈaβeˌas')  # «hábeas» claro (prueba con Whisper del 30-dic)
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
    d = voz.genera_linea(ln['tts'], f"{carpeta}/voz/{ln['id']}.wav", ln.get('speed', 1.0), ln.get('ph'))
    dur[ln['id']] = round(d, 3)
    print(f"{ln['id']:5s} {v:9s} {d:5.2f} s  {ln['tts']}")
json.dump(dur, open(durp, 'w'), indent=1)
print('total voz', round(sum(dur[l['id']] for l in L if l['id'] in dur), 2), 's')
