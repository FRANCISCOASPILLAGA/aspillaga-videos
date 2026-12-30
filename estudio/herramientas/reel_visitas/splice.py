"""Arma build.py a partir del motor de reel_contrato + las escenas de construir_visitas.py (se corre una vez)."""
old = open('../reel_contrato/build.py').read()
head = old[:old.index('GAP = {')]
head = head.replace('''"""Reel 1 del miércoles 30-dic-2026 — «Error que cuesta caro» (laboral): el contrato que «vence» el 31 de diciembre
y el plazo de 30 días hábiles para demandar por el despido. Motor: el de reel_ebriedad (HTML + seek(t) + Playwright).''',
'''"""Reel 2 del miércoles 30-dic-2026 — «Diálogo partido» (familia): «Mi ex no me deja ver a mis hijos en Año Nuevo».
Historia ilustrativa de Andrés: la pensión y las visitas no se cambian una por otra; qué sí hacer (constatación policial y pedir
al juez que haga cumplir la sentencia). Motor: el de reel_contrato (HTML + seek(t) + Playwright), con escenas a media pantalla.''')
gap = open('gap_ch.py').read()
sub = old[old.index('def silabas(s):'):old.index('# ---------------------------------------------------------------- audio')]
sub = sub.replace("FIJO = {'L16': {1: 1.38, 2: 4.95}}", "FIJO = {'L03': {1: 3.40}, 'L09': {1: 2.84}, 'L16': {1: 3.59}, 'L17': {1: 1.38, 2: 4.95}}")
sub = sub.replace("round(E['L17'] + 0.3, 3)", "round(E['L18'] + 0.3, 3)")
sub += '''def fr(i, k, f):
    a, b = CHT[i][k]
    return a + f * (b - a)

'''
aud = old[old.index('# ---------------------------------------------------------------- audio'):old.index('# ---------------------------------------------------------------- HTML')]
aud = aud.replace("cambio = S['L08'] - 0.3", "cambio = S['L11'] - 0.3")
aud = aud.replace("print('audio ok; voz termina en', E['L17'])", "print('audio ok; voz termina en', E['L18'])")
hh = old[old.index('# ---------------------------------------------------------------- HTML'):old.index('def construir():')]
rest = old[old.index('CNTS = []'):]
for a, b in [("<span>Envíalo a quien trabaja con contrato</span>", "<span>Envíalo a quien lo necesite</span>"),
             ("g = CHT['L16'][1]", "g = CHT['L17'][1]"),
             ("wa = [g[0], S['L16'] + 2.66, S['L16'] + 3.49, S['L17'] - 0.2]", "wa = [g[0], S['L17'] + 2.66, S['L17'] + 3.49, S['L18'] - 0.2]"),
             ("print('html ok', len(ELS), 'elementos; fin voz', E['L17'])", "print('html ok', len(ELS), 'elementos; fin voz', E['L18'])"),
             ("<span>CÓMO EVITARLO</span>", "<span>LO QUE SÍ DEBES HACER</span>")]:
    assert a in rest, a
    rest = rest.replace(a, b)
cons = open('construir_visitas.py').read()
open('build.py', 'w').write(head + gap + '\n' + sub + aud + hh + cons + '\n' + rest)
print('build.py ok')
