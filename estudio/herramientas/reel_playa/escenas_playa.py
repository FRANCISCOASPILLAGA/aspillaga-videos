TABS = [('HOY', 'en la arena'), ('MAÑANA', 'denuncia'), ('PASADO', '<small style="font-size:20px">si sigue · hábeas corpus</small>')]

IC_DOC = '<svg viewBox="0 0 120 120"><path d="M26 10h50l22 22v78H26z" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M76 10v22h22" fill="#E2E8F0" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M40 52h44M40 68h44M40 84h30" stroke="#9AA6B8" stroke-width="6" stroke-linecap="round"/></svg>'
IC_BANCO = '<svg viewBox="0 0 120 120"><path d="M10 44L60 14l50 30z" fill="#1F3358" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="16" y="44" width="88" height="10" fill="#0F1D3A"/><g fill="#9AA6B8"><rect x="24" y="58" width="12" height="36"/><rect x="46" y="58" width="12" height="36"/><rect x="68" y="58" width="12" height="36"/><rect x="88" y="58" width="12" height="36"/></g><rect x="12" y="96" width="96" height="12" rx="3" fill="#0F1D3A"/><circle cx="60" cy="32" r="7" fill="#FFD24A"/></svg>'
IC_MUNI = '<svg viewBox="0 0 120 120"><rect x="16" y="40" width="88" height="68" fill="#F4EEE2" stroke="#0F1D3A" stroke-width="5"/><path d="M10 44L60 18l50 26z" fill="#C8453B" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="50" y="76" width="20" height="32" fill="#1F3358"/><g fill="#7EC8F2"><rect x="26" y="56" width="16" height="14"/><rect x="78" y="56" width="16" height="14"/><rect x="26" y="82" width="16" height="14"/><rect x="78" y="82" width="16" height="14"/></g><rect x="58" y="2" width="4" height="20" fill="#0F1D3A"/><rect x="62" y="2" width="22" height="12" fill="#D91023"/><rect x="69" y="2" width="7" height="12" fill="#fff"/></svg>'
IC_ANCLA = '<svg viewBox="0 0 120 120"><circle cx="60" cy="22" r="11" fill="none" stroke="#1F3358" stroke-width="7"/><path d="M60 33v70" stroke="#1F3358" stroke-width="9" stroke-linecap="round"/><path d="M38 50h44" stroke="#1F3358" stroke-width="8" stroke-linecap="round"/><path d="M18 74c4 22 22 32 42 32s38-10 42-32" fill="none" stroke="#1F3358" stroke-width="8" stroke-linecap="round"/><path d="M10 80l8-12 10 10zM110 80l-8-12-10 10z" fill="#1F3358"/></svg>'
IC_CAM = '<svg viewBox="0 0 120 120"><rect x="12" y="34" width="96" height="66" rx="14" fill="#1F3358" stroke="#0F1D3A" stroke-width="4"/><rect x="40" y="22" width="40" height="18" rx="6" fill="#1F3358"/><circle cx="60" cy="67" r="22" fill="#7EC8F2" stroke="#FFFFFF" stroke-width="6"/><circle cx="94" cy="48" r="6" fill="#E5484D"/></svg>'
XMINI = '<svg viewBox="0 0 40 40" width="26" height="26"><circle cx="20" cy="20" r="18" fill="#E5484D"/><path d="M13 13l14 14M27 13L13 27" stroke="#fff" stroke-width="5" stroke-linecap="round"/></svg>'


def tab_html(lb, sb, est=''):
    return f'<div class="tab{(" " + est) if est else ""}"><b>{lb}</b><span>{sb}</span></div>'


def cartel_privado(f1=40, f2=24):
    return ('<div style="width:100%;height:100%;background:#FFFFFF;border:7px solid #E5484D;border-radius:16px;display:flex;flex-direction:column;'
            'align-items:center;justify-content:center;box-shadow:0 10px 24px #0008;font-family:InterBlack;color:#E5484D;text-align:center">'
            f'<div style="font-size:{f1}px;line-height:1">PLAYA PRIVADA</div><div style="font-family:Poppins;font-weight:700;font-size:{f2}px;color:#0F1D3A;margin-top:6px">SOLO PROPIETARIOS</div></div>')


def perfil_playa():
    """corte de la playa: mar, línea de alta marea y la franja de 50 m sobre la arena (sin la cota, que entra aparte)"""
    olas = ''.join(f'<path d="M{x} {y} q20 -9 40 0 t40 0" stroke="#FFFFFF" stroke-width="4" fill="none" opacity=".6" stroke-linecap="round"/>' for x, y in [(30, 250), (140, 280), (60, 320), (190, 340), (100, 360)])
    return f'''<svg viewBox="0 0 1000 400" width="100%" height="100%"><defs><linearGradient id="pm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B7FB0"/><stop offset="1" stop-color="#46B7D9"/></linearGradient></defs>
<rect width="1000" height="400" rx="26" fill="#CFEAFB"/>
<path d="M0 226 H330 L330 400 H0 Z" fill="url(#pm)"/>{olas}
<path d="M330 226 Q500 204 1000 170 V400 H330 Z" fill="#F2DFB0"/>
<path d="M330 226 Q500 204 760 186 V400 H330 Z" fill="#FFD24A" opacity=".45"/>
<path d="M330 90 V400" stroke="#0F1D3A" stroke-width="5" stroke-dasharray="14 10"/>
<rect x="60" y="44" width="280" height="44" rx="10" fill="#0F1D3A"/><text x="200" y="74" font-family="Poppins" font-weight="700" font-size="22" fill="#FFFFFF" text-anchor="middle">línea de alta marea</text>
<path d="M760 120 V400" stroke="#0F1D3A" stroke-width="4" stroke-dasharray="10 10" opacity=".6"/>
<rect x="0" y="0" width="1000" height="400" rx="26" fill="none" stroke="#FFD24A" stroke-width="6"/></svg>'''


def cota_50():
    return '''<svg viewBox="0 0 1000 400" width="100%" height="100%">
<path d="M346 150 H744" stroke="#0F1D3A" stroke-width="7"/><path d="M330 150 l24 -14 v28 z M760 150 l-24 -14 v28 z" fill="#0F1D3A"/>
<rect x="440" y="62" width="210" height="104" rx="14" fill="#0F1D3A" stroke="#FFD24A" stroke-width="4"/>
<text x="545" y="114" font-family="InterBlack" font-size="46" fill="#FFD24A" text-anchor="middle">50 m</text>
<text x="545" y="148" font-family="Poppins" font-weight="700" font-size="22" fill="#FFFFFF" text-anchor="middle">como mínimo</text>
<rect x="405" y="262" width="280" height="56" rx="14" fill="#1A9E4B"/><text x="545" y="300" font-family="Poppins" font-weight="700" font-size="30" fill="#FFFFFF" text-anchor="middle">USO PÚBLICO</text></svg>'''


def costa():
    """vista desde arriba: mar, arena, condominios y dos vías de acceso libre"""
    bloques = ''
    for x0, x1 in [(0, 110), (210, 470), (530, 790), (890, 1000)]:
        bloques += f'<rect x="{x0 + 8}" y="300" width="{x1 - x0 - 16}" height="150" rx="10" fill="#F4EEE2" stroke="#B9A98C" stroke-width="4"/>'
        bloques += ''.join(f'<rect x="{xx}" y="{yy}" width="34" height="26" rx="4" fill="#9FD3EE"/>' for xx in range(x0 + 24, x1 - 40, 54) for yy in (324, 384))
    vias = ''.join(f'<rect x="{x}" y="290" width="88" height="200" fill="#6B7280"/><path d="M{x + 44} 300 V486" stroke="#FFFFFF" stroke-width="5" stroke-dasharray="16 12"/>' for x in (116, 796))
    olas = ''.join(f'<path d="M{x} {y} q24 -10 48 0 t48 0" stroke="#FFFFFF" stroke-width="4" fill="none" opacity=".6" stroke-linecap="round"/>' for x, y in [(40, 60), (300, 90), (560, 56), (820, 86), (160, 120), (680, 124)])
    return f'''<svg viewBox="0 0 1000 500" width="100%" height="100%"><defs><linearGradient id="cm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B7FB0"/><stop offset="1" stop-color="#46B7D9"/></linearGradient></defs>
<rect width="1000" height="500" rx="26" fill="#E3D2AC"/><path d="M0 26 Q0 0 26 0 H974 Q1000 0 1000 26 V160 H0 Z" fill="url(#cm)"/>{olas}
<path d="M0 150 Q250 170 500 154 T1000 160 V290 H0 Z" fill="#F2DFB0"/>{bloques}{vias}
<rect x="0" y="0" width="1000" height="500" rx="26" fill="none" stroke="#FFD24A" stroke-width="6"/></svg>'''


def cota_1000():
    return '''<svg viewBox="0 0 1000 500" width="100%" height="100%">
<path d="M176 470 H824" stroke="#FFD24A" stroke-width="8"/><path d="M160 470 l26 -16 v32 z M840 470 l-26 -16 v32 z" fill="#FFD24A"/>
<rect x="370" y="420" width="260" height="70" rx="14" fill="#0F1D3A" stroke="#FFD24A" stroke-width="4"/>
<text x="500" y="469" font-family="InterBlack" font-size="44" fill="#FFD24A" text-anchor="middle">1 000 m</text></svg>'''


def acceso_tags():
    return '''<svg viewBox="0 0 1000 500" width="100%" height="100%">
<rect x="50" y="196" width="220" height="56" rx="14" fill="#1A9E4B" stroke="#FFFFFF" stroke-width="4"/><text x="160" y="234" font-family="Poppins" font-weight="700" font-size="26" fill="#FFFFFF" text-anchor="middle">ACCESO LIBRE</text>
<rect x="730" y="196" width="220" height="56" rx="14" fill="#1A9E4B" stroke="#FFFFFF" stroke-width="4"/><text x="840" y="234" font-family="Poppins" font-weight="700" font-size="26" fill="#FFFFFF" text-anchor="middle">ACCESO LIBRE</text>
<path d="M160 252 V290 M840 252 V290" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round"/></svg>'''


def flujo_oro(ic, tit, sub):
    return (f'<div class="flujo" style="border-color:#FFD24A"><span class="fi">{ic}</span><div><b style="font-size:34px">{tit}</b>'
            f'<span>{sub}</span></div></div>')


def construir():
    ELS.clear(); SFX.clear(); CNTS.clear()
    fin = TOTAL
    W_ = 0.32   # el whoosh empieza antes del corte seco
    PIE = 1012
    # ---------- elementos fijos
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Historia ilustrativa · Tema del día · Constitucional</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)

    # ---------- ESCENA A: gancho («es privada, no puedes pasar» vs. uso público) + pestañas + candado
    a0, a1 = COVER, S['L03'] - 0.16
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='540px 700px')
    el('A_bg', img('bg_reja.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_ma', img('martin_preocupada.png'), char('martin_preocupada.png', 250, PIE, 640), a0, a1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camA', z=6)
    el('A_vi', img('vigilante_alto.png'), char('vigilante_alto.png', 850, PIE, 620), a0, a1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camA', z=6)
    el('A_q', '<div class="hook hook2"><b>«ES PRIVADA, NO PUEDES PASAR»</b></div>', 'left:40px;top:14px;width:1000px;height:130px;', T0, S['L02'] - 0.1, 'punch', 0.35, 'fade', 0.2, z=9)
    t_p1 = T0 + 0.6; t_p2 = T0 + 1.1
    el('A_p1', '<div class="precio r"><b style="font-size:52px">«PRIVADA»</b><span>te dicen en la playa</span></div>', 'left:40px;top:222px;width:450px;height:160px;', t_p1, a1, 'pop', 0.3, 'none', 0.1, z=8)
    el('A_o', '<div class="ocirc" style="font-size:50px">≠</div>', 'left:500px;top:262px;width:80px;height:80px;', t_p2 - 0.25, a1, 'pop', 0.25, 'none', 0.1, z=9)
    el('A_p2', '<div class="precio v"><b style="font-size:48px;color:#4ADE80">USO PÚBLICO</b><span>dice la ley</span></div>', 'left:590px;top:222px;width:450px;height:160px;', t_p2, a1, 'pop', 0.3, 'none', 0.1, loop='beat', z=8)
    SFX.extend([(T0, 'pop', 0.8), (t_p1, 'sello', 0.45), (t_p2 - 0.25, 'pop', 0.5), (t_p2, 'ding', 0.4)])
    t_mt = T0 + 1.6
    el('A_mt', '<div class="minitabs" style="justify-content:flex-start"><i>HOY</i><i>MAÑANA</i><i>PASADO</i></div>', 'left:40px;top:404px;width:520px;height:66px;', t_mt, a1, 'up', 0.3, 'none', 0.1, z=8)
    SFX.append((t_mt, 'pop', 0.6))
    t_cp = fr('L01', 1, 0.2)
    el('A_cp', cartel_privado(32, 20), 'left:392px;top:560px;width:248px;height:100px;', t_cp, a1, 'pop', 0.3, 'none', 0.1, parent='camA', z=7)
    t_td = fr('L01', 1, 0.6)
    el('A_td', '<div class="sellito" style="font-size:32px;background:#FFD24A;color:#0F1D3A;border-color:#0F1D3A">TEMA DEL DÍA</div>', 'left:620px;top:394px;width:420px;height:74px;', t_td, a1, 'stamp2', 0.3, 'none', 0.1, rot=-3, z=8)
    SFX.extend([(t_cp, 'flip', 0.45), (t_td, 'sello', 0.5)])
    lk = ('<div class="lockh"><div class="lkic">' + LOCK_C + '</div><div class="lktx"><span>AL FINAL TE DIGO</span>'
          '<b style="font-size:40px;line-height:1.05">QUÉ HACER SI TE<br>CIERRAN EL PASO</b></div></div>')
    el('A_lock', lk, 'left:140px;top:14px;width:800px;height:190px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: viernes 1 de enero de 2027: Martín y Lucía llevan a su hijo a la playa
    b0, b1 = S['L03'] - 0.16, S['L04'] - 0.14
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.05, 0, 0, 0, 0], orig='600px 760px')
    el('B_bg', img('bg_playa.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_cal', calendario('viernes 1 de enero', '2027', 'Año Nuevo'), 'left:600px;top:24px;width:440px;height:236px;', b0 + 0.3, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(b0 + 0.1, 'whoosh', 0.5), (b0 + 0.3, 'flip', 0.35)])
    t_fa = ch('L03', 1) - 0.05
    el('B_ma', img('martin_feliz.png'), char('martin_feliz.png', 430, PIE, 630), t_fa, b1, 'left', 0.4, 'none', 0.1, loop='breath', parent='camB', z=6)
    el('B_lu', img('lucia_feliz.png'), char('lucia_feliz.png', 660, PIE, 620), t_fa + 0.12, b1, 'left', 0.4, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_ni', img('nino_feliz.png'), char('nino_feliz.png', 870, PIE, 620), t_fa + 0.24, b1, 'left', 0.4, 'none', 0.1, loop='breath', parent='camB', z=5)
    t_ch = fr('L03', 1, 0.75)
    el('B_chip', '<div class="chip oro2" style="font-size:32px">DÍA DE PLAYA EN FAMILIA</div>', 'left:40px;top:60px;width:540px;height:84px;', t_ch, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(t_fa, 'pop', 0.7), (t_ch, 'ding', 0.4)])

    # ---------- ESCENA C: frente a un condominio, el vigilante les cierra el paso: «Playa privada. Solo propietarios»
    c0, c1 = S['L04'] - 0.14, S['L06'] - 0.16
    SFX.append((c0 - W_, 'whoosh', 0.9))
    cam('camC', c0, c1, [c0, c1, 1.03, 1.07, 0, 0, 0, 0], orig='600px 760px')
    el('C_bg', img('bg_reja.png'), 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=1)
    el('C_ma', img('martin_preocupada.png'), char('martin_preocupada.png', 170, PIE, 630), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=6)
    el('C_lu', img('lucia_preocupada.png'), char('lucia_preocupada.png', 360, PIE, 610), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    el('C_ni', img('nino_triste.png'), char('nino_triste.png', 520, PIE, 610), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    t_vi = ch('L04', 1) - 0.05
    el('C_vi', img('vigilante_alto.png'), char('vigilante_alto.png', 870, PIE, 660), t_vi, c1, 'right', 0.35, 'none', 0.1, loop='breath', parent='camC', z=6)
    el('C_cp', cartel_privado(), 'left:280px;top:272px;width:320px;height:118px;', c0 + 0.2, c1, 'pop', 0.3, 'none', 0.1, parent='camC', z=7)
    el('C_se', '<div class="sellito rojo" style="font-size:36px">TE CIERRAN EL PASO</div>', 'left:40px;top:106px;width:540px;height:86px;', fr('L04', 1, 0.5), c1, 'stamp2', 0.3, 'none', 0.1, rot=-2, z=9)
    el('C_gl', '<div class="globo" style="font-size:36px">«Playa privada.<br>Solo propietarios».<i style="left:256px"></i></div>',
       'left:620px;top:270px;width:420px;height:150px;', S['L05'] - 0.05, c1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(c0 + 0.2, 'flip', 0.45), (t_vi, 'pop', 0.7), (fr('L04', 1, 0.5), 'sello', 0.5), (S['L05'] - 0.05, 'pop', 0.8)])

    # ---------- ESCENA D: muchas familias se dan media vuelta. Pero espera:
    d0, d1 = S['L06'] - 0.16, S['L07'] - 0.16
    SFX.append((d0 - W_, 'whoosh', 0.9))
    cam('camD', d0, d1, [d0, d1, 1.0, 1.04, 0, 0, 0, 0], orig='400px 760px')
    el('D_bg', img('bg_reja.png'), 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=1)
    el('D_ma', img('martin_triste.png'), char('martin_triste.png', 220, PIE, 640), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=6)
    el('D_lu', img('lucia_triste.png'), char('lucia_triste.png', 440, PIE, 620), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=5)
    el('D_ni', img('nino_triste.png'), char('nino_triste.png', 620, PIE, 620), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=5)
    el('D_vi', img('vigilante.png'), char('vigilante.png', 900, PIE, 660), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=5)
    el('D_mv', '<div class="chip rojo" style="font-size:40px">¿MEDIA VUELTA?</div>', 'left:40px;top:120px;width:500px;height:88px;', d0 + 0.15, d1, 'pop', 0.3, 'none', 0.1, z=8)
    t_pe = ch('L06', 1) - 0.02
    el('D_pe', '<div class="sellito verde" style="font-size:52px">¡PERO ESPERA!</div>', 'left:300px;top:250px;width:560px;height:110px;', t_pe, d1, 'stamp2', 0.3, 'none', 0.1, rot=-2, z=9)
    SFX.extend([(d0 + 0.15, 'pop', 0.7), (t_pe, 'sello', 0.55)])

    # ---------- ESCENA E1: en el Perú las playas son bienes de uso público (no se venden, nadie se adueña) + franja de 50 m
    e0, e1 = S['L07'] - 0.16, S['L09'] - 0.15
    SFX.append((e0 - W_, 'whoosh', 0.9))
    el('E_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', e0, e1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camE', e0, e1, [e0, e1, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('E_pe', '<div class="chip oro2">EN EL PERÚ</div>', 'left:40px;top:30px;width:330px;height:84px;', e0 + 0.05, e1, 'down', 0.3, 'none', 0.1, parent='camE', z=6)
    t_bu = S['L07'] + 0.3
    el('E_bu', '<div class="calc"><b style="font-size:62px">BIENES DE USO PÚBLICO</b><small style="font-size:28px">las playas del litoral</small></div>', 'left:40px;top:134px;width:1000px;height:170px;', t_bu, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    t_v1 = ch('L07', 1) + 0.03; t_v2 = fr('L07', 1, 0.5)
    el('E_v1', f'<div class="cmp si"><div class="cmpi">{OK}</div><b style="font-size:40px">NO SE VENDEN</b><span>son inalienables</span></div>', 'left:40px;top:324px;width:490px;height:230px;', t_v1, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    el('E_v2', f'<div class="cmp si"><div class="cmpi">{OK}</div><b style="font-size:40px">NADIE SE ADUEÑA</b><span>son imprescriptibles</span></div>', 'left:550px;top:324px;width:490px;height:230px;', t_v2, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    t_pf = S['L08'] + 0.05
    el('E_pf', perfil_playa(), 'left:40px;top:574px;width:1000px;height:400px;', t_pf, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    t_50 = fr('L08', 0, 0.74)
    el('E_50', cota_50(), 'left:40px;top:574px;width:1000px;height:400px;', t_50, e1, 'zoom', 0.3, 'none', 0.1, parent='camE', z=6)
    el('E_hl', '<div class="hlrow2"></div>', 'left:30px;top:124px;width:1020px;height:190px;', t_bu + 0.3, ch('L07', 1), 'zoom', 0.25, 'fade', 0.2, parent='camE', z=7)
    SFX.extend([(e0 + 0.05, 'pop', 0.7), (t_bu, 'flip', 0.5), (t_v1, 'pop', 0.8), (t_v2, 'pop', 0.8), (t_pf, 'whoosh', 0.5), (t_50, 'ding', 0.45)])

    # ---------- ESCENA E2: Francisco en el Estudio: D. S. 050-2006-EF, art. 3 (el ingreso y uso de las playas es libre)
    f0, f1 = S['L09'] - 0.15, S['L10'] - 0.15
    SFX.append((f0 - W_, 'whoosh', 0.9))
    cam('camE2', f0, f1, [f0, f1, 1.0, 1.04, 0, 0, 0, 0], orig='800px 700px')
    el('E2_bg', img('bg_estudio.png'), 'left:0;top:0;width:1080px;height:1060px;', f0, f1, 'none', 0.1, 'none', 0.1, parent='camE2', z=1)
    el('E2_fr', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 810, PIE, 740), f0, f1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camE2', z=5)
    el('E2_pl', f'<div class="placa"><img src="{LOGO}" style="width:250px"><div style="font-size:17px">Abog. Francisco Aspillaga Muñoz</div></div>',
       'left:690px;top:22px;width:330px;height:132px;', f0, f1, 'down', 0.3, 'none', 0.1, z=7)
    t_ley = fr('L09', 0, 0.3)
    el('E2_ley', '<div class="ley"><div class="lh2">REGLAMENTO · ART. 3</div>'
       '<div class="lq" style="font-size:32px">«El ingreso y uso de las playas es libre, salvo en los casos expresamente señalados en la Ley».</div></div>',
       'left:40px;top:150px;width:600px;height:330px;', t_ley, f1, 'pop', 0.3, 'none', 0.1, z=7)
    t_lp = ch('L09', 1) + 0.2
    el('E2_lp', '<div class="calc"><small>En palabras simples:</small><span style="font-size:38px">Entrar y usar la playa<br>es libre</span></div>',
       'left:40px;top:506px;width:600px;height:210px;', t_lp, f1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.extend([(f0 + 0.1, 'pop', 0.5), (t_ley, 'flip', 0.5), (t_lp, 'pop', 0.8)])

    # ---------- ESCENA E3: Ley 26856, art. 4: por lo menos cada 1 000 m, una vía de acceso libre a la playa
    x0, x1 = S['L10'] - 0.15, S['L11'] - 0.15
    SFX.append((x0 - W_, 'whoosh', 0.9))
    el('X_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', x0, x1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camX', x0, x1, [x0, x1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 500px')
    el('X_ley', '<div class="chip oro2">LEY 26856 · ART. 4</div>', 'left:40px;top:30px;width:420px;height:84px;', x0 + 0.05, x1, 'down', 0.3, 'none', 0.1, parent='camX', z=6)
    el('X_co', costa(), 'left:40px;top:140px;width:1000px;height:500px;', x0 + 0.15, x1, 'pop', 0.3, 'none', 0.1, parent='camX', z=5)
    t_mil = fr('L10', 0, 0.62)
    el('X_mil', cota_1000(), 'left:40px;top:140px;width:1000px;height:500px;', t_mil, x1, 'zoom', 0.3, 'none', 0.1, parent='camX', z=6)
    t_ac = fr('L10', 1, 0.35)
    el('X_ac', acceso_tags(), 'left:40px;top:140px;width:1000px;height:500px;', t_ac, x1, 'pop', 0.3, 'none', 0.1, parent='camX', z=7)
    t_ca = fr('L10', 1, 0.7)
    el('X_ca', '<div class="calc"><b style="font-size:60px">1 ACCESO LIBRE</b><small style="font-size:28px">por lo menos cada 1&nbsp;000 metros</small></div>', 'left:140px;top:676px;width:800px;height:170px;', t_ca, x1, 'pop', 0.3, 'none', 0.1, parent='camX', z=6)
    SFX.extend([(x0 + 0.05, 'pop', 0.6), (x0 + 0.15, 'flip', 0.4), (t_mil, 'ding', 0.45), (t_ac, 'pop', 0.8), (t_ca, 'pop', 0.8)])

    # ---------- PESTAÑAS «hoy / mañana / si sigue» (formato hoy, mañana y pasado)
    g0 = S['L11'] - 0.15
    h0 = S['L12'] - 0.15
    i0 = S['L14'] - 0.15
    j0 = S['L16'] - 0.15
    k0 = S['L17'] - 0.25
    ton = [g0, h0, i0, j0]
    for i, (lb, sb) in enumerate(TABS):
        st = f'left:{40 + i * 342}px;top:236px;width:316px;height:106px;'
        if i > 0:
            el(f'tab{i}n', tab_html(lb, sb), st, g0, ton[i], 'pop', 0.3, 'none', 0.1, parent='root', z=61)
        el(f'tab{i}o', tab_html(lb, sb, 'on'), st, ton[i], ton[i + 1], 'pop' if i == 0 else 'punch', 0.3, 'none', 0.1, parent='root', z=61)
        el(f'tab{i}d', tab_html(lb, sb, 'done'), st, ton[i + 1], k0, 'none', 0.1, 'fade', 0.2, parent='root', z=61)
        SFX.append((ton[i], 'pop', 0.7 if i == 0 else 0.5))
        if i > 0:
            SFX.append((g0 + 0.12 * i, 'pop', 0.4))
        SFX.append((ton[i + 1], 'tick', 0.9))

    # ---------- ESCENA F: pestaña 1, HOY: hay salida; no discutas, busca el acceso público y graba
    fF = h0
    SFX.append((g0 - W_, 'whoosh', 0.9))
    el('F_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', g0, fF, 'none', 0.1, 'none', 0.1, z=1)
    cam('camF', g0, fF, [g0, fF, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    t_ti = fr('L11', 0, 0.62)
    el('F_sal', '<div class="sellito verde" style="font-size:52px">¡HAY SALIDA!</div>', 'left:190px;top:136px;width:700px;height:110px;', g0 + 0.1, t_ti, 'stamp2', 0.3, 'fade', 0.2, rot=-2, parent='camF', z=7)
    el('F_tit', '<div class="chip verde grande3" style="font-size:46px">NO DISCUTAS</div>', 'left:140px;top:130px;width:800px;height:110px;', t_ti, fF, 'down', 0.25, 'none', 0.1, parent='camF', z=6)
    el('F_ls', '<div class="lst k" style="padding:14px 30px"><div class="lsth">HOY:</div><div class="lsti"><i></i>Calma</div><div class="lsti"><i></i>Busca el acceso público</div><div class="lsti"><i></i>Graba lo que pasa</div></div>',
       'left:40px;top:270px;width:620px;height:290px;', t_ti + 0.2, fF, 'pop', 0.3, 'none', 0.1, parent='camF', z=5)
    for k, tt in enumerate((t_ti + 0.35, fr('L11', 1, 0.2), fr('L11', 1, 0.7))):
        el(f'F_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:72px;top:{338 + 60 * k}px;width:50px;height:50px;', tt, fF, 'pop', 0.25, 'none', 0.1, parent='camF', z=7)
        SFX.append((tt, 'tick', 1.0))
    el('F_ma', img('martin_cel.png'), char('martin_cel.png', 850, 1040, 620), g0, fF, 'up', 0.35, 'none', 0.1, loop='breath', parent='camF', z=6)
    t_cs = fr('L11', 1, 0.72)
    el('F_cs', f'<div class="consejo"><b>CONSEJO</b><span>Graba y toma fotos</span></div>', 'left:40px;top:590px;width:620px;height:140px;', t_cs, fF, 'up', 0.3, 'none', 0.1, parent='camF', z=6)
    SFX.extend([(g0 + 0.1, 'sello', 0.45), (t_ti, 'pop', 0.8), (t_ti + 0.2, 'pop', 0.7), (t_cs, 'pop', 0.6)])

    # ---------- ESCENA G: pestaña 2, MAÑANA: denúncialo ante la municipalidad; avisa a la SBN y a la Capitanía de Puerto
    gG = i0
    SFX.append((h0 - W_, 'whoosh', 0.9))
    el('G_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', h0, gG, 'none', 0.1, 'none', 0.1, z=1)
    cam('camG', h0, gG, [h0, gG, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('G_tit', f'<div class="chip verde grande3"><span class="ic">{IC_DOC}</span>DENÚNCIALO</div>', 'left:140px;top:130px;width:800px;height:100px;', h0 + 0.05, gG, 'down', 0.25, 'none', 0.1, parent='camG', z=6)
    t_mu = fr('L12', 0, 0.7)
    el('G_mu', flujo_oro(IC_MUNI, 'MUNICIPALIDAD', 'debe garantizar el libre ingreso<br>y, si falta, abrir el acceso'), 'left:40px;top:250px;width:640px;height:140px;', t_mu, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    el('G_hl', '<div class="hlrow2"></div>', 'left:30px;top:240px;width:660px;height:160px;', ch('L12', 1) + 0.05, E['L12'], 'zoom', 0.25, 'fade', 0.2, parent='camG', z=6)
    t_sb = fr('L13', 0, 0.75)
    el('G_sb', flujo_oro(IC_BANCO, 'SBN', 'Superintendencia Nacional<br>de Bienes Estatales'), 'left:40px;top:410px;width:640px;height:140px;', t_sb, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    t_ca = fr('L13', 1, 0.68)
    el('G_ca', flujo_oro(IC_ANCLA, 'CAPITANÍA DE PUERTO', 'de la DICAPI · Marina de Guerra'), 'left:40px;top:570px;width:640px;height:140px;', t_ca, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    t_cs2 = E['L13'] - 0.6
    el('G_cs', '<div class="consejo"><b>CONSEJO</b><span>Lleva tus fotos y videos</span></div>', 'left:40px;top:730px;width:640px;height:130px;', t_cs2, gG, 'up', 0.3, 'none', 0.1, parent='camG', z=6)
    el('G_ma', img('martin_denuncia.png'), char('martin_denuncia.png', 860, 1040, 610), h0, gG, 'up', 0.35, 'none', 0.1, loop='breath', parent='camG', z=6)
    SFX.extend([(h0 + 0.05, 'pop', 0.8), (t_mu, 'flip', 0.5), (t_sb, 'pop', 0.8), (t_ca, 'pop', 0.8), (t_cs2, 'pop', 0.6)])

    # ---------- ESCENA H: pestaña 3, SI SIGUE: puede proceder un hábeas corpus (derecho a transitar); con pruebas y abogado
    hH = j0
    SFX.append((i0 - W_, 'whoosh', 0.9))
    el('H_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', i0, hH, 'none', 0.1, 'none', 0.1, z=1)
    cam('camH', i0, hH, [i0, hH, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('H_tit', '<div class="chip rojo" style="font-size:38px">SI TE SIGUEN CERRANDO EL PASO</div>', 'left:90px;top:130px;width:900px;height:92px;', i0 + 0.05, hH, 'down', 0.25, 'none', 0.1, parent='camH', z=6)
    t_hc = fr('L14', 1, 0.66)
    el('H_hc', '<div class="pena"><b>HÁBEAS CORPUS</b><span style="font-weight:700;font-size:30px">protege tu derecho a transitar<br><small style="font-weight:500;font-size:24px;color:#4A5568">Constitución, arts. 2.11 y 200.1</small></span></div>',
       'left:40px;top:250px;width:660px;height:230px;', t_hc, hH, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_pp = fr('L14', 1, 0.3)
    el('H_pp', '<div class="chip azul" style="font-size:32px">SIN RAZÓN LEGAL: PUEDE PROCEDER</div>', 'left:40px;top:500px;width:660px;height:80px;', t_pp, hH, 'pop', 0.3, 'none', 0.1, parent='camH', z=6)
    t_tr = ch('L14', 2) + 0.05
    el('H_hl', '<div class="hlrow2"></div>', 'left:30px;top:240px;width:680px;height:250px;', t_tr, E['L14'], 'zoom', 0.25, 'fade', 0.2, parent='camH', z=6)
    t_cs3 = S['L15'] + 0.02
    el('H_cs', '<div class="consejo"><b>CONSEJO</b><span>Con tus pruebas<br>y con un abogado</span></div>', 'left:40px;top:606px;width:660px;height:150px;', t_cs3, hH, 'up', 0.3, 'none', 0.1, parent='camH', z=6)
    el('H_ma', img('martin_senala.png'), char('martin_senala.png', 870, 1040, 600), i0, hH, 'up', 0.35, 'none', 0.1, loop='breath', parent='camH', z=6)
    SFX.extend([(i0 + 0.05, 'pop', 0.8), (t_hc, 'sello', 0.5), (t_pp, 'pop', 0.8), (t_tr, 'ding', 0.3), (t_cs3, 'pop', 0.7)])

    # ---------- ESCENA I: como te prometí: calma, pruebas y denuncia. Porque la playa es de todos
    iI = k0
    t16 = ch('L16', 1) - 0.08
    SFX.append((j0 - W_, 'whoosh', 0.9))
    el('I_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', j0, t16, 'none', 0.1, 'none', 0.1, z=1)
    cam('camI', j0, t16, [j0, t16, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 560px')
    lko = ('<div class="lockh abierto"><div class="lkic">' + LOCK_O + '</div><div class="lktx"><span>COMO TE PROMETÍ:</span>'
           '<b style="font-size:34px;line-height:1.08">QUÉ HACER SI TE<br>CIERRAN EL PASO</b></div></div>')
    el('I_lk', lko, 'left:140px;top:128px;width:800px;height:180px;', j0 + 0.02, t16, 'pop', 0.35, 'fade', 0.2, parent='camI', z=6)
    for k, (tx, f) in enumerate((('CALMA', 0.46), ('PRUEBAS', 0.64), ('DENUNCIA', 0.82))):
        tt = fr('L16', 0, f)
        el(f'I_c{k}', f'<div class="cmp si"><div class="cmpi">{OK}</div><b style="font-size:40px">{tx}</b></div>', f'left:{40 + k * 340}px;top:360px;width:320px;height:250px;', tt, t16, 'pop', 0.22, 'fade', 0.2, parent='camI', z=5)
        SFX.append((tt, 'pop', 0.8))
    cam('camI2', t16, iI, [t16, iI, 1.0, 1.05, 0, 0, 0, 0], orig='540px 760px')
    el('I_bg', img('bg_playa.png'), 'left:0;top:0;width:1080px;height:1060px;', t16, iI, 'none', 0.1, 'none', 0.1, parent='camI2', z=1)
    el('I_ma', img('martin_feliz.png'), char('martin_feliz.png', 400, PIE, 630), t16, iI, 'up', 0.35, 'none', 0.1, loop='breath', parent='camI2', z=6)
    el('I_lu', img('lucia_feliz.png'), char('lucia_feliz.png', 630, PIE, 620), t16 + 0.1, iI, 'up', 0.35, 'none', 0.1, loop='breath', parent='camI2', z=5)
    el('I_ni', img('nino_feliz.png'), char('nino_feliz.png', 850, PIE, 620), t16 + 0.2, iI, 'up', 0.35, 'none', 0.1, loop='breath', parent='camI2', z=5)
    el('I_td', '<div class="chip verde" style="font-size:44px">LA PLAYA ES DE TODOS</div>', 'left:140px;top:130px;width:800px;height:96px;', t16 + 0.15, iI, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(j0 + 0.02, 'pop', 0.8), (j0 + 0.4, 'candado', 0.9), (t16, 'whoosh', 0.5), (t16 + 0.15, 'ding', 0.4)])

    refs = [(COVER, e0, 'Historia ilustrativa: nombres y hechos inventados'),
            (e0, S['L09'] + 0.08, 'Ley 26856, art. 1: las playas, bienes de uso público'),
            (S['L09'] + 0.08, x0, 'D. S. 050-2006-EF (reglamento de la Ley 26856), art. 3'),
            (x0, g0, 'Ley 26856, art. 4: vías de acceso a la playa'),
            (g0, h0, 'D. S. 050-2006-EF, art. 3: el ingreso es libre'),
            (h0, i0, 'D. S. 050-2006-EF, arts. 27, 28 y 29'),
            (i0, j0, 'Constitución, arts. 2.11 y 200.1 · Ley 31307, art. 33'),
            (j0, k0, 'Ley 26856 y su reglamento (D. S. 050-2006-EF)'),
            (k0, S['L18'] - 0.2, 'Información general; cada caso requiere evaluación')]
    for k, (a, b, tx) in enumerate(refs):
        el(f'ref{k}', f'<div class="ref">{tx}</div>', 'left:40px;top:1496px;width:1000px;height:54px;', a, b, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA N: el Estudio (los 3 abogados al decir el nombre)
    n0, n1 = k0, S['L18'] - 0.2
    SFX.append((n0 - W_, 'whoosh', 0.9))
    el('N_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1060px;', n0, fin, 'none', 0.1, 'none', 0.1, z=1)
    cam('camN', n0, n1, [n0, n1, 1.0, 1.07, 0, 0, 0, 0], z=3, orig='540px 760px')
    el('N_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:34px;width:700px;height:236px;', n0 + 0.1, fin, 'down', 0.45, 'none', 0.1, loop='breath', z=4)
    hG = 600
    el('N_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 250, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=6)
    el('N_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 830, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_chip1', '<div class="chip azul" style="font-size:36px">Te ayudamos a defender tu libre tránsito</div>', 'left:90px;top:290px;width:900px;height:74px;', ch('L17', 1) - 0.1, n1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.append((ch('L17', 1) - 0.1, 'pop', 0.9))

    # ---------- ESCENA O: WhatsApp, guardar, enviar y seguir
    o0 = n1
    hH2 = 420; piesH = 1040
    cam('camO', o0, fin, [o0, fin, 1.0, 1.03, 0, 0, 0, 0], z=4, orig='540px 1000px')
    el('O_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 330, piesH, hH2), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=5)
    el('O_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, piesH, hH2), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=6)
    el('O_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 750, piesH, hH2), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=5)
    el('O_wa', whatsapp(), 'left:110px;top:290px;width:860px;height:322px;', o0, S['L19'] - 0.2, 'pop', 0.4, 'none', 0.1, z=8)
    t_fl = ch('L18', 2, 1) - 0.45
    el('O_peru2', f'<div class="waperu2">Atendemos en todo el Perú {bandera(44)}</div>', 'left:110px;top:540px;width:860px;height:56px;', ch('L18', 2) - 0.05, S['L19'] - 0.2, 'fade', 0.3, 'none', 0.1, z=9)
    SFX.extend([(S['L18'] + 4.75, 'ding', 0.4), (t_fl, 'pop', 0.7)])
    el('O_cta', cta(), 'left:110px;top:292px;width:860px;height:262px;', S['L19'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', z=8)
    SFX.append((S['L19'] - 0.2, 'pop', 0.9))
    hl = 'width:100%;height:100%;border:6px solid #FFD24A;border-radius:22px;box-shadow:0 0 26px #FFD24A'
    el('O_hg', f'<div style="{hl}"></div>', 'left:190px;top:404px;width:245px;height:96px;', S['L19'] + 0.35, S['L19'] + 1.75, 'zoom', 0.2, 'fade', 0.2, loop='pulse', z=9)
    el('O_he', f'<div style="{hl}"></div>', 'left:448px;top:404px;width:460px;height:96px;', S['L19'] + 1.75, fr('L19', 1, 0.5), 'zoom', 0.2, 'fade', 0.2, loop='pulse', z=9)
    SFX.extend([(S['L19'] + 0.35, 'pop', 0.5), (S['L19'] + 1.75, 'pop', 0.5)])
    t_sig = fr('L19', 1, 0.5)
    t_tap = min(E['L19'] + 0.2, fin - 0.6)
    el('O_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:562px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', z=9)
    el('O_tap', '<div class="tap"></div>', 'left:500px;top:550px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, z=10)
    el('O_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:562px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, z=9)
    t_btn = min(E['L19'] + 0.32, fin - 0.5)
    el('O_btn', f'<div class="wabtn">{WAICO}<b>942&nbsp;437&nbsp;464</b></div>', 'left:220px;top:1318px;width:640px;height:104px;', t_btn, fin, 'pop', 0.35, 'none', 0.1, loop='pulse', parent='root', z=46)
    SFX.extend([(t_sig, 'pop', 0.8), (t_tap, 'pop', 0.9), (t_btn, 'ding', 0.18)])
