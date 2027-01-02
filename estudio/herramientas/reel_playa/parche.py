"""Arma build.py del reel de la playa a partir del motor de reel_pension (se corre una vez)."""
old = open('../reel_pension/build.py').read()
doc_old = old[:old.index('import json, os')]
doc_new = '''"""Reel 3 del viernes 1-ene-2027 — «Tema del día» con pestañas hoy / mañana / si sigue (constitucional: acceso libre a las playas):
«Si en la playa te dicen que es privada y que no puedes pasar». Historia ilustrativa de Martín, Lucía y su hijo frente al vigilante
de un condominio. Base: Ley 26856, arts. 1 y 4; D. S. 050-2006-EF, arts. 3, 27, 28 y 29; Constitución, art. 2.11; Ley 31307, art. 33.7.
Motor: el de reel_pension (HTML + seek(t) + Playwright), escenas nuevas. Uso: python3 build.py audio | html | preview t1,t2,... | frames [hilos]
"""
'''
s = old.replace(doc_old, doc_new)
a = s.index('GAP = {'); b = s.index('def silabas(s):')
s = s[:a] + open('subs_playa.py').read() + '\n' + s[b:]
a = s.index("TABS = [('HOY'"); b = s.index('CNTS = []')
s = s[:a] + open('escenas_playa.py').read() + '\n' + s[b:]
reemplazos = [
    ('<span>Envíaselo a quien paga pensión</span>', '<span>Envíaselo a quien va a la playa</span>'),
]
for x, y in reemplazos:
    assert x in s, x
    s = s.replace(x, y)
open('build.py', 'w').write(s)
print('build.py ok', len(s))
