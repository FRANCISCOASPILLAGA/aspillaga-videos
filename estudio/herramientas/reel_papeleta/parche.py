"""Arma build.py del reel de la papeleta a partir del motor de reel_pasaje (se corre una vez)."""
old = open('../reel_pasaje/build.py').read()
doc_old = old[:old.index('import json, os')]
doc_new = '''"""Reel 3 del jueves 31-dic-2026 — «Error que cuesta caro» con pestañas hoy / 5 días hábiles / después (administrativo, tránsito):
«Esta papeleta de Año Nuevo puede costarte S/ 77,52 o S/ 456». Historia ilustrativa de Óscar: papeleta G.40 (zona rígida),
pago con descuento del art. 336.1.1 del Reglamento Nacional de Tránsito (17 % en 5 días hábiles; 33 % desde el sexto día hábil y hasta
antes de la resolución de sanción), pago = reconocimiento (336.1.2), descargo en 5 días hábiles (336.3), UIT al pagar (311.3; UIT 2027 S/ 5 700).
Motor: el de reel_pasaje (HTML + seek(t) + Playwright), escenas nuevas. Uso: python3 build.py audio | html | preview t1,t2,... | frames [hilos]
"""
'''
s = old.replace(doc_old, doc_new)
a = s.index('GAP = {'); b = s.index('def silabas(s):')
s = s[:a] + open('subs_papeleta.py').read() + '\n' + s[b:]
a = s.index('def split('); b = s.index('CNTS = []')
s = s[:a] + open('escenas_papeleta.py').read() + '\n' + s[b:]
assert '<span>Envíaselo a quien viaja</span>' in s
s = s.replace('<span>Envíaselo a quien viaja</span>', '<span>Envíaselo a quien maneja</span>')
open('build.py', 'w').write(s)
print('build.py ok', len(s))
