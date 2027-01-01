"""Arma build.py del reel de la pensión a partir del motor de reel_papeleta (se corre una vez)."""
old = open('../reel_papeleta/build.py').read()
doc_old = old[:old.index('import json, os')]
doc_new = '''"""Reel 2 del viernes 1-ene-2027 — «Error que cuesta caro» con pestañas hoy / 3 días hábiles / después (familia, alimentos):
«Pagar la pensión de tu hijo en efectivo y sin recibo te puede costar S/ 6 000». Historia ilustrativa de Raúl: el juez ordenó abrir una
cuenta de ahorros solo para la pensión (art. 566 CPC); él paga en la mano y sin recibo; liquidación de pensiones e intereses (art. 568 CPC,
traslado al obligado por 3 días; días hábiles por los arts. 141 y 147); la prueba del pago es de quien dice que pagó (art. 1229 CC);
si no paga lo aprobado: copias al fiscal (art. 566-A CPC), omisión de asistencia familiar (art. 149 CP) y REDAM (Ley 28970).
Motor: el de reel_papeleta (HTML + seek(t) + Playwright), escenas nuevas. Uso: python3 build.py audio | html | preview t1,t2,... | frames [hilos]
"""
'''
s = old.replace(doc_old, doc_new)
a = s.index('GAP = {'); b = s.index('def silabas(s):')
s = s[:a] + open('subs_pension.py').read() + '\n' + s[b:]
a = s.index("TABS = [('HOY'"); b = s.index('CNTS = []')
s = s[:a] + open('escenas_pension.py').read() + '\n' + s[b:]
reemplazos = [
    ("FIJO = {'L15': {1: 2.72}, 'L16': {1: 1.38, 2: 4.95}}", "FIJO = {'L17': {1: 2.72}, 'L18': {1: 1.38, 2: 4.95}}"),
    ("round(E['L17'] + 0.3, 3)", "round(E['L19'] + 0.3, 3)"),
    ("print('audio ok; voz termina en', E['L17'])", "print('audio ok; voz termina en', E['L19'])"),
    ("g = CHT['L16'][1]", "g = CHT['L18'][1]"),
    ("wa = [g[0], S['L16'] + 2.66, S['L16'] + 3.49, S['L17'] - 0.2]", "wa = [g[0], S['L18'] + 2.66, S['L18'] + 3.49, S['L19'] - 0.2]"),
    ("html_doc(); print('html ok', len(ELS), 'elementos; fin voz', E['L17'])", "html_doc(); print('html ok', len(ELS), 'elementos; fin voz', E['L19'])"),
    ('<span>Envíaselo a quien maneja</span>', '<span>Envíaselo a quien paga pensión</span>'),
    ("case 'stamp':op*=eo(pi*2.2);sc*=1+(1-eo(pi))*1.1;break;", "case 'stamp':op*=eo(pi*2.2);sc*=1+(1-eo(pi))*1.1;break;case 'stamp2':op*=eo(pi*2.2);sc*=1+(1-eo(pi))*0.45;break;"),
]
for x, y in reemplazos:
    assert x in s, x
    s = s.replace(x, y)
open('build.py', 'w').write(s)
print('build.py ok', len(s))
