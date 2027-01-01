TABS = [('HOY', 'vie. 1 ene. 2027'), ('5 DÍAS', 'hábiles · 17&nbsp;%'), ('DESPUÉS', '33&nbsp;% → 100&nbsp;%')]

IC_CAM = '<svg viewBox="0 0 120 120"><rect x="10" y="34" width="100" height="70" rx="14" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="38" y="20" width="44" height="20" rx="6" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><circle cx="60" cy="69" r="22" fill="#6BE3FF" stroke="#0F1D3A" stroke-width="5"/><circle cx="60" cy="69" r="9" fill="#0F1D3A"/></svg>'
IC_RELOJ = '<svg viewBox="0 0 120 120"><circle cx="60" cy="66" r="46" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="6"/><rect x="50" y="6" width="20" height="12" rx="4" fill="#0F1D3A"/><path d="M60 66V36M60 66l20 12" stroke="#1A9E4B" stroke-width="8" stroke-linecap="round"/><circle cx="60" cy="66" r="6" fill="#0F1D3A"/></svg>'
IC_DOC = '<svg viewBox="0 0 120 120"><path d="M26 10h50l22 22v78H26z" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M76 10v22h22" fill="#E2E8F0" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M40 52h44M40 68h44M40 84h30" stroke="#9AA6B8" stroke-width="6" stroke-linecap="round"/></svg>'
IC_PAGO = '<svg viewBox="0 0 120 120"><rect x="10" y="30" width="100" height="64" rx="12" fill="#1A9E4B" stroke="#0F1D3A" stroke-width="5"/><circle cx="60" cy="62" r="18" fill="#FFFFFF"/><text x="60" y="71" font-size="26" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#1A9E4B">S/</text></svg>'


def tab_html(lb, sb, est=''):
    return f'<div class="tab{(" " + est) if est else ""}"><b>{lb}</b><span>{sb}</span></div>'


def papel():
    return ('<div class="papel"><div class="ph">PAPELETA DE INFRACCIÓN</div>'
            '<div class="pr"><span>Código</span>G.40</div>'
            '<div class="pd">Estacionar en zona prohibida<br>o rígida señalizada</div>'
            '<div class="pr"><span>Calificación</span>GRAVE</div>'
            '<div class="pr" style="border:0"><span>Puntos</span>25</div></div>')


def guantera():
    return ('<div class="guant"><div class="gh">LA GUANTERA</div>'
            '<svg viewBox="0 0 440 220" width="100%" height="200"><rect x="10" y="20" width="420" height="190" rx="28" fill="#2B2F36"/>'
            '<rect x="40" y="48" width="360" height="132" rx="18" fill="#15181D" stroke="#4A5260" stroke-width="6"/>'
            '<rect x="70" y="150" width="300" height="20" rx="8" fill="#0B0D10"/>'
            '<rect x="180" y="58" width="80" height="14" rx="7" fill="#8C96A6"/></svg></div>')


def fila(pct, monto, txt, cls):
    return f'<div class="fila2 {cls}"><div class="fp">{pct}</div><div class="fm"><b>{monto}</b><span>{txt}</span></div></div>'


def cal_enero():
    cab = ''.join(f'<div class="dh">{d}</div>' for d in 'LMMJVSD')
    c1 = '<div></div>' * 4 + '<div class="d n">1</div><div class="d n">2</div><div class="d n">3</div>'
    c2 = ''.join(f'<div class="d h">{d}</div>' for d in (4, 5, 6, 7)) + '<div class="d h ult">8</div><div class="d n">9</div><div class="d n">10</div>'
    return (f'<div class="calx"><div class="cxh">ENERO DE 2027</div><div class="dias d2">{cab}{c1}{c2}</div>'
            '<div class="cxf"><span class="ok">■</span> hábiles &nbsp; <span class="no">■</span> no cuentan</div></div>')


def construir():
    ELS.clear(); SFX.clear(); CNTS.clear()
    fin = TOTAL
    W_ = 0.32   # el whoosh empieza antes del corte seco
    PIE = 1012
    # ---------- elementos fijos
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Historia ilustrativa · Administrativo</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)

    # ---------- ESCENA A: gancho (S/ 77,52 o S/ 456) + adelanto de las 3 pestañas + promesa del final (candado)
    a0, a1 = COVER, S['L03'] - 0.16
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='300px 700px')
    el('A_bg', img('bg_zona_sin.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_car', img('auto_oscar.png'), 'left:440px;top:530px;width:620px;height:291px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=3)
    el('A_os', img('oscar_papeleta_preo.png'), char('oscar_papeleta_preo.png', 290, PIE, 620), a0, a1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camA', z=6)
    el('A_q', '<div class="hook hook2"><b>ESTA PAPELETA PUEDE COSTARTE</b></div>', 'left:40px;top:14px;width:1000px;height:130px;', T0, S['L02'] - 0.1, 'punch', 0.35, 'fade', 0.2, z=9)
    t_p1 = T0 + 0.75; t_p2 = T0 + 0.15
    el('A_p1', '<div class="precio v"><b>S/&nbsp;77,52</b><span>si actúas a tiempo</span></div>', 'left:40px;top:222px;width:450px;height:160px;', t_p1, a1, 'pop', 0.3, 'none', 0.1, z=8)
    el('A_o', '<div class="ocirc" style="font-size:44px">O</div>', 'left:500px;top:262px;width:80px;height:80px;', t_p2 - 0.25, a1, 'pop', 0.25, 'none', 0.1, z=9)
    el('A_p2', '<div class="precio r"><b>S/&nbsp;456</b><span>si la olvidas</span></div>', 'left:590px;top:222px;width:450px;height:160px;', t_p2, a1, 'pop', 0.3, 'none', 0.1, loop='beat', z=8)
    SFX.extend([(T0, 'pop', 0.8), (t_p1, 'ding', 0.35), (t_p2 - 0.25, 'pop', 0.5), (t_p2, 'sello', 0.5)])
    t_mt = T0 + 1.2
    el('A_mt', '<div class="minitabs"><i>HOY</i><i>5 DÍAS HÁBILES</i><i>DESPUÉS</i></div>', 'left:500px;top:404px;width:540px;height:66px;', t_mt, a1, 'up', 0.3, 'none', 0.1, z=8)
    SFX.append((t_mt, 'pop', 0.6))
    t_er = fr('L01', 0, 0.55)
    el('A_err', '<div class="sellito vivo" style="font-size:29px;letter-spacing:1px">ERROR QUE CUESTA CARO</div>', 'left:450px;top:862px;width:460px;height:88px;', t_er, a1, 'stamp', 0.3, 'none', 0.1, rot=-4, z=8)
    SFX.append((t_er, 'sello', 0.5))
    lk = ('<div class="lockh"><div class="lkic">' + LOCK_C + '</div><div class="lktx"><span>AL FINAL TE DIGO</span>'
          '<b style="font-size:42px;line-height:1.05">QUÉ HACER<br>SI ES INJUSTA</b></div></div>')
    el('A_lock', lk, 'left:140px;top:14px;width:800px;height:190px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: viernes 1 de enero de 2027, de madrugada: Óscar se estaciona en zona rígida para dejar a su mamá
    b0, b1 = S['L03'] - 0.16, S['L04'] - 0.14
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.05, 0, 0, 0, 0], orig='420px 700px')
    el('B_bg', img('bg_zona.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_car', img('auto_oscar.png'), 'left:60px;top:505px;width:620px;height:291px;', b0, b1, 'none', 0.1, 'none', 0.1,
       keys=[[b0, b0 + 1.3, 1, 1, -760, 0, 0, 0]], parent='camB', z=3)
    el('B_cal', calendario('viernes 1 de enero', '2027', 'de madrugada'), 'left:600px;top:24px;width:440px;height:236px;', b0 + 0.3, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(b0 + 0.1, 'whoosh', 0.5), (b0 + 0.3, 'flip', 0.35)])
    t_os = ch('L03', 1) - 0.05
    el('B_os', img('oscar_neutro.png'), char('oscar_neutro.png', 250, PIE, 600), t_os, b1, 'up', 0.35, 'none', 0.1, loop='breath', parent='camB', z=6)
    el('B_ma', img('mama_feliz.png'), char('mama_feliz.png', 520, PIE, 540), t_os + 0.25, b1, 'up', 0.35, 'none', 0.1, loop='breath', parent='camB', z=6)
    t_zr = fr('L03', 1, 0.42)
    el('B_curb', '<div class="curbhl"></div>', 'left:0;top:742px;width:1080px;height:36px;', t_zr, b1, 'fade', 0.2, 'none', 0.1, loop='pulse', parent='camB', z=4)
    el('B_zr', '<div class="chip oro2">ZONA RÍGIDA</div>', 'left:690px;top:600px;width:330px;height:84px;', t_zr, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(t_os, 'pop', 0.7), (t_os + 0.25, 'pop', 0.5), (t_zr, 'ding', 0.35)])

    # ---------- ESCENA C: el policía le pone una papeleta: estacionar en zona rígida, infracción grave
    c0, c1 = S['L04'] - 0.14, S['L05'] - 0.16
    SFX.append((c0 - W_, 'whoosh', 0.9))
    cam('camC', c0, c1, [c0, c1, 1.0, 1.04, 0, 0, 0, 0], orig='540px 700px')
    el('C_bg', img('bg_zona_sin.png'), 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=1)
    el('C_po', img('policia_papeleta.png'), char('policia_papeleta.png', 790, PIE, 700), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    el('C_os', img('oscar_preocupada.png'), char('oscar_preocupada.png', 270, PIE, 700), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    el('C_ex', '<div class="ocirc" style="background:#E5484D;color:#fff;border-color:#fff;font-size:40px">!</div>', 'left:390px;top:350px;width:64px;height:64px;', c0 + 0.3, c1, 'pop', 0.25, 'none', 0.1, loop='beat', z=9)
    t_pa = fr('L04', 0, 0.62)
    el('C_pa', papel(), 'left:40px;top:16px;width:520px;height:300px;', t_pa, c1, 'pop', 0.3, 'none', 0.1, z=8)
    t_gr = fr('L04', 1, 0.62)
    el('C_gr', '<div class="sellito rojo" style="font-size:40px;white-space:normal;text-align:center;line-height:1.05">INFRACCIÓN<br>GRAVE</div>', 'left:590px;top:50px;width:320px;height:130px;', t_gr, c1, 'stamp', 0.3, 'none', 0.1, rot=-3, z=9)
    el('C_pct', '<div class="chip azul">8&nbsp;% de la UIT</div>', 'left:590px;top:206px;width:320px;height:76px;', t_gr + 0.6, c1, 'pop', 0.3, 'none', 0.1, z=9)
    SFX.extend([(c0 + 0.3, 'pop', 0.5), (t_pa, 'flip', 0.4), (t_gr, 'sello', 0.5), (t_gr + 0.6, 'pop', 0.6)])

    # ---------- ESCENA D: «Después de las fiestas veo» · la guarda en la guantera: ese es su error
    d0, d1 = S['L05'] - 0.16, S['L07'] - 0.16
    SFX.append((d0 - W_, 'whoosh', 0.9))
    cam('camD', d0, d1, [d0, d1, 1.0, 1.04, 0, 0, 0, 0], orig='300px 700px')
    el('D_bg', img('bg_zona_sin.png'), 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=1)
    el('D_car', img('auto_oscar.png'), 'left:440px;top:545px;width:620px;height:291px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=3)
    el('D_os', img('oscar_papeleta.png'), char('oscar_papeleta.png', 280, PIE, 700), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=6)
    el('D_gl', '<div class="globo" style="font-size:44px">«Después de las<br>fiestas veo».<i style="left:150px"></i></div>',
       'left:60px;top:16px;width:560px;height:190px;', S['L05'] - 0.05, S['L06'] - 0.05, 'pop', 0.3, 'none', 0.1, z=8)
    t_gu = S['L06'] - 0.05
    el('D_gu', guantera(), 'left:600px;top:226px;width:440px;height:290px;', t_gu, d1, 'pop', 0.3, 'none', 0.1, z=8)
    el('D_pp', '<div class="mini-pap"><i></i></div>', 'left:760px;top:320px;width:110px;height:140px;', t_gu + 0.25, d1, 'fade', 0.15, 'none', 0.1,
       keys=[[t_gu + 0.25, t_gu + 1.0, 1.0, 0.55, 0, 0, -150, 40]], z=9)
    t_se = fr('L06', 0, 0.74)
    el('D_se', '<div class="sellito vivo" style="font-size:46px">SU ERROR</div>', 'left:590px;top:600px;width:320px;height:100px;', t_se, d1, 'stamp', 0.3, 'none', 0.1, rot=-4, z=9)
    SFX.extend([(S['L05'] - 0.05, 'pop', 0.8), (t_gu, 'pop', 0.8), (t_gu + 0.95, 'flip', 0.5), (t_se, 'sello', 0.5)])

    # ---------- ESCENA E: Francisco en el Estudio: en 2027, esa multa es de S/ 456; el Reglamento premia al que actúa rápido
    e0, e1 = S['L07'] - 0.16, S['L09'] - 0.15
    SFX.append((e0 - W_, 'whoosh', 0.9))
    cam('camE', e0, e1, [e0, e1, 1.0, 1.04, 0, 0, 0, 0], orig='800px 700px')
    el('E_bg', img('bg_estudio.png'), 'left:0;top:0;width:1080px;height:1060px;', e0, e1, 'none', 0.1, 'none', 0.1, parent='camE', z=1)
    el('E_fr', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 810, PIE, 740), e0, e1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camE', z=5)
    el('E_pl', f'<div class="placa"><img src="{LOGO}" style="width:250px"><div style="font-size:17px">Abog. Francisco Aspillaga Muñoz</div></div>',
       'left:690px;top:22px;width:330px;height:132px;', e0, e1, 'down', 0.3, 'none', 0.1, z=7)
    t_456 = fr('L07', 0, 0.55)
    el('E_456', '<div class="calc rojo"><small>En 2027, esta multa es de</small><b style="font-size:120px">S/&nbsp;456</b><span>8&nbsp;% de la UIT</span><small>UIT 2027: S/&nbsp;5&nbsp;700</small></div>',
       'left:40px;top:180px;width:520px;height:380px;', t_456, e1, 'pop', 0.3, 'none', 0.1, z=7)
    t_rg = S['L08'] - 0.05
    el('E_rg', f'<div class="chip oro2 dos4"><span class="ic">{IC_RELOJ}</span><div>EL REGLAMENTO PREMIA<br>AL QUE ACTÚA RÁPIDO</div></div>', 'left:40px;top:600px;width:520px;height:150px;', t_rg, e1, 'up', 0.3, 'none', 0.1, z=7)
    t_ar = fr('L08', 0, 0.72)
    el('E_ar', '<div class="sellito verde" style="font-size:42px">¡PUEDE BAJAR!</div>', 'left:110px;top:790px;width:420px;height:96px;', t_ar, e1, 'stamp', 0.3, 'none', 0.1, rot=-3, z=8)
    SFX.extend([(e0 + 0.1, 'pop', 0.5), (t_456, 'sello', 0.5), (t_rg, 'pop', 0.8), (t_ar, 'sello', 0.45)])

    # ---------- PESTAÑAS «hoy / 5 días hábiles / después» (formato hoy, mañana y pasado)
    g0 = S['L09'] - 0.15
    h0 = S['L10'] - 0.15
    i0 = S['L12'] - 0.15
    j0 = S['L14'] - 0.15
    k0 = S['L15'] - 0.25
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

    # ---------- ESCENA F: pestaña 1, HOY: revisa los datos y tómale una foto
    f1 = h0
    SFX.append((g0 - W_, 'whoosh', 0.9))
    el('F_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', g0, f1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camF', g0, f1, [g0, f1, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('F_tit', f'<div class="chip verde grande3"><span class="ic">{IC_CAM}</span>REVISA Y TÓMALE UNA FOTO</div>', 'left:40px;top:130px;width:1000px;height:110px;', g0 + 0.05, f1, 'down', 0.25, 'none', 0.1, parent='camF', z=6)
    el('F_ls', '<div class="lst" style="padding:14px 30px"><div class="lsth">REVISA:</div><div class="lsti"><i></i>La placa</div><div class="lsti"><i></i>Lugar, fecha y hora</div><div class="lsti"><i></i>La infracción</div></div>',
       'left:40px;top:270px;width:560px;height:290px;', g0 + 0.2, f1, 'pop', 0.3, 'none', 0.1, parent='camF', z=5)
    for k, f in enumerate((0.40, 0.55, 0.70)):
        tt = fr('L09', 0, f)
        el(f'F_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:72px;top:{338 + 60 * k}px;width:50px;height:50px;', tt, f1, 'pop', 0.25, 'none', 0.1, parent='camF', z=7)
        SFX.append((tt, 'tick', 1.0))
    el('F_os', img('oscar_cel.png'), char('oscar_cel.png', 820, 1040, 620), g0, f1, 'up', 0.35, 'none', 0.1, loop='breath', parent='camF', z=6)
    t_fo = fr('L09', 0, 0.88); t_cs = fr('L09', 0, 0.42)
    el('F_fl', '<div class="flash"></div>', 'left:780px;top:640px;width:200px;height:200px;', t_fo, t_fo + 0.5, 'zoom', 0.12, 'fade', 0.3, z=8)
    el('F_cs', '<div class="consejo"><b>CONSEJO</b><span>Guarda la papeleta y la foto</span></div>', 'left:40px;top:590px;width:560px;height:150px;', t_cs, f1, 'up', 0.3, 'none', 0.1, parent='camF', z=6)
    SFX.extend([(g0 + 0.05, 'pop', 0.8), (g0 + 0.2, 'pop', 0.7), (t_cs, 'pop', 0.6), (t_fo, 'ding', 0.35)])

    # ---------- ESCENA G: pestaña 2, 5 DÍAS HÁBILES: si la reconoces y pagas, solo el 17 %: S/ 77,52 (para Óscar, hasta el vie. 8 de ene. de 2027)
    g1 = i0
    SFX.append((h0 - W_, 'whoosh', 0.9))
    el('G_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', h0, g1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camG', h0, g1, [h0, g1, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    t_c = S['L11'] - 0.1
    el('G_tit', f'<div class="chip verde grande3"><span class="ic">{IC_PAGO}</span>SI LA RECONOCES</div>', 'left:140px;top:130px;width:800px;height:100px;', h0 + 0.05, t_c, 'down', 0.25, 'fade', 0.2, parent='camG', z=6)
    t_5d = fr('L10', 0, 0.42)
    el('G_5d', '<div class="calc"><b style="font-size:84px">5 DÍAS HÁBILES</b><small>desde el día siguiente a que te la entregan</small></div>', 'left:40px;top:252px;width:1000px;height:170px;', t_5d, t_c, 'pop', 0.3, 'fade', 0.2, parent='camG', z=5)
    t_17 = ch('L10', 1) + 0.05
    el('G_17', '<div class="calc"><small>pagas solo el</small><b style="font-size:130px">17&nbsp;%</b><span>del total</span></div>', 'left:40px;top:476px;width:540px;height:240px;', t_17, g1, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    t_77 = fr('L10', 1, 0.5)
    el('G_77', '<div class="precio v"><b>S/&nbsp;77,52</b><span>en vez de S/&nbsp;456</span></div>', 'left:40px;top:736px;width:540px;height:160px;', t_77, g1, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    el('G_cal', cal_enero(), 'left:40px;top:126px;width:560px;height:330px;', t_c, g1, 'pop', 0.3, 'none', 0.1, parent='camG', z=6)
    t_8 = fr('L11', 0, 0.55)
    el('G_8', '<div class="chip oro2 dos4" style="font-size:32px;text-align:center"><div>PARA ÓSCAR:<br>HASTA EL VIE. 8<br>DE ENE. DE 2027</div></div>', 'left:640px;top:150px;width:400px;height:170px;', t_8, g1, 'pop', 0.3, 'none', 0.1, parent='camG', z=7)
    el('G_os', img('oscar_senala.png'), char('oscar_senala.png', 830, 1040, 600), h0, g1, 'up', 0.35, 'none', 0.1, loop='breath', parent='camG', z=6)
    SFX.extend([(h0 + 0.05, 'pop', 0.8), (t_5d, 'pop', 0.9), (t_17, 'sello', 0.5), (t_77, 'ding', 0.35), (t_c, 'flip', 0.4), (t_8, 'pop', 0.8)])

    # ---------- ESCENA H: pestaña 3, DESPUÉS: desde el 6.º día hábil, 33 % (S/ 150,48); con la resolución de sanción, todo (S/ 456)
    h1 = j0
    SFX.append((i0 - W_, 'whoosh', 0.9))
    el('H_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', i0, h1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camH', i0, h1, [i0, h1, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('H_tit', '<div class="chip rojo">SI LA DEJAS PASAR</div>', 'left:190px;top:130px;width:700px;height:92px;', i0 + 0.05, h1, 'down', 0.25, 'none', 0.1, parent='camH', z=6)
    el('H_f1', fila('17&nbsp;%', 'S/&nbsp;77,52', '5 días hábiles', 'v'), 'left:40px;top:250px;width:560px;height:120px;', i0 + 0.15, h1, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_33 = fr('L12', 0, 0.62)
    el('H_f2', fila('33&nbsp;%', 'S/&nbsp;150,48', 'desde el 6.º día hábil', 'a'), 'left:40px;top:390px;width:560px;height:120px;', t_33, h1, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_150 = ch('L12', 1) + 0.05
    t_6 = fr('L12', 0, 0.38)
    el('H_6', '<div class="calc"><b style="font-size:50px;line-height:1.05">DESDE EL 6.º<br>DÍA HÁBIL</b><small>y solo hasta antes de la resolución</small></div>', 'left:40px;top:690px;width:560px;height:200px;', t_6, ch('L13', 0) + 0.05, 'pop', 0.3, 'fade', 0.2, parent='camH', z=5)
    SFX.append((t_6, 'pop', 0.8))
    el('H_150', '<div class="hlrow2"></div>', 'left:30px;top:380px;width:580px;height:140px;', t_150, h1, 'zoom', 0.25, 'none', 0.1, parent='camH', z=6)
    t_so = ch('L13', 0) + 0.1
    el('H_so', '<div class="sobre"><div class="sh">RESOLUCIÓN DE SANCIÓN</div><div class="sd">Ahora pagas el 100&nbsp;%</div></div>', 'left:40px;top:690px;width:560px;height:180px;', t_so, h1, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_100 = ch('L13', 1) + 0.05
    el('H_f3', fila('100&nbsp;%', 'S/&nbsp;456', 'con la resolución', 'r'), 'left:40px;top:530px;width:560px;height:120px;', t_100, h1, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    el('H_pt', '<div class="sellito rojo" style="font-size:44px">PAGA TODO</div>', 'left:620px;top:400px;width:290px;height:100px;', t_100 + 0.35, h1, 'stamp', 0.3, 'none', 0.1, rot=-3, z=8)
    el('H_os', img('oscar_sobre.png'), char('oscar_sobre.png', 830, 1040, 600), t_so - 0.3, h1, 'up', 0.35, 'none', 0.1, loop='breath', parent='camH', z=6)
    el('H_osp', img('oscar_preocupada.png'), char('oscar_preocupada.png', 830, 1040, 600), i0, t_so - 0.3, 'up', 0.35, 'none', 0.1, loop='breath', parent='camH', z=6)
    SFX.extend([(i0 + 0.05, 'pop', 0.8), (i0 + 0.15, 'pop', 0.6), (t_33, 'pop', 0.9), (t_150, 'ding', 0.35), (t_so, 'flip', 0.5), (t_100, 'pop', 0.9), (t_100 + 0.35, 'sello', 0.5)])

    # ---------- ESCENA I: como te prometí: pagar es reconocer la infracción; si es injusta, descargo en esos mismos 5 días hábiles
    i1 = k0
    SFX.append((j0 - W_, 'whoosh', 0.9))
    el('I_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', j0, i1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camI', j0, i1, [j0, i1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 560px')
    lko = ('<div class="lockh abierto"><div class="lkic">' + LOCK_O + '</div><div class="lktx"><span>COMO TE PROMETÍ:</span>'
           '<b style="font-size:46px">SI ES INJUSTA</b></div></div>')
    el('I_lk', lko, 'left:140px;top:128px;width:800px;height:170px;', j0 + 0.02, i1, 'pop', 0.35, 'none', 0.1, parent='camI', z=6)
    t_rc = fr('L14', 0, 0.42)
    t_c1 = ch('L14', 1) + 0.05
    el('I_fr', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, 1040, 560), j0, t_c1 - 0.05, 'up', 0.35, 'fade', 0.2, loop='breath', parent='camI', z=5)
    el('I_rc', '<div class="sellito rojo" style="font-size:44px">PAGAR = RECONOCER LA INFRACCIÓN</div>', 'left:60px;top:326px;width:960px;height:110px;', t_rc, i1, 'stamp', 0.3, 'none', 0.1, rot=-2, parent='camI', z=7)
    t_c1 = ch('L14', 1) + 0.05
    el('I_c1', f'<div class="cmp si"><div class="cmpi">{OK}</div><b style="font-size:38px">¿LA RECONOCES?</b><span>Págala con descuento</span></div>', 'left:40px;top:470px;width:480px;height:290px;', t_c1, i1, 'pop', 0.3, 'none', 0.1, parent='camI', z=5)
    t_c2 = fr('L14', 1, 0.6)
    el('I_c2', f'<div class="cmp desc"><div class="cmpi">{IC_DOC}</div><b style="font-size:38px">¿ES INJUSTA?</b><span>No pagues: presenta<br>tu DESCARGO</span></div>', 'left:560px;top:470px;width:480px;height:290px;', t_c2, i1, 'pop', 0.3, 'none', 0.1, parent='camI', z=5)
    t_5 = ch('L14', 2) + 0.2
    el('I_5', '<div class="chip oro2 dos4" style="font-size:32px;text-align:center"><div>DESCARGO EN 5 DÍAS HÁBILES<br><span style="font-family:Poppins;font-weight:700;font-size:27px">ante la municipalidad provincial (SAT) o la SUTRAN</span></div></div>', 'left:110px;top:784px;width:860px;height:124px;', t_5, i1, 'up', 0.3, 'none', 0.1, parent='camI', z=6)
    SFX.extend([(j0 + 0.02, 'pop', 0.8), (j0 + 0.4, 'candado', 0.9), (t_rc, 'sello', 0.5), (t_c1, 'pop', 0.9), (t_c2, 'pop', 0.9), (t_5, 'ding', 0.35)])

    refs = [(COVER, S['L04'] - 0.14, 'Historia ilustrativa: nombres y hechos inventados'),
            (S['L04'] - 0.14, S['L05'] - 0.16, 'Reglamento de Tránsito, Anexo I: G.40 (grave)'),
            (S['L05'] - 0.16, S['L07'] - 0.16, 'Historia ilustrativa: nombres y hechos inventados'),
            (S['L07'] - 0.16, g0, 'Art. 311.3: se usa la UIT vigente al pagar'),
            (g0, h0, 'Art. 336 del Reglamento Nacional de Tránsito'),
            (h0, i0, 'Art. 336.1.1: 17&nbsp;% en 5 días hábiles tras la notificación'),
            (i0, j0, 'Art. 336.1.1: 33&nbsp;% solo hasta antes de la resolución'),
            (j0, k0, 'Art. 336.1.2 (pagar es reconocer) y 336.3 (descargo)'),
            (k0, S['L16'] - 0.2, 'Información general; cada caso requiere evaluación')]
    for k, (a, b, tx) in enumerate(refs):
        el(f'ref{k}', f'<div class="ref">{tx}</div>', 'left:40px;top:1496px;width:1000px;height:54px;', a, b, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA N: el Estudio (los 3 abogados al decir el nombre)
    n0, n1 = k0, S['L16'] - 0.2
    SFX.append((n0 - W_, 'whoosh', 0.9))
    el('N_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1060px;', n0, fin, 'none', 0.1, 'none', 0.1, z=1)
    cam('camN', n0, n1, [n0, n1, 1.0, 1.07, 0, 0, 0, 0], z=3, orig='540px 760px')
    el('N_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:34px;width:700px;height:236px;', n0 + 0.1, fin, 'down', 0.45, 'none', 0.1, loop='breath', z=4)
    hG = 600
    el('N_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 250, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=6)
    el('N_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 830, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_chip1', '<div class="chip azul" style="font-size:36px">Te ayudamos a preparar tu descargo</div>', 'left:110px;top:290px;width:860px;height:74px;', ch('L15', 1) - 0.1, n1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.append((ch('L15', 1) - 0.1, 'pop', 0.9))

    # ---------- ESCENA O: WhatsApp, guardar, enviar y seguir
    o0 = n1
    hH = 420; piesH = 1040
    cam('camO', o0, fin, [o0, fin, 1.0, 1.03, 0, 0, 0, 0], z=4, orig='540px 1000px')
    el('O_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 330, piesH, hH), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=5)
    el('O_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, piesH, hH), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=6)
    el('O_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 750, piesH, hH), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=5)
    el('O_wa', whatsapp(), 'left:110px;top:290px;width:860px;height:322px;', o0, S['L17'] - 0.2, 'pop', 0.4, 'none', 0.1, z=8)
    t_fl = ch('L16', 2, 1) - 0.45
    el('O_peru2', f'<div class="waperu2">Atendemos en todo el Perú {bandera(44)}</div>', 'left:110px;top:540px;width:860px;height:56px;', ch('L16', 2) - 0.05, S['L17'] - 0.2, 'fade', 0.3, 'none', 0.1, z=9)
    SFX.extend([(S['L16'] + 4.75, 'ding', 0.4), (t_fl, 'pop', 0.7)])
    el('O_cta', cta(), 'left:110px;top:292px;width:860px;height:262px;', S['L17'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', z=8)
    SFX.append((S['L17'] - 0.2, 'pop', 0.9))
    t_sig = E['L17'] - 0.75
    t_tap = min(E['L17'] + 0.2, fin - 0.6)
    el('O_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:586px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', z=9)
    el('O_tap', '<div class="tap"></div>', 'left:500px;top:574px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, z=10)
    el('O_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:586px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, z=9)
    t_btn = min(E['L17'] + 0.32, fin - 0.5)
    el('O_btn', f'<div class="wabtn">{WAICO}<b>942&nbsp;437&nbsp;464</b></div>', 'left:220px;top:1318px;width:640px;height:104px;', t_btn, fin, 'pop', 0.35, 'none', 0.1, loop='pulse', parent='root', z=46)
    SFX.extend([(t_sig, 'pop', 0.8), (t_tap, 'pop', 0.9), (t_btn, 'ding', 0.18)])

