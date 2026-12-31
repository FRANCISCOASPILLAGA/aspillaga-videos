"""Arma build.py del reel del pasaje a partir del motor de reel_visitas (se corre una vez)."""
old = open('../reel_visitas/build.py').read()
doc_old = old[:old.index('import json, os')]
doc_new = '''"""Reel 2 del jueves 31-dic-2026 — «Diálogo partido» con pestañas hoy / 15 días hábiles / después (consumidor):
«Si tienes que cambiar la fecha de tu pasaje de bus, no pagues esa penalidad todavía». Historia ilustrativa de Carmen:
aviso con 24 horas de anticipación o más (art. 66.7 del Código de Protección y Defensa del Consumidor), Libro de Reclamaciones
(15 días hábiles, art. 24.1, Ley 31435) e Indecopi. Motor: el de reel_visitas (HTML + seek(t) + Playwright), escenas nuevas.
Uso: python3 build.py audio | html | preview t1,t2,... | frames [hilos]
"""
'''
s = old.replace(doc_old, doc_new)
a = s.index('GAP = {'); b = s.index('def silabas(s):')
s = s[:a] + open('subs_pasaje.py').read() + '\n' + s[b:]
fijo_old = "FIJO = {'L03': {1: 3.40}, 'L09': {1: 2.84}, 'L16': {1: 3.59}, 'L17': {1: 1.38, 2: 4.95}}"
assert fijo_old in s
s = s.replace(fijo_old, "FIJO = {'L15': {1: 2.72}, 'L16': {1: 1.38, 2: 4.95}}")
for x, y in [("round(E['L18'] + 0.3, 3)", "round(E['L17'] + 0.3, 3)"),
             ("cambio = S['L11'] - 0.3", "cambio = S['L07'] - 0.3"),
             ("print('audio ok; voz termina en', E['L18'])", "print('audio ok; voz termina en', E['L17'])"),
             ("g = CHT['L17'][1]", "g = CHT['L16'][1]"),
             ("wa = [g[0], S['L17'] + 2.66, S['L17'] + 3.49, S['L18'] - 0.2]", "wa = [g[0], S['L16'] + 2.66, S['L16'] + 3.49, S['L17'] - 0.2]"),
             ("print('html ok', len(ELS), 'elementos; fin voz', E['L18'])", "print('html ok', len(ELS), 'elementos; fin voz', E['L17'])"),
             ("<span>Envíalo a quien lo necesite</span>", "<span>Envíaselo a quien viaja</span>")]:
    assert x in s, x
    s = s.replace(x, y)
ic_new = ''' 'termometro': '<svg viewBox="0 0 120 120"><rect x="50" y="10" width="20" height="74" rx="10" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="56" y="36" width="8" height="52" rx="4" fill="#E5484D"/><circle cx="60" cy="94" r="16" fill="#E5484D" stroke="#0F1D3A" stroke-width="5"/><path d="M76 28h12M76 44h12M76 60h12" stroke="#0F1D3A" stroke-width="4" stroke-linecap="round"/></svg>',
 'bus': '<svg viewBox="0 0 120 120"><rect x="10" y="26" width="100" height="62" rx="14" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="10" y="66" width="100" height="10" fill="#17707A"/><g fill="#26406E"><rect x="20" y="36" width="16" height="20" rx="3"/><rect x="40" y="36" width="16" height="20" rx="3"/><rect x="60" y="36" width="16" height="20" rx="3"/></g><rect x="84" y="36" width="16" height="40" rx="3" fill="#9CC9E6"/><circle cx="32" cy="90" r="11" fill="#1E293B"/><circle cx="88" cy="90" r="11" fill="#1E293B"/></svg>',
 'busx': '<svg viewBox="0 0 120 120"><rect x="6" y="40" width="96" height="58" rx="14" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="6" y="78" width="96" height="9" fill="#17707A"/><g fill="#26406E"><rect x="16" y="50" width="15" height="18" rx="3"/><rect x="35" y="50" width="15" height="18" rx="3"/><rect x="54" y="50" width="15" height="18" rx="3"/></g><rect x="78" y="50" width="15" height="36" rx="3" fill="#9CC9E6"/><circle cx="28" cy="100" r="10" fill="#1E293B"/><circle cx="82" cy="100" r="10" fill="#1E293B"/><circle cx="92" cy="30" r="24" fill="#E5484D" stroke="#FFFFFF" stroke-width="4"/><path d="M82 20l20 20M102 20L82 40" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round"/></svg>',
 'endoso': '<svg viewBox="0 0 120 120"><rect x="6" y="38" width="66" height="44" rx="8" fill="#FFD24A" stroke="#0F1D3A" stroke-width="4"/><path d="M52 38v44" stroke="#0F1D3A" stroke-width="3" stroke-dasharray="5 4"/><text x="29" y="66" font-size="15" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#0F1D3A">BUS</text><path d="M76 60h16" stroke="#1A9E4B" stroke-width="7" stroke-linecap="round"/><path d="M86 50l10 10-10 10" stroke="#1A9E4B" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="106" cy="44" r="9" fill="#D29A70" stroke="#0F1D3A" stroke-width="3"/><path d="M95 78a11 11 0 0 1 22 0v8H95z" fill="#5E7F2E" stroke="#0F1D3A" stroke-width="3"/></svg>',
 'indecopi': '<svg viewBox="0 0 120 120"><path d="M8 44L60 12l52 32z" fill="#B3192B" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="14" y="44" width="92" height="56" fill="#F4F7FB" stroke="#0F1D3A" stroke-width="4"/><rect x="19" y="51" width="82" height="17" rx="3" fill="#0F1D3A"/><text x="60" y="64" font-size="12.5" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#FFFFFF">INDECOPI</text><g fill="#9AA6B8"><rect x="24" y="74" width="10" height="20"/><rect x="44" y="74" width="10" height="20"/><rect x="66" y="74" width="10" height="20"/><rect x="86" y="74" width="10" height="20"/></g><rect x="10" y="100" width="100" height="10" rx="3" fill="#0F1D3A"/></svg>',
 'reloj24': '<svg viewBox="0 0 120 120"><circle cx="60" cy="64" r="48" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="6"/><rect x="50" y="6" width="20" height="12" rx="4" fill="#0F1D3A"/><text x="60" y="84" font-size="50" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#C8453B">24</text><path d="M60 22v8M102 64h-8M18 64h8" stroke="#0F1D3A" stroke-width="5" stroke-linecap="round"/></svg>',
}
'''
k = s.index("ICONOS_EXTRA = {"); k2 = s.index("\n}\n", k)
s = s[:k2] + '\n' + ic_new + s[k2 + 3:]
a = s.index('def split('); b = s.index('CNTS = []')
s = s[:a] + open('escenas_pasaje.py').read() + '\n' + s[b:]
open('build.py', 'w').write(s)
print('build.py ok', len(s))
