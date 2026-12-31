def split(pre, t0, t1, apng, gtop, ttop, gbot, tbot, tsw, tbot_fin=None, bg_top='bg_terminal_media.png', nombre='CARMEN · MAMÁ'):
    """diálogo partido: arriba Carmen en el terminal, abajo Francisco en el Estudio; quien no habla queda en penumbra"""
    tb, tc, bb, bc = pre + '_tb', pre + '_tc', pre + '_bb', pre + '_bc'
    el(tb, '__HIJOS__', 'left:0;top:0;width:1080px;height:526px;overflow:hidden;', t0, t1, 'none', 0.1, 'none', 0.1, z=2)
    el(tc, '__HIJOS__', 'left:0;top:0;width:1080px;height:526px;transform-origin:230px 300px;', t0, t1, 'none', 0.1, 'none', 0.1,
       kb=[t0, t1, 1.0, 1.05, 0, 0, 0, 0], parent=tb, z=1)
    el(pre + '_tbg', img(bg_top), 'left:0;top:0;width:1080px;height:530px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=tc, z=1)
    el(pre + '_ta', img(apng), char(apng, 230, 512, 470), t0, t1, 'none', 0.1, 'none', 0.1, loop='breath', parent=tc, z=3)
    el(pre + '_tn', f'<div class="nom2">{nombre}</div>', 'left:770px;top:452px;width:280px;height:58px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=tb, z=6)
    el(pre + '_tg', gtop, 'left:420px;top:26px;width:630px;height:200px;', ttop, t1, 'pop', 0.3, 'none', 0.1, parent=tb, z=7)
    el(pre + '_div', '<div class="divi"></div>', 'left:0;top:524px;width:1080px;height:12px;', t0, t1, 'none', 0.1, 'none', 0.1, z=8)
    el(bb, '__HIJOS__', 'left:0;top:534px;width:1080px;height:526px;overflow:hidden;', t0, t1, 'none', 0.1, 'none', 0.1, z=2)
    el(bc, '__HIJOS__', 'left:0;top:0;width:1080px;height:526px;transform-origin:850px 300px;', t0, t1, 'none', 0.1, 'none', 0.1,
       kb=[t0, t1, 1.0, 1.05, 0, 0, 0, 0], parent=bb, z=1)
    el(pre + '_bbg', img('bg_estudio_media.png'), 'left:0;top:0;width:1080px;height:530px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=bc, z=1)
    el(pre + '_bpl', f'<div class="placa"><img src="{LOGO}" style="width:250px"><div style="font-size:17px">Abog. Francisco Aspillaga Muñoz</div></div>',
       'left:36px;top:22px;width:330px;height:132px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=bc, z=2)
    el(pre + '_bf', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 850, 512, 470), t0, t1, 'none', 0.1, 'none', 0.1, loop='breath', parent=bc, z=3)
    el(pre + '_bg', gbot, 'left:30px;top:186px;width:640px;height:200px;', tbot, tbot_fin or t1, 'pop', 0.3, 'none', 0.1, parent=bb, z=7)
    el(pre + '_dimB', '<div class="dim"></div>', 'left:0;top:0;width:1080px;height:526px;', t0, tsw, 'none', 0.1, 'fade', 0.2, parent=bb, z=9)
    el(pre + '_dimT', '<div class="dim"></div>', 'left:0;top:0;width:1080px;height:526px;', tsw, t1, 'fade', 0.2, 'none', 0.1, parent=tb, z=9)
    SFX.extend([(ttop, 'pop', 0.8), (tbot, 'pop', 0.8)])


FLECHA_D = '<svg viewBox="0 0 54 30"><path d="M4 15h38" stroke="#FFD24A" stroke-width="6" stroke-linecap="round"/><path d="M34 5l14 10-14 10z" fill="#FFD24A"/></svg>'
FLECHA_U = '<svg viewBox="0 0 34 40"><path d="M17 36V10" stroke="#FFD24A" stroke-width="7" stroke-linecap="round"/><path d="M5 16L17 3l12 13z" fill="#FFD24A"/></svg>'
TABS = [('HOY', 'jue. 31 dic. 2026'), ('15 DÍAS', 'hábiles · respuesta'), ('DESPUÉS', 'Indecopi')]


def tab_html(lb, sb, est=''):
    return f'<div class="tab{(" " + est) if est else ""}"><b>{lb}</b><span>{sb}</span></div>'


def boleto(hl=False):
    return (f'<div class="boleto"><div class="bh"><span>LIMA</span>{FLECHA_D.replace("#FFD24A", "#FFFFFF")}<span>CHICLAYO</span></div>'
            f'<div class="bd">sáb. 2 de ene. de 2027<br>8:00 p.&nbsp;m.</div>'
            f'<div class="bp"><b>3 pasajes</b><em>S/&nbsp;360</em></div></div>')


def construir():
    ELS.clear(); SFX.clear(); CNTS.clear()
    fin = TOTAL
    W_ = 0.32   # el whoosh empieza antes del corte seco (termina antes de la voz)
    PIE = 1012  # pies de los personajes: con el empuje de cámara no tocan el borde de la escena
    # ---------- elementos fijos
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Historia ilustrativa · Consumidor</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)

    # ---------- ESCENA A: gancho (¿te cobran por cambiar la fecha?) + adelanto de las 3 pestañas + promesa del final (candado)
    a0, a1 = COVER, S['L03'] - 0.16
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='300px 620px')
    el('A_bg', img('bg_terminal.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_ca', img('carmen_cel_preocupada.png'), char('carmen_cel_preocupada.png', 280, PIE, 860), a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=6)
    el('A_q', '<div class="hook"><b>¿TE COBRAN POR</b><b>CAMBIAR LA FECHA?</b></div>', 'left:40px;top:14px;width:1000px;height:200px;', T0, S['L02'] - 0.1, 'punch', 0.35, 'fade', 0.2, z=9)
    t_tk = T0 + 0.6
    el('A_tk', '<div class="boleto pen"><div class="bh">CAMBIO DE FECHA</div><div class="bd">Penalidad: <b>50&nbsp;%</b></div><div class="bt">S/&nbsp;180</div></div>',
       'left:560px;top:250px;width:470px;height:330px;', t_tk, a1, 'right', 0.35, 'none', 0.1, z=8)
    el('A_ex', '<div class="ocirc" style="background:#E5484D;color:#fff;border-color:#fff;font-size:40px">!</div>', 'left:400px;top:240px;width:64px;height:64px;', t_tk - 0.2, a1, 'pop', 0.25, 'none', 0.1, loop='beat', z=9)
    SFX.extend([(T0, 'pop', 0.8), (t_tk - 0.2, 'pop', 0.6), (t_tk, 'ding', 0.3)])
    t_mt = T0 + 1.6
    el('A_mt', '<div class="minitabs"><i>HOY</i><i>15 DÍAS HÁBILES</i><i>DESPUÉS</i></div>', 'left:500px;top:610px;width:540px;height:66px;', t_mt, a1, 'up', 0.3, 'none', 0.1, z=8)
    SFX.append((t_mt, 'pop', 0.6))
    t_v = ch('L01', 1) + 0.05
    el('A_err', '<div class="sellito vivo">NO PAGUES TODAVÍA</div>', 'left:500px;top:720px;width:440px;height:96px;', t_v, a1, 'stamp', 0.3, 'none', 0.1, rot=-4, z=8)
    SFX.append((t_v, 'sello', 0.5))
    lk = ('<div class="lockh"><div class="lkic">' + LOCK_C + '</div><div class="lktx"><span>AL FINAL TE DIGO</span>'
          '<b style="font-size:40px;line-height:1.05">EL ERROR QUE TE<br>QUITA ESTE DERECHO</b></div></div>')
    el('A_lock', lk, 'left:140px;top:14px;width:800px;height:196px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: jueves 31; Carmen tiene pasajes a Chiclayo para el sábado 2 de enero de 2027
    b0, b1 = S['L03'] - 0.16, S['L04'] - 0.14
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.05, 0, 0, 0, 0], orig='320px 640px')
    el('B_bg', img('bg_sala.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_ca', img('carmen_feliz.png'), char('carmen_feliz.png', 290, PIE, 840), b0, b1, 'left', 0.45, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_cal', calendario('jueves 31 de diciembre', '2026', 'hoy'), 'left:612px;top:30px;width:430px;height:236px;', b0 + 0.3, b1, 'pop', 0.3, 'none', 0.1, z=8)
    t_bo = ch('L03', 1) - 0.05
    el('B_bol', boleto(), 'left:612px;top:300px;width:430px;height:360px;', t_bo, b1, 'up', 0.35, 'none', 0.1, z=8)
    t_hl = fr('L03', 1, 0.5)
    el('B_hl', '<div class="hlrow"></div>', 'left:626px;top:386px;width:402px;height:110px;', t_hl, b1, 'zoom', 0.25, 'none', 0.1, z=9)
    SFX.extend([(b0 + 0.3, 'flip', 0.35), (t_bo, 'pop', 0.8), (t_hl, 'ding', 0.3)])

    # ---------- ESCENA C: su hijo amaneció con fiebre: nada de viajes este fin de semana
    c0, c1 = S['L04'] - 0.14, S['L05'] - 0.16
    SFX.append((c0 - W_, 'whoosh', 0.9))
    cam('camC', c0, c1, [c0, c1, 1.0, 1.04, 0, 0, 0, 0], orig='400px 640px')
    el('C_bg', img('bg_sala.png'), 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=1)
    el('C_ca', img('carmen_preocupada.png'), char('carmen_preocupada.png', 250, PIE, 820), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    el('C_ni', img('nino_fiebre.png'), char('nino_fiebre.png', 560, PIE, 560), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    t_fi = c0 + 0.35
    el('C_fi', f'<div class="chip rojo" style="gap:10px"><span class="ic">{icono2("termometro")}</span>FIEBRE</div>', 'left:700px;top:430px;width:330px;height:92px;', t_fi, c1, 'pop', 0.3, 'none', 0.1, z=8)
    t_nv = fr('L04', 0, 0.5)
    el('C_nv', opc('busx', 'NADA DE VIAJES', 'este fin de semana', 'sáb. 2 y dom. 3 de ene. de 2027'), 'left:640px;top:24px;width:400px;height:380px;', t_nv, c1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(t_fi, 'pop', 0.8), (t_nv, 'pop', 0.9)])

    # ---------- ESCENA D: el boletero: «Cambiar la fecha cuesta el 50 %: S/ 180»
    d0, d1 = S['L05'] - 0.16, S['L06'] - 0.16
    SFX.append((d0 - W_, 'whoosh', 0.9))
    cam('camD', d0, d1, [d0, d1, 1.0, 1.04, 0, 0, 0, 0], orig='600px 600px')
    el('D_bg', img('bg_terminal.png'), 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=1)
    el('D_bo', img('boletero.png'), char('boletero.png', 790, PIE, 780), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=3)
    el('D_mo', img('mostrador.png'), 'left:480px;top:640px;width:600px;height:330px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=4)
    el('D_ca', img('carmen_preocupada.png'), char('carmen_preocupada.png', 250, PIE, 860), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=5)
    el('D_gl', '<div class="globo" style="font-size:42px">«Cambiar la fecha cuesta<br>el 50&nbsp;%: S/&nbsp;180».<i style="left:428px"></i></div>',
       'left:330px;top:8px;width:620px;height:196px;', S['L05'] + 0.05, d1, 'pop', 0.3, 'none', 0.1, z=8)
    t_180 = fr('L05', 0, 0.62)
    el('D_st', '<div class="sellito rojo" style="font-size:60px">S/&nbsp;180 · 50&nbsp;%</div>', 'left:540px;top:790px;width:400px;height:120px;', t_180, d1, 'stamp', 0.3, 'none', 0.1, rot=-3, z=9)
    el('D_ex', '<div class="ocirc" style="background:#E5484D;color:#fff;border-color:#fff;font-size:40px">!</div>', 'left:330px;top:300px;width:64px;height:64px;', t_180 + 0.35, d1, 'pop', 0.25, 'none', 0.1, loop='beat', z=9)
    SFX.extend([(S['L05'] + 0.05, 'pop', 0.8), (t_180, 'sello', 0.5), (t_180 + 0.35, 'pop', 0.5)])

    # ---------- ESCENA E: diálogo partido (Carmen: «Doctor, ¿tengo que pagar eso?» / Francisco: «No, Carmen…»)
    e0, e1 = S['L06'] - 0.16, S['L08'] - 0.16
    SFX.append((e0 - W_, 'whoosh', 0.9))
    split('E', e0, e1, 'carmen_cel_preocupada.png',
          '<div class="globo izq">«Doctor, ¿tengo<br>que pagar eso?».<i></i></div>', S['L06'] + 0.03,
          '<div class="globo der">«No, Carmen. Con 24 horas<br>de anticipación o más,<br>postergas sin penalidad».<i></i></div>', S['L07'] - 0.05, S['L07'] - 0.12)
    t_24 = fr('L07', 0, 0.45)
    el('E_24', '<div class="chip oro2">24 HORAS O MÁS</div>', 'left:40px;top:406px;width:330px;height:84px;', t_24, e1, 'pop', 0.3, 'none', 0.1, parent='E_bb', z=10)
    t_sp = fr('L07', 1, 0.55)
    el('E_sp', '<div class="sellito verde" style="font-size:40px">SIN PENALIDAD</div>', 'left:390px;top:400px;width:320px;height:94px;', t_sp, e1, 'stamp', 0.3, 'none', 0.1, rot=-3, parent='E_bb', z=10)
    SFX.extend([(t_24, 'pop', 0.8), (t_sp, 'sello', 0.5)])

    # ---------- ESCENA F: o pasarle tu pasaje a otra persona, en rutas nacionales
    f0, f1 = S['L08'] - 0.16, S['L09'] - 0.15
    SFX.append((f0 - W_, 'whoosh', 0.9))
    el('F_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', f0, f1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camF', f0, f1, [f0, f1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    el('F_tit', '<div class="chip azul">LA LEY TE PERMITE</div>', 'left:240px;top:30px;width:600px;height:96px;', f0, f1, 'down', 0.25, 'none', 0.1, parent='camF', z=6)
    t_pa = fr('L08', 0, 0.2)
    el('F_h1', hueco_v(2), 'left:590px;top:160px;width:440px;height:480px;', f0, t_pa + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camF', z=4)
    el('F_po', opc('calendario', 'POSTERGAR', 'tu viaje', 'en las mismas condiciones'), 'left:50px;top:160px;width:440px;height:480px;', f0 + 0.02, f1, 'pop', 0.3, 'none', 0.1, parent='camF', z=5)
    el('F_o', '<div class="ocirc" style="font-size:54px">O</div>', 'left:490px;top:350px;width:100px;height:100px;', t_pa - 0.15, f1, 'pop', 0.25, 'none', 0.1, parent='camF', z=7)
    el('F_en', opc('endoso', 'PASAR TU PASAJE', 'a otra persona', 'con su nombre y documento'), 'left:590px;top:160px;width:440px;height:480px;', t_pa, f1, 'pop', 0.3, 'none', 0.1, parent='camF', z=5)
    t_rn = fr('L08', 0, 0.72)
    el('F_rn', f'<div class="chip oro2" style="gap:14px"><span class="ic">{icono2("bus")}</span>SOLO EN RUTAS NACIONALES</div>', 'left:110px;top:700px;width:860px;height:104px;', t_rn, f1, 'up', 0.3, 'none', 0.1, parent='camF', z=6)
    el('F_ca', img('carmen_cel_feliz.png'), char('carmen_cel_feliz.png', 960, 1052, 230), f0, f1, 'up', 0.35, 'none', 0.1, loop='breath', z=6)
    SFX.extend([(f0 + 0.02, 'pop', 0.9), (t_pa - 0.15, 'pop', 0.5), (t_pa, 'pop', 0.9), (t_rn, 'pop', 0.7)])

    # ---------- PESTAÑAS «hoy / 15 días hábiles / después» (formato hoy, mañana y pasado)
    g0 = S['L09'] - 0.15
    h0 = S['L11'] - 0.15
    i0 = S['L12'] - 0.15
    j0 = S['L13'] - 0.15
    k0 = S['L14'] - 0.15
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

    # ---------- ESCENA G: pestaña 1, HOY: avisa por escrito, 24 horas antes; a lo mucho, el costo de emitir el nuevo boleto
    g1 = h0
    SFX.append((g0 - W_, 'whoosh', 0.9))
    el('G_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', g0, g1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camG', g0, g1, [g0, g1, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('G_tit', f'<div class="chip verde grande3"><span class="ic">{icono("carta")}</span>AVISA POR ESCRITO</div>', 'left:40px;top:130px;width:1000px;height:110px;', g0 + 0.05, g1, 'down', 0.25, 'none', 0.1, parent='camG', z=6)
    t_tl = ch('L09', 1) - 0.05
    el('G_h1', hueco_v(1).replace('hueco v', 'hueco'), 'left:40px;top:262px;width:1000px;height:300px;', g0, t_tl + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camG', z=4)
    tl = (f'<div class="tl"><div class="tlh">24 HORAS ANTES, COMO MÍNIMO</div>'
          f'<div class="tlr sale"><span>SALE EL BUS</span><b>sáb. 2 de ene. de 2027 · 8:00 p.&nbsp;m.</b></div>'
          f'<div class="tla">{FLECHA_U}24 HORAS ANTES</div>'
          f'<div class="tlr avisa"><span>AVISA ANTES DE</span><b>vie. 1 de ene. de 2027 · 8:00 p.&nbsp;m.</b></div></div>')
    el('G_tl', tl, 'left:40px;top:262px;width:1000px;height:300px;', t_tl, g1, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    t_cs = fr('L09', 1, 0.66)
    el('G_cs', '<div class="consejo"><b>CONSEJO</b><span>Guarda la constancia con fecha y hora</span></div>', 'left:40px;top:584px;width:1000px;height:116px;', t_cs, g1, 'down', 0.3, 'none', 0.1, parent='camG', z=6)
    t_c1 = S['L10'] + 0.05
    t_c2 = fr('L10', 0, 0.5)
    for k, (st, tt) in enumerate([('left:40px;top:728px;width:470px;height:300px;', t_c1), ('left:540px;top:728px;width:500px;height:300px;', t_c2)]):
        el(f'G_hc{k}', hueco_v(k + 2).replace('hueco v', 'hueco v') , st, t_cs, tt + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camG', z=4)
    el('G_c1', f'<div class="cmp no"><div class="cmpi">{XX}</div><b>PENALIDAD<br>DEL 50&nbsp;%</b><span>no, si avisas a tiempo</span></div>', 'left:40px;top:728px;width:470px;height:300px;', t_c1, g1, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    el('G_c2', f'<div class="cmp si"><div class="cmpi">{OK}</div><b>A LO MUCHO:</b><span>lo que cuesta emitir<br>el nuevo boleto</span></div>', 'left:540px;top:728px;width:500px;height:300px;', t_c2, g1, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    SFX.extend([(g0 + 0.05, 'pop', 0.8), (t_tl, 'pop', 0.9), (t_cs, 'ding', 0.3), (t_c1, 'sello', 0.4), (t_c2, 'pop', 0.9)])

    # ---------- ESCENA H: pestaña 2, 15 DÍAS HÁBILES: si te lo niegan, Libro de Reclamaciones
    h1 = i0
    SFX.append((h0 - W_, 'whoosh', 0.9))
    el('H_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', h0, h1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camH', h0, h1, [h0, h1, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('H_tit', '<div class="chip rojo">SI TE LO NIEGAN</div>', 'left:240px;top:130px;width:600px;height:92px;', h0 + 0.05, h1, 'down', 0.25, 'none', 0.1, parent='camH', z=6)
    t_lb = fr('L11', 0, 0.42)
    t_15 = ch('L11', 1) - 0.05
    for k, (st, tt) in enumerate([('left:40px;top:250px;width:470px;height:470px;', t_lb), ('left:550px;top:250px;width:490px;height:470px;', t_15)]):
        el(f'H_h{k}', hueco_v(k + 1), st, h0, tt + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camH', z=4)
    el('H_lb', f'<div class="nodo"><div class="nic">{icono("libro")}</div><div class="ntx" style="font-size:40px">LIBRO DE<br>RECLAMACIONES</div><div style="font-weight:700;font-size:26px;color:#4A5568">físico o virtual</div></div>',
       'left:40px;top:250px;width:470px;height:470px;', t_lb, h1, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    el('H_15', '<div class="calc"><b style="font-size:170px">15</b><span style="font-size:44px">DÍAS HÁBILES</span><small>como máximo para responderte</small></div>',
       'left:550px;top:250px;width:490px;height:470px;', t_15, h1, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_cs2 = ch('L11', 1) + 1.15
    el('H_cs', '<div class="consejo"><b>CONSEJO</b><span>Guarda tu copia o el código del reclamo</span></div>', 'left:40px;top:750px;width:1000px;height:116px;', t_cs2, h1, 'up', 0.3, 'none', 0.1, parent='camH', z=6)
    el('H_ca', img('carmen_cel_preocupada.png'), char('carmen_cel_preocupada.png', 120, 1052, 230), h0, h1, 'up', 0.35, 'none', 0.1, loop='breath', z=6)
    SFX.extend([(h0 + 0.05, 'pop', 0.8), (t_lb, 'pop', 0.9), (t_15, 'sello', 0.5), (t_cs2, 'ding', 0.3)])

    # ---------- ESCENA I: pestaña 3, DESPUÉS: denuncia ante Indecopi
    i1 = j0
    SFX.append((i0 - W_, 'whoosh', 0.9))
    el('I_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', i0, i1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camI', i0, i1, [i0, i1, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('I_tit', '<div class="chip rojo dos">SI NO TE RESPONDEN<br>O TE DICEN QUE NO</div>', 'left:190px;top:126px;width:700px;height:150px;', i0 + 0.05, i1, 'down', 0.25, 'none', 0.1, parent='camI', z=6)
    t_in = ch('L12', 1) - 0.05
    el('I_hi', '<div class="hueco v"><div class="hq">!</div></div>', 'left:300px;top:298px;width:480px;height:270px;', i0, t_in + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camI', z=4)
    el('I_in', f'<div class="nodo" style="flex-direction:row;gap:26px"><div class="nic" style="width:170px;height:170px">{icono2("indecopi")}</div><div class="ntx" style="font-size:44px;text-align:left">DENUNCIA<br>ANTE<br>INDECOPI</div></div>',
       'left:300px;top:298px;width:480px;height:270px;', t_in, i1, 'pop', 0.3, 'none', 0.1, parent='camI', z=5)
    t_cs3 = fr('L12', 1, 0.62)
    el('I_cs', '<div class="consejo"><b>CONSEJO</b><span>Lleva tus boletos, la constancia y la respuesta</span></div>', 'left:40px;top:900px;width:1000px;height:130px;', t_cs3, i1, 'up', 0.3, 'none', 0.1, parent='camI', z=6)
    t_r1, t_r2 = ch('L12', 2) - 0.05, fr('L12', 2, 0.52)
    for k, (st, tt) in enumerate([('left:40px;top:596px;width:490px;height:280px;', t_r1), ('left:550px;top:596px;width:490px;height:280px;', t_r2)]):
        el(f'I_h{k}', hueco_v(k + 1), st, i0, tt + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camI', z=4)
    el('I_r1', f'<div class="cmp si"><div class="cmpi">{OK}</div><b style="font-size:38px">QUE RESPETEN<br>TU DERECHO</b><span>puede ordenarlo</span></div>', 'left:40px;top:596px;width:490px;height:280px;', t_r1, i1, 'pop', 0.3, 'none', 0.1, parent='camI', z=5)
    el('I_r2', f'<div class="cmp si"><div class="cmpi">{icono("balanza")}</div><b style="font-size:38px">MULTAR A<br>LA EMPRESA</b><span>también puede hacerlo</span></div>', 'left:550px;top:596px;width:490px;height:280px;', t_r2, i1, 'pop', 0.3, 'none', 0.1, parent='camI', z=5)
    SFX.extend([(i0 + 0.05, 'pop', 0.8), (t_in, 'pop', 0.9), (t_cs3, 'ding', 0.3), (t_r1, 'pop', 0.9), (t_r2, 'pop', 0.9)])

    # ---------- ESCENA J: como te prometí, el error: avisar tarde (con menos de 24 horas, esta regla ya no aplica)
    j1 = k0
    SFX.append((j0 - W_, 'whoosh', 0.9))
    el('J_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', j0, j1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camJ', j0, j1, [j0, j1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 560px')
    lko = ('<div class="lockh abierto"><div class="lkic">' + LOCK_O + '</div><div class="lktx"><span>COMO TE PROMETÍ:</span>'
           '<b>EL ERROR QUE TE QUITA<br>ESTE DERECHO</b></div></div>')
    el('J_lk', lko, 'left:40px;top:128px;width:1000px;height:196px;', j0 + 0.02, j1, 'pop', 0.35, 'none', 0.1, parent='camJ', z=6)
    t_at = fr('L13', 0, 0.72)
    el('J_at', '<div class="sellito rojo" style="font-size:62px">AVISAR TARDE</div>', 'left:190px;top:356px;width:700px;height:124px;', t_at, j1, 'stamp', 0.3, 'none', 0.1, rot=-3, parent='camJ', z=7)
    t_m24 = ch('L13', 1) - 0.05
    el('J_h', '<div class="hueco"><div class="hq">?</div><div class="hbs"><i></i><i></i></div></div>', 'left:140px;top:510px;width:800px;height:230px;', j0, t_m24 + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camJ', z=4)
    el('J_m24', f'<div class="calc rojo" style="flex-direction:row;gap:30px"><span class="ic" style="width:150px;height:150px;display:block">{icono2("reloj24")}</span><div style="display:flex;flex-direction:column;align-items:flex-start;gap:6px"><b style="font-size:64px">MENOS DE 24 H</b><span>antes de la salida</span></div></div>',
       'left:140px;top:510px;width:800px;height:230px;', t_m24, j1, 'pop', 0.3, 'none', 0.1, parent='camJ', z=5)
    t_na = fr('L13', 1, 0.62)
    el('J_na', '<div class="sellito rojo" style="font-size:58px">YA NO APLICA</div>', 'left:240px;top:778px;width:600px;height:120px;', t_na, j1, 'stamp', 0.3, 'none', 0.1, rot=-3, parent='camJ', z=7)
    el('J_ca', img('carmen_preocupada.png'), char('carmen_preocupada.png', 960, 1052, 230), j0, j1, 'up', 0.35, 'none', 0.1, loop='breath', z=6)
    SFX.extend([(j0 + 0.02, 'pop', 0.8), (j0 + 0.4, 'candado', 0.9), (t_at, 'sello', 0.5), (t_m24, 'pop', 0.9), (t_na, 'sello', 0.5)])

    # ---------- ESCENA K: Carmen avisó ese mismo día, por escrito, y no pagó ninguna penalidad
    k1 = S['L15'] - 0.25
    SFX.append((k0 - W_, 'whoosh', 0.9))
    cam('camK', k0, k1, [k0, k1, 1.0, 1.05, 0, 0, 0, 0], orig='320px 640px')
    el('K_bg', img('bg_sala.png'), 'left:0;top:0;width:1080px;height:1060px;', k0, k1, 'none', 0.1, 'none', 0.1, parent='camK', z=1)
    el('K_ca', img('carmen_cel_feliz.png'), char('carmen_cel_feliz.png', 270, PIE, 840), k0, k1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camK', z=5)
    el('K_ni', img('nino_feliz.png'), char('nino_feliz.png', 520, PIE, 560), k0, k1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camK', z=5)
    el('K_lst', '<div class="lst k" style="padding:14px 30px"><div class="lsth">CARMEN:</div><div class="lsti"><i></i>Avisó a tiempo</div><div class="lsti"><i></i>Lo pidió por escrito</div><div class="lsti"><i></i>Sin penalidad</div></div>',
       'left:600px;top:150px;width:450px;height:290px;', k0 + 0.1, k1, 'right', 0.35, 'none', 0.1, z=8)
    for k, f in enumerate((0.08, 0.40, 0.78)):
        tt = fr('L14', 0, f)
        el(f'K_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:630px;top:{215 + 60 * k}px;width:50px;height:50px;', tt, k1, 'pop', 0.25, 'none', 0.1, z=9)
        SFX.append((tt, 'tick', 1.0))

    refs = [(COVER, S['L06'] - 0.16, 'Historia ilustrativa: nombres y hechos inventados'),
            (S['L06'] - 0.16, S['L08'] - 0.16, 'Historia ilustrativa · Información general'),
            (S['L08'] - 0.16, h0, 'Art. 66.7 del Código de Protección y Defensa del Consumidor'),
            (h0, i0, 'Art. 24.1 del Código (Ley 31435): 15 días hábiles improrrogables'),
            (i0, j0, 'Código de Protección y Defensa del Consumidor (Ley 29571)'),
            (j0, k0, 'Art. 66.7: aviso con 24 horas de anticipación, como mínimo'),
            (k0, k1, 'Historia ilustrativa'),
            (k1, S['L16'] - 0.2, 'Información general; cada caso requiere evaluación')]
    for k, (a, b, tx) in enumerate(refs):
        el(f'ref{k}', f'<div class="ref">{tx}</div>', 'left:40px;top:1496px;width:1000px;height:54px;', a, b, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA N: el Estudio (los 3 abogados al decir el nombre)
    n0, n1 = k1, S['L16'] - 0.2
    SFX.append((n0 - W_, 'whoosh', 0.9))
    el('N_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1060px;', n0, fin, 'none', 0.1, 'none', 0.1, z=1)
    cam('camN', n0, n1, [n0, n1, 1.0, 1.07, 0, 0, 0, 0], z=3, orig='540px 760px')
    el('N_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:34px;width:700px;height:236px;', n0 + 0.1, fin, 'down', 0.45, 'none', 0.1, loop='breath', z=4)
    hG = 600
    el('N_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 250, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=6)
    el('N_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 830, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_chip1', '<div class="chip azul" style="font-size:36px">Te ayudamos a reclamar ante Indecopi</div>', 'left:110px;top:290px;width:860px;height:74px;', ch('L15', 1) - 0.1, n1, 'pop', 0.3, 'none', 0.1, z=7)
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
    SFX.extend([(S['L16'] + 4.75, 'ding', 0.4), (t_fl, 'pop', 0.7)])   # al terminar de decir el número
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

