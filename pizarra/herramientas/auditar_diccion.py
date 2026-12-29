"""Auditoría de dicción: compara palabra por palabra lo escrito (guion.json) con lo que oye Whisper.
Uso: python3 auditar_diccion.py <carpeta> [ids separados por coma]
"""
import json, re, sys, unicodedata, difflib
import numpy as np, soundfile as sf
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asr import load16, transcribe_array
from num2words import num2words

def sin_tildes(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

def num_a_letras(m):
    t = m.group(0).replace('.', '').replace(' ', '')
    if ',' in t:
        a, b = t.split(',', 1)
        return num2words(int(a), lang='es') + ' coma ' + ' '.join(num2words(int(b), lang='es').split())
    return num2words(int(t), lang='es')

def norm(s):
    s = s.lower().replace('km²', ' kilometros cuadrados').replace('km2', ' kilometros cuadrados')
    s = re.sub(r'\d[\d\.]*(,\d+)?', num_a_letras, s)
    s = sin_tildes(s)
    s = re.sub(r"[^a-zñ ]", ' ', s)
    return [w for w in s.split() if w]

# palabras que suenan igual (se anotan como falsas alarmas)
EQUIV = {('v', 'b'), ('b', 'v')}
def iguales(a, b):
    if a == b:
        return True
    if a.replace('v', 'b') == b.replace('v', 'b'):
        return True
    if a.replace('ll', 'y') == b.replace('ll', 'y'):  # yeísmo peruano
        return True
    if {a, b} <= {'uno', 'un', 'una'}:
        return True
    return False

def audita(carpeta, solo=None):
    L = json.load(open(f'{carpeta}/guion.json'))
    informe = []; total_err = 0
    for ln in L:
        if solo and ln['id'] not in solo:
            continue
        a, sr = load16(f"{carpeta}/voz/{ln['id']}.wav")
        a = np.concatenate([np.zeros(int(0.3 * sr), dtype=np.float32), a, np.zeros(int(0.4 * sr), dtype=np.float32)])
        oido = transcribe_array(a, sr)
        esc, oi = norm(ln['tts']), norm(oido)
        sm = difflib.SequenceMatcher(a=esc, b=oi, autojunk=False)
        errs = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'equal':
                continue
            A, B = esc[i1:i2], oi[j1:j2]
            if op == 'replace' and len(A) == len(B) and all(iguales(x, y) for x, y in zip(A, B)):
                continue
            errs.append(f"{op}: escrito «{' '.join(A)}» → oído «{' '.join(B)}»")
        total_err += len(errs)
        informe.append({'id': ln['id'], 'escrito': ln['tts'], 'oido': oido, 'errores': errs})
        estado = 'OK ' if not errs else 'REV'
        print(f"[{estado}] {ln['id']:10s} | oído: {oido}")
        for e in errs:
            print('        ', e)
    json.dump(informe, open(f'{carpeta}/voz/auditoria_diccion.json', 'w'), ensure_ascii=False, indent=1)
    print('errores totales:', total_err)
    return informe

if __name__ == '__main__':
    audita(sys.argv[1], sys.argv[2].split(',') if len(sys.argv) > 2 else None)
