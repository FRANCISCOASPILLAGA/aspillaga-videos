GAP = r'''GAP = {'L01': .26, 'L02': .30, 'L03': .24, 'L04': .22, 'L05': .24, 'L06': .36, 'L07': .24, 'L08': .22, 'L09': .22,
       'L10': .22, 'L11': .22, 'L12': .22, 'L13': .24, 'L14': .26, 'L15': .20, 'L15b': .26, 'L16': .22, 'L17': .24}'''

CH = r'''CH = {
 'L01': [('Guarda este video:', 'Guarda este video'), ('pagaste tu deuda…', 'pagaste tu deuda'), ('y sigues apareciendo', 'y sigues apareciendo'), ('como deudor.', 'como deudor')],
 'L02': [('Al final te digo', 'Al final te digo'), ('en cuántos días', 'en cuántos días'), ('deben actualizar tu registro.', 'deben actualizar tu registro')],
 'L03': [('El lunes 3 de agosto', 'El lunes tres de agosto'), ('de 2026,', 'de dos mil veintiséis'), ('Gladys pagó toda su deuda:', 'Gladys pagó toda su deuda'), ('S/ 4 800.', 'cuatro mil ochocientos soles')],
 'L04': [('Dos semanas después', 'Dos semanas después'), ('pidió un préstamo de S/ 20 000', 'pidió un préstamo de veinte mil soles'), ('para su negocio.', 'para su negocio')],
 'L05': [('Se lo negaron:', 'Se lo negaron'), ('en la central de riesgo', 'en la central de riesgo'), ('seguía apareciendo', 'seguía apareciendo'), ('con deuda vencida.', 'con deuda vencida')],
 'L06': [('En el banco solo le dijeron:', 'En el banco solo le dijeron'), ('«espere unos meses».', 'espere unos meses')],
 'L07': [('¿Te pasa algo así?', 'Te pasa algo así'), ('Esto dice la ley.', 'Esto dice la ley')],
 'L08': [('Si ya pagaste', 'Si ya pagaste'), ('y estás al día,', 'y estás al día'), ('pide al banco tu constancia', 'pide al banco tu constancia'), ('de regularización.', 'de regularización')],
 'L09': [('Te la deben dar', 'Te la deben dar'), ('en 7 días hábiles,', 'en siete días hábiles'), ('sin costo.', 'sin costo')],
 'L10': [('En ese plazo,', 'En ese plazo'), ('el banco debe informar', 'el banco debe informar'), ('tu pago a la SBS.', 'tu pago a la ese be ese')],
 'L11': [('Y si tú se lo pides,', 'Y si tú se lo pides'), ('la SBS informa', 'la ese be ese informa'), ('en 7 días hábiles', 'en siete días hábiles'), ('a entidades financieras', 'a entidades financieras'), ('y centrales privadas.', 'y centrales privadas')],
 'L12': [('Guarda tus comprobantes', 'Guarda tus comprobantes'), ('y tu solicitud con cargo.', 'y tu solicitud con cargo')],
 'L13': [('Si no cumplen,', 'Si no cumplen'), ('reclama por escrito al banco', 'reclama por escrito al banco'), ('o denuncia ante Indecopi.', 'o denuncia ante Indecopi')],
 'L14': [('Con ayuda legal,', 'Con ayuda legal'), ('Gladys pidió su constancia', 'Gladys pidió su constancia'), ('y el aviso de la SBS.', 'y el aviso de la ese be ese')],
 'L15': [('Como te prometí:', 'Como te prometí'), ('cuando la central privada', 'cuando la central privada'), ('recibe la información,', 'recibe la información'), ('tiene 2 días hábiles', 'tiene dos días hábiles'), ('para actualizar tu registro.', 'para actualizar tu registro')],
 'L15b': [('Ojo: actualizar', 'Ojo actualizar'), ('no es borrar tu historial.', 'no es borrar tu historial')],
 'L16': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos con tu reclamo', 'te ayudamos con tu reclamo'), ('y tu denuncia.', 'y tu denuncia')],
 'L17': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942 437 464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L18': [('Guárdalo, envíaselo', 'Guárdalo envíaselo'), ('a quien pagó una deuda y síguenos:', 'a quien pagó una deuda y síguenos'), ('quizá no te volvamos a aparecer.', 'quizá no te volvamos a aparecer')],
}
ORO = {'guarda', 'video:', 'deuda…', 'deudor.', 'días', 'registro.', 'lunes', '3', '2026,', 's/', '4', '800.', '20', '000', 'semanas', 'negaron:', 'vencida.',
       '«espere', 'meses».', 'ley.', 'constancia', 'regularización.', '7', 'hábiles,', 'hábiles', 'costo.', 'sbs.', 'sbs', 'privadas.', 'comprobantes', 'cargo.',
       'escrito', 'indecopi.', 'legal,', 'prometí:', 'privada', '2', 'ojo:', 'borrar', 'historial.', 'aspillaga', '&', 'asociados', 'whatsapp', '942', '437', '464.', 'perú.', 'síguenos:', 'guárdalo,'}'''

CONSTRUIR = r'''def construir():
    ELS.clear(); SFX.clear(); CNTS.clear()
    fin = TOTAL
    W_ = 0.22   # el whoosh empieza antes del corte seco
    PIE = 1012  # pies de los personajes: con el empuje de cámara no tocan el borde de la escena
    # ---------- elementos fijos
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Pagaste tu deuda… y sigues como deudor</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'down', 0.4, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'fade', 0.5, 'none', 0.1, parent='root', z=50)
    el('ilus1', '<div class="ref">Historia ilustrativa</div>', 'left:40px;top:1496px;width:1000px;height:54px;', COVER, S['L07'] - 0.2, 'fade', 0.4, 'fade', 0.2, parent='root', z=40)
    el('ilus2', '<div class="ref">Historia ilustrativa</div>', 'left:40px;top:1496px;width:1000px;height:54px;', S['L14'] - 0.25, S['L15'] - 0.25, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA A: gancho (pagó S/ 4 800 y la central la sigue mostrando en rojo)
    a0, a1 = COVER, S['L03'] - 0.18
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='800px 620px')
    el('A_bg', img('bg_bodega.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_gl', img('gladys_preocupada.png'), char('gladys_preocupada.png', 250, PIE), a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=6)
    el('A_rep', reporte(), 'left:560px;top:250px;width:470px;height:420px;', ch('L01', 2) - 0.1, a1, 'right', 0.4, 'none', 0.1, parent='camA', z=7)
    SFX.append((ch('L01', 2) - 0.1, 'whoosh', 0.5))
    el('A_monto', '<div class="montobox"><div class="monto" id="cntA">S/&nbsp;0</div><div class="cinta">PAGASTE… Y SIGUES EN ROJO</div></div>',
       'left:140px;top:10px;width:800px;height:196px;', T0, S['L02'] - 0.1, 'pop', 0.35, 'fade', 0.2, z=9)
    CNTS.append(['cntA', T0 + 0.05, ch('L01', 1, 1) - 0.05, 4800, 'S/&nbsp;'])
    t_v = ch('L01', 3) + 0.2
    el('A_vence', '<div class="sellito">SIGUE EN ROJO</div>', 'left:600px;top:690px;width:390px;height:84px;', t_v, a1, 'stamp', 0.3, 'none', 0.1, rot=-6, z=8)
    SFX.extend([(T0, 'pop', 0.8), (t_v, 'sello', 0.5)])
    el('A_lock', candado_card(False), 'left:140px;top:10px;width:800px;height:196px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: la bodega y el pago total (fecha completa)
    b0, b1 = S['L03'] - 0.18, S['L04'] - 0.18
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.06, 0, 0, 0, 0], orig='320px 640px')
    el('B_bg', img('bg_bodega.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_gl', img('gladys_feliz.png'), char('gladys_feliz.png', 250, PIE), b0, b1, 'left', 0.45, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_cal', calendario('lunes 3 de agosto', '2026', 'Pagó toda su deuda'), 'left:600px;top:20px;width:400px;height:236px;', b0 + 0.1, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.append((b0 + 0.1, 'flip', 1.0))
    t_vo = ch('L03', 2) - 0.1
    el('B_vou', voucher(), 'left:590px;top:290px;width:420px;height:400px;', t_vo, b1, 'up', 0.4, 'none', 0.1, z=8)
    SFX.append((t_vo, 'pop', 1.0))
    t_ok = ch('L03', 3) - 0.05
    el('B_ok', '<div class="sellito verde">CANCELADO</div>', 'left:640px;top:590px;width:320px;height:84px;', t_ok, b1, 'stamp', 0.3, 'none', 0.1, rot=-6, z=9)
    SFX.extend([(t_ok, 'sello', 0.45), (t_ok + 0.05, 'ding', 0.25)])

    # ---------- ESCENA C: el banco, dos semanas después (pidió S/ 20 000 y se lo negaron)
    c0, c1 = S['L04'] - 0.18, S['L06'] - 0.18
    SFX.append((c0 - W_, 'whoosh', 0.9))
    cam('camC', c0, c1, [c0, c1, 1.0, 1.05, 0, 0, 0, 0], orig='540px 640px')
    el('C_bg', img('bg_banco.png'), 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=1)
    el('C_g1', img('gladys_feliz.png'), char('gladys_feliz.png', 230, PIE), c0, S['L05'] - 0.05, 'none', 0.1, 'none', 0.1, parent='camC', z=6)
    el('C_g2', img('gladys_preocupada.png'), char('gladys_preocupada.png', 230, PIE), S['L05'] - 0.05, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=6)
    el('C_as', img('asesor.png'), char('asesor.png', 860, PIE + 8), c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=4)
    el('C_cal', calendario('lunes 17 de agosto', '2026', 'Pide su préstamo'), 'left:40px;top:16px;width:400px;height:236px;', c0 + 0.1, S['L05'] + 0.4, 'pop', 0.3, 'fade', 0.15, z=8)
    SFX.append((c0 + 0.1, 'flip', 1.0))
    t_so = ch('L04', 1) - 0.1
    t_den = S['L05'] + 0.05
    el('C_sol', solicitud(), 'left:560px;top:16px;width:460px;height:226px;', t_so, t_den, 'right', 0.4, 'none', 0.1, z=8)
    SFX.append((t_so, 'whoosh', 0.5))
    el('C_sol2', solicitud('no'), 'left:560px;top:16px;width:460px;height:226px;', t_den, c1, 'punch', 0.3, 'none', 0.1, z=8)
    SFX.append((t_den, 'sello', 0.5))
    t_rp = max(ch('L05', 1) - 0.1, S['L05'] + 0.45)
    el('C_rep', reporte(mini=True), 'left:40px;top:16px;width:480px;height:226px;', t_rp, c1, 'left', 0.4, 'none', 0.1, z=8)
    SFX.append((t_rp, 'pop', 0.9))

    # ---------- ESCENA D: «espere unos meses»
    d0, d1 = S['L06'] - 0.18, S['L07'] - 0.2
    SFX.append((d0 - W_, 'whoosh', 0.9))
    cam('camD', d0, d1, [d0, d1, 1.05, 1.0, 0, 0, 0, 0], orig='700px 620px')
    el('D_bg', img('bg_banco.png'), 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=1)
    el('D_gl', img('gladys_triste.png'), char('gladys_triste.png', 230, PIE), d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=6)
    el('D_as', img('asesor.png'), char('asesor.png', 800, PIE + 8), d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=5)
    el('D_glo', '<div class="globo">«Espere unos<br>meses…»<i></i></div>', 'left:500px;top:14px;width:560px;height:190px;', S['L06'] + 0.8, d1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.append((S['L06'] + 0.8, 'pop', 1.0))

    # ---------- ESCENA F: el Estudio explica con la pantallita (¿te pasa? / pide tu constancia)
    f0, f1 = S['L07'] - 0.2, S['L09'] - 0.15
    SFX.append((f0 - W_, 'whoosh', 0.9))
    P = [
     ('P0', S['L07'] - 0.05, S['L08'] - 0.1, 'pregunta', '¿TE PASA<br>ALGO ASÍ?', 'Esto dice<br>la ley', ch('L07', 1) - 0.1, '', False),
     ('P1', S['L08'] - 0.1, f1, 'constancia', 'PIDE TU<br>CONSTANCIA', 'de regularización,<br>si ya estás al día', ch('L08', 2) - 0.1, '', False),
    ]
    keys = [[a, b, 1.0, 1.05, 0, 0, 0, 0] for (pid, a, b, *_r) in P]
    cam('camF', f0, f1, None, orig='1000px 520px', keys=keys)
    estudio_set('F', f0, f1, 'camF')
    for pid, a, b, ic, tit, sub, tsub, marca, largo in P:
        el(pid, pildora(icono(ic), tit, largo), 'left:610px;top:118px;width:390px;height:590px;', a, b, 'up', 0.3, 'fade', 0.15, parent='camF', z=6)
        SFX.append((a, 'pop', 0.9))
        if b - a > 2.6:
            tsub = max(a + 0.45, min(tsub, b - 2.1))
        el(pid + 's', detalle(sub, marca), 'left:610px;top:486px;width:390px;height:222px;', tsub, b, 'up', 0.28, 'fade', 0.15, parent='camF', z=7)
        SFX.append((tsub, 'pop', 0.7))

    # ---------- ESCENA Z9: 7 días hábiles, sin costo (infografía a pantalla completa)
    z0, z1 = S['L09'] - 0.15, S['L10'] - 0.15
    SFX.append((z0 - W_, 'whoosh', 0.9))
    el('Z9_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1060px;', z0, z1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camZ9', z0, z1, [z0, z1, 1.0, 1.06, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('Z9_gl', img('gladys_feliz.png'), char('gladys_feliz.png', 250, 1000, 760), z0, z1, 'left', 0.35, 'none', 0.1, loop='breath', parent='camZ9', z=5)
    el('Z9_doc', '<div class="folder"><span>CONSTANCIA</span></div>', 'left:350px;top:742px;width:230px;height:106px;', z0 + 0.25, z1, 'pop', 0.3, 'none', 0.1, parent='camZ9', z=6)
    el('Z9_rel', f'<div class="relojg">{icono("reloj")}</div>', 'left:650px;top:40px;width:300px;height:300px;', z0 + 0.1, z1, 'pop', 0.35, 'none', 0.1, parent='camZ9', z=5)
    el('Z9_tx', '<div class="grande">7 DÍAS<br>HÁBILES</div>', 'left:540px;top:360px;width:520px;height:250px;', ch('L09', 1) - 0.1, z1, 'pop', 0.3, 'none', 0.1, parent='camZ9', z=6)
    el('Z9_sc', '<div class="chip verde grande2">SIN COSTO</div>', 'left:600px;top:650px;width:400px;height:96px;', ch('L09', 2) - 0.12, z1, 'stamp', 0.3, 'none', 0.1, rot=-4, parent='camZ9', z=7)
    SFX.extend([(z0 + 0.1, 'pop', 0.9), (ch('L09', 1) - 0.1, 'pop', 1.0), (ch('L09', 2) - 0.12, 'sello', 0.45), (ch('L09', 2) - 0.05, 'ding', 0.25)])

    # ---------- ESCENA Z10: quién informa a quién (banco → SBS; tú → SBS → entidades y centrales privadas)
    y0, y1 = S['L10'] - 0.15, S['L12'] - 0.15
    SFX.append((y0 - W_, 'whoosh', 0.9))
    el('Z10_bg', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', y0, y1, 'none', 0.1, 'none', 0.1, z=1)
    k1 = S['L11'] - 0.1
    cam('camZ10', y0, y1, None, z=2, orig='540px 480px', keys=[[y0, k1, 1.0, 1.04, 0, 0, 0, 0], [k1, y1, 1.0, 1.04, 0, 0, 0, 0]])
    # paso 1 (L10): banco → SBS
    el('Z_ban', nodo(icono('banco'), 'BANCO'), 'left:60px;top:250px;width:290px;height:280px;', y0 + 0.05, k1, 'pop', 0.3, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_pl', '<div class="chip azul2 dos2">En ese plazo:<br><b>7 días hábiles</b></div>', 'left:300px;top:600px;width:480px;height:120px;', S['L10'] + 0.05, k1, 'up', 0.3, 'fade', 0.15, parent='camZ10', z=6)
    t_fl = ch('L10', 1) - 0.1
    el('Z_f1', f'<div class="flecha">{FLECHA}</div>', 'left:365px;top:360px;width:360px;height:70px;transform-origin:left center;', t_fl, k1, 'wipe', 0.45, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_f1t', '<div class="flt">Informa tu pago</div>', 'left:345px;top:290px;width:400px;height:56px;', t_fl + 0.15, k1, 'fade', 0.3, 'fade', 0.15, parent='camZ10', z=6)
    el('Z_sbs', nodo(icono('sbs2'), 'SBS'), 'left:740px;top:250px;width:290px;height:280px;', ch('L10', 2) - 0.1, k1, 'pop', 0.3, 'fade', 0.15, parent='camZ10', z=5)
    SFX.extend([(y0 + 0.05, 'pop', 0.8), (S['L10'] + 0.05, 'pop', 0.7), (t_fl, 'whoosh', 0.5), (ch('L10', 2) - 0.1, 'pop', 0.9)])
    # paso 2 (L11): tú → SBS → entidades y centrales privadas
    el('Z_tu', nodo(f'<img src="{IMG}/gladys_feliz.png" style="height:150px">', 'TÚ LO PIDES'), 'left:20px;top:250px;width:250px;height:280px;', k1, y1, 'pop', 0.3, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_f2', f'<div class="flecha">{FLECHA}</div>', 'left:276px;top:360px;width:110px;height:60px;transform-origin:left center;', k1 + 0.4, y1, 'wipe', 0.35, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_sbs2', nodo(icono('sbs2'), 'SBS'), 'left:392px;top:250px;width:250px;height:280px;', ch('L11', 1) - 0.1, y1, 'pop', 0.3, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_f3', f'<div class="flecha">{FLECHA}</div>', 'left:648px;top:360px;width:110px;height:60px;transform-origin:left center;', ch('L11', 1) + 0.35, y1, 'wipe', 0.35, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_rec', '<div class="nodo rec"><div class="rl" id="rl1">Entidades<br>financieras</div><div class="rl" id="rl2">Centrales<br>privadas</div></div>', 'left:764px;top:250px;width:296px;height:280px;', ch('L11', 1) + 0.6, y1, 'pop', 0.3, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_ok1', f'<div class="pm ok tick">{OK}</div>', 'left:990px;top:300px;width:50px;height:50px;', ch('L11', 3) - 0.05, y1, 'pop', 0.25, 'fade', 0.15, parent='camZ10', z=7)
    el('Z_ok2', f'<div class="pm ok tick">{OK}</div>', 'left:990px;top:430px;width:50px;height:50px;', ch('L11', 4) - 0.05, y1, 'pop', 0.25, 'fade', 0.15, parent='camZ10', z=7)
    el('Z_pl2', '<div class="chip azul2 dos2"><b>7 días hábiles</b><br><small>mientras se actualiza la central</small></div>', 'left:260px;top:600px;width:560px;height:130px;', ch('L11', 2) - 0.1, y1, 'up', 0.3, 'fade', 0.15, parent='camZ10', z=6)
    SFX.extend([(k1, 'pop', 0.8), (k1 + 0.4, 'whoosh', 0.4), (ch('L11', 1) - 0.1, 'pop', 0.8), (ch('L11', 1) + 0.35, 'whoosh', 0.4),
                (ch('L11', 1) + 0.6, 'pop', 0.8), (ch('L11', 2) - 0.1, 'pop', 0.7), (ch('L11', 3) - 0.05, 'tick', 1.0), (ch('L11', 4) - 0.05, 'tick', 1.0)])

    # ---------- ESCENA F2: vuelta al Estudio: guarda tus pruebas
    g0p, g1p = S['L12'] - 0.15, S['L13'] - 0.15
    SFX.append((g0p - W_, 'whoosh', 0.9))
    cam('camF2', g0p, g1p, [g0p, g1p, 1.0, 1.05, 0, 0, 0, 0], orig='1000px 520px')
    estudio_set('F2', g0p, g1p, 'camF2')
    el('F_prh', '<div class="prh">GUARDA TUS PRUEBAS</div>', 'left:598px;top:52px;width:414px;height:66px;', g0p + 0.05, g1p, 'down', 0.3, 'fade', 0.15, parent='camF2', z=6)
    filas = [('comprobante', 'Comprobantes<br>de pago', ch('L12', 0, 1) - 0.25), ('carta', 'Solicitud<br>con cargo', ch('L12', 1, 1) - 0.35)]
    for k, (ic, tx, tt) in enumerate(filas):
        y = 150 + 170 * k
        el(f'F_t{k}', f'<div class="prow"><div class="ric">{icono(ic)}</div><div class="rtx">{tx}</div></div>', f'left:610px;top:{y}px;width:390px;height:140px;', g0p + 0.1 + 0.15 * k, g1p, 'left', 0.3, 'fade', 0.15, parent='camF2', z=7)
        el(f'F_c{k}', f'<div class="pm ok tick">{OK}</div>', f'left:940px;top:{y + 42}px;width:56px;height:56px;', tt, g1p, 'pop', 0.25, 'fade', 0.15, parent='camF2', z=8)
        SFX.append((tt, 'tick', 1.0))
    SFX.append((g0p + 0.1, 'pop', 0.7))

    # corte a escena: si no cumplen (Indecopi)
    def corte(cid, t0, t1, bg, actores, titulo, icono_html, detalle_html, tdet, extra=None):
        SFX.append((t0 - W_, 'whoosh', 0.8))
        cam(cid, t0, t1, [t0, t1, 1.0, 1.05, 0, 0, 0, 0], z=20, orig='540px 640px')
        el(cid + '_bg', img(bg), 'left:0;top:0;width:1080px;height:1060px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=cid, z=1)
        for k, (h_, st, z) in enumerate(extra or []):
            el(f'{cid}_x{k}', h_, st, t0, t1, 'none', 0.1, 'none', 0.1, parent=cid, z=z)
        for k, (png, cx, feet, z) in enumerate(actores):
            el(f'{cid}_a{k}', img(png), char(png, cx, feet), t0, t1, 'none', 0.1, 'none', 0.1, parent=cid, z=z)
        tdet = min(max(tdet, t0 + 2.1), t1 - 2.0)
        el(cid + '_card', f'<div class="xcard"><div class="xic">{icono_html}</div><div class="xtx"><div class="xt">{titulo}</div></div></div>', 'left:110px;top:12px;width:860px;height:190px;', t0 + 0.1, tdet, 'down', 0.35, 'fade', 0.15, z=26)
        el(cid + '_det', f'<div class="xdet"><div>{detalle_html}</div></div>', 'left:110px;top:12px;width:860px;height:190px;', tdet, t1, 'pop', 0.3, 'fade', 0.15, z=27)
        SFX.append((t0 + 0.1, 'pop', 0.7)); SFX.append((tdet, 'pop', 0.8))
    x0, x1 = S['L13'] - 0.15, S['L14'] - 0.25
    corte('X1', x0, x1, 'bg_indecopi.png', [('gladys_preocupada.png', 230, PIE, 7), ('funcionario.png', 850, 1080, 4)],
          'SI NO<br>CUMPLEN', icono('libro'), '<span style="font-size:40px">Reclama por escrito al banco<br><b>o</b> denuncia ante Indecopi</span>', ch('L13', 1) + 0.6,
          extra=[('<div class="most2"><div class="mtop2"></div><div class="mfront2 az"><div class="msign2">PROTECCIÓN<br>AL CONSUMIDOR</div></div></div>', 'left:600px;top:650px;width:480px;height:420px;', 6)])

    # ---------- ESCENA G: la salida de la historia (lo que hizo Gladys)
    g0, g1 = S['L14'] - 0.25, S['L15'] - 0.25
    SFX.append((g0 - W_, 'whoosh', 0.9))
    cam('camG', g0, g1, [g0, g1, 1.0, 1.05, 0, -20, 0, 0], orig='540px 640px')
    el('G_bg', img('bg_bodega.png'), 'left:0;top:0;width:1080px;height:1060px;', g0, g1, 'none', 0.1, 'none', 0.1, parent='camG', z=1)
    el('G_gl', img('gladys_feliz.png'), char('gladys_feliz.png', 330, PIE), g0, g1, 'left', 0.4, 'none', 0.1, loop='breath', parent='camG', z=5)
    el('G_doc', '<div class="folder"><span>CONSTANCIA</span></div>', 'left:500px;top:712px;width:236px;height:106px;', g0 + 0.3, g1, 'pop', 0.3, 'none', 0.1, parent='camG', z=6)
    el('G_check', '<div class="lst"><div class="lsth">CON AYUDA LEGAL, GLADYS:</div><div class="lsti"><i></i>Pidió su constancia</div><div class="lsti"><i></i>Pidió el aviso de la SBS</div></div>',
       'left:110px;top:12px;width:860px;height:188px;', g0 + 0.1, g1, 'down', 0.35, 'none', 0.1, z=7)
    for k, tt in enumerate((ch('L14', 1, 1) - 0.45, ch('L14', 2, 1) - 0.4)):
        el(f'G_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:145px;top:{78 + 60 * k}px;width:50px;height:50px;', tt, g1, 'pop', 0.25, 'none', 0.1, z=8)
        SFX.append((tt, 'tick', 1.0))

    # ---------- ESCENA R: vuelta al Estudio: el candado del inicio se abre («Como te prometí») + advertencia
    r0, r1 = S['L15'] - 0.25, S['L16'] - 0.25
    SFX.append((r0 - W_, 'whoosh', 0.9))
    cam('camR', r0, r1, None, orig='1000px 520px', keys=[[r0, r1, 1.0, 1.05, 0, 0, 0, 0]])
    estudio_set('R', r0, r1, 'camR')
    t_open = ch('L15', 3) - 0.1
    el('R_lock1', candado_card(False, vertical=True), 'left:610px;top:118px;width:390px;height:590px;', r0 + 0.05, t_open, 'pop', 0.3, 'none', 0.1, parent='camR', z=7)
    el('R_lock2', candado_card(True, vertical=True), 'left:610px;top:118px;width:390px;height:590px;', t_open, r1, 'punch', 0.3, 'none', 0.1, parent='camR', z=7)
    el('R_lock2s', detalle('la central <b>privada</b>,<br>desde que recibe<br>la información', 'ok'), 'left:610px;top:486px;width:390px;height:222px;', t_open + 0.3, r1, 'up', 0.28, 'none', 0.1, parent='camR', z=8)
    el('R_ojo', '<div class="chip oro dos3">⚠ Actualizar no es<br>borrar tu historial</div>', 'left:600px;top:728px;width:410px;height:112px;', S['L15b'] - 0.1, r1, 'pop', 0.3, 'none', 0.1, parent='camR', z=8)
    SFX.extend([(r0 + 0.05, 'pop', 0.8), (t_open, 'candado', 1.0), (t_open + 0.05, 'ding', 0.35), (t_open + 0.3, 'pop', 0.7), (S['L15b'] - 0.1, 'pop', 0.8)])

    refs = [(S['L07'] - 0.2, S['L08'] - 0.1, 'Normas vigentes al martes 29 de diciembre de 2026'),
            (S['L08'] - 0.1, S['L09'] - 0.15, 'Art. 13.1, Ley 28587 (incorporado por la Ley 32327)'),
            (S['L09'] - 0.15, S['L10'] - 0.15, 'Res. SBS 01741-2026 (art. 41-B): constancia sin costo'),
            (S['L10'] - 0.15, S['L11'] - 0.1, 'Art. 13.1, Ley 28587: el banco informa tu pago a la SBS'),
            (S['L11'] - 0.1, S['L12'] - 0.15, 'Art. 13.2, Ley 28587: 7 días hábiles desde tu solicitud'),
            (S['L12'] - 0.15, S['L13'] - 0.15, 'Información general; cada caso requiere evaluación'),
            (S['L13'] - 0.15, S['L14'] - 0.25, 'Respuesta al reclamo: 15 días hábiles (art. 88.1, Ley 29571)'),
            (S['L15'] - 0.25, S['L16'] - 0.25, 'Art. 42.3, Ley 29571 (modificado por la Ley 32327)'),
            (S['L16'] - 0.25, S['L17'] - 0.2, 'Información general; cada caso requiere evaluación')]
    for k, (a, b, tx) in enumerate(refs):
        el(f'ref{k}', f'<div class="ref">{tx}</div>', 'left:40px;top:1496px;width:1000px;height:54px;', a, b, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA H: el Estudio (los 3 abogados al decir el nombre)
    h0, h1 = S['L16'] - 0.25, S['L17'] - 0.2
    SFX.append((h0 - W_, 'whoosh', 0.9))
    el('H_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1060px;', h0, fin, 'none', 0.1, 'none', 0.1, z=1)
    cam('camH', h0, h1, [h0, h1, 1.0, 1.07, 0, 0, 0, 0], z=3, orig='540px 760px')
    el('H_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:34px;width:700px;height:236px;', h0 + 0.1, fin, 'down', 0.45, 'none', 0.1, loop='breath', z=4)
    hG = 600
    el('H_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 250, 1012, hG), h0, h1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camH', z=5)
    el('H_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, 1012, hG), h0, h1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camH', z=6)
    el('H_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 830, 1012, hG), h0, h1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camH', z=5)
    el('H_chip1', '<div class="chip azul">Tu reclamo y tu denuncia</div>', 'left:190px;top:290px;width:700px;height:74px;', ch('L16', 1) - 0.1, h1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.append((ch('L16', 1) - 0.1, 'pop', 0.9))

    # ---------- ESCENA I: WhatsApp, guardar, enviar y seguir
    i0 = h1
    hH = 420; piesH = 1040
    cam('camI', i0, fin, [i0, fin, 1.0, 1.03, 0, 0, 0, 0], z=4, orig='540px 1000px')
    el('I_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 330, piesH, hH), i0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camI', z=5)
    el('I_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, piesH, hH), i0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camI', z=6)
    el('I_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 750, piesH, hH), i0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camI', z=5)
    el('I_wa', whatsapp(), 'left:110px;top:290px;width:860px;height:322px;', i0, S['L18'] - 0.2, 'pop', 0.4, 'none', 0.1, z=8)
    t_fl = ch('L17', 2, 1) - 0.45
    el('I_peru', f'<div class="waperu2">Atendemos en todo el Perú <span style="visibility:hidden;display:inline-flex">{bandera(44)}</span></div>', 'left:110px;top:540px;width:860px;height:56px;', ch('L17', 2) - 0.05, t_fl, 'fade', 0.3, 'none', 0.1, z=9)
    el('I_peru2', f'<div class="waperu2">Atendemos en todo el Perú {bandera(44)}</div>', 'left:110px;top:540px;width:860px;height:56px;', t_fl, S['L18'] - 0.2, 'none', 0.1, 'none', 0.1, z=9)
    SFX.extend([(ch('L17', 1, 1) + 0.25, 'ding', 0.4), (t_fl, 'pop', 0.7)])
    el('I_cta', cta(), 'left:110px;top:292px;width:860px;height:262px;', S['L18'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', z=8)
    SFX.append((S['L18'] - 0.2, 'pop', 0.9))
    t_sig = ch('L18', 1) + 0.6
    t_tap = min(E['L18'] + 0.3, fin - 2.0)
    el('I_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:586px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', z=9)
    el('I_tap', '<div class="tap"></div>', 'left:500px;top:574px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, z=10)
    el('I_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:586px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, z=9)
    t_btn = min(E['L18'] + 0.25, fin - 2.05)
    el('I_btn', f'<div class="wabtn">{WAICO}<b>942&nbsp;437&nbsp;464</b></div>', 'left:220px;top:1318px;width:640px;height:104px;', t_btn, fin, 'pop', 0.35, 'none', 0.1, loop='pulse', parent='root', z=46)
    SFX.extend([(t_sig, 'pop', 0.8), (t_tap, 'pop', 0.9), (t_btn, 'ding', 0.18)])'''

GRAFICOS = r'''FLECHA = '<svg viewBox="0 0 220 70" width="100%" height="100%" preserveAspectRatio="none"><path d="M12 35h170" stroke="#FFD24A" stroke-width="12" stroke-linecap="round"/><path d="M168 12l40 23-40 23z" fill="#FFD24A"/></svg>'
WAICO = '<svg viewBox="0 0 64 64" width="72" height="72"><circle cx="32" cy="32" r="30" fill="#fff"/><path fill="#25D366" d="M32 12a20 20 0 0 0-17.3 30l-2.7 9.8 10-2.6A20 20 0 1 0 32 12zm0 36.4a16.3 16.3 0 0 1-8.3-2.3l-.6-.4-6 1.6 1.6-5.8-.4-.6A16.4 16.4 0 1 1 32 48.4zm9-12.2c-.5-.2-2.9-1.4-3.3-1.6s-.8-.2-1.1.2-1.3 1.6-1.5 2-.6.3-1.1.1a13.4 13.4 0 0 1-6.6-5.8c-.5-.9.5-.8 1.4-2.6a.9.9 0 0 0 0-.8c0-.2-1.1-2.6-1.5-3.6s-.8-.8-1.1-.8h-1a1.8 1.8 0 0 0-1.3.6 5.5 5.5 0 0 0-1.7 4.1 9.6 9.6 0 0 0 2 5.1 21.9 21.9 0 0 0 8.4 7.4c3.1 1.3 4.3 1.4 5.9 1.2a5 5 0 0 0 3.3-2.3 4.1 4.1 0 0 0 .3-2.3c-.1-.2-.4-.3-.9-.5z"/></svg>'

def reporte(mini=False):
    if mini:
        return """<div class="rep mini"><div class="reph"><i></i>CENTRAL DE RIESGO</div>
<div class="repe"><span>Estado</span><em>DEUDA VENCIDA</em></div></div>"""
    return """<div class="rep"><div class="reph"><i></i>CENTRAL DE RIESGO</div>
<div class="repr"><span>Titular</span><b>Gladys</b></div>
<div class="repr"><span>Tarjeta de crédito</span><b>S/&nbsp;4&nbsp;800</b></div>
<div class="repe"><span>Estado</span><em>DEUDA VENCIDA</em></div></div>"""

def voucher():
    return """<div class="vou"><div class="vouh">PAGO TOTAL</div><div class="voum">S/&nbsp;4&nbsp;800</div>
<div class="voud">Tarjeta de crédito · deuda atrasada</div></div>"""

def solicitud(estado='eval'):
    chip = '<div class="solc ev">EN EVALUACIÓN…</div>' if estado == 'eval' else '<div class="solc no">DENEGADO</div>'
    return f"""<div class="sol"><div class="solh">SOLICITUD DE PRÉSTAMO</div><div class="solm">S/&nbsp;20&nbsp;000</div>{chip}</div>"""

def nodo(ic, tx):
    return f"""<div class="nodo"><div class="nic">{ic}</div><div class="ntx">{tx}</div></div>"""

def calendario(fecha, anio, nota_):
    return f"""<div class="cal"><div class="calh"><i></i><i></i></div><div class="calm">{fecha}</div><div class="cala">{anio}</div><div class="caln">{nota_}</div></div>"""
'''

CANDADO_ICONOS_EXTRA = r'''
     'banco': '<svg viewBox="0 0 120 120"><path d="M10 44L60 14l50 30z" fill="#17707A"/><rect x="14" y="44" width="92" height="10" fill="#0F5E54"/><rect x="22" y="58" width="12" height="38" fill="#9AA6B8"/><rect x="44" y="58" width="12" height="38" fill="#9AA6B8"/><rect x="64" y="58" width="12" height="38" fill="#9AA6B8"/><rect x="86" y="58" width="12" height="38" fill="#9AA6B8"/><rect x="12" y="96" width="96" height="12" rx="3" fill="#0F5E54"/><text x="60" y="40" font-size="14" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#FFFFFF">S/</text></svg>',
     'sbs2': '<svg viewBox="0 0 120 120"><path d="M10 44L60 12l50 32z" fill="#1F3358"/><rect x="14" y="44" width="92" height="10" fill="#0F1D3A"/><rect x="22" y="58" width="12" height="38" fill="#C9D5E1"/><rect x="44" y="58" width="12" height="38" fill="#C9D5E1"/><rect x="64" y="58" width="12" height="38" fill="#C9D5E1"/><rect x="86" y="58" width="12" height="38" fill="#C9D5E1"/><rect x="12" y="96" width="96" height="12" rx="3" fill="#0F1D3A"/><text x="60" y="40" font-size="15" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#FFD24A">SBS</text></svg>','''

CSS_EXTRA = r'''
.relojg{width:100%;height:100%;filter:drop-shadow(0 16px 30px #000a)}.relojg svg{width:100%;height:100%}
.grande{width:100%;height:100%;display:flex;align-items:center;justify-content:center;text-align:center;font-family:InterBlack;font-size:104px;line-height:1.0;color:#FFD24A;-webkit-text-stroke:3px #0F1D3A;text-shadow:0 10px 30px #000a}
.chip.verde.grande2{font-family:InterBlack;font-size:50px;letter-spacing:2px}
.diagbg{width:100%;height:100%;background:radial-gradient(ellipse at 50% 40%,#1D3A6E 0%,#122651 50%,#0B1730 90%),#0F1D3A;
 background-image:radial-gradient(ellipse at 50% 40%,#1D3A6Ecc 0%,#122651cc 50%,#0B1730 90%),linear-gradient(#ffffff0a 2px,transparent 2px),linear-gradient(90deg,#ffffff0a 2px,transparent 2px);
 background-size:100% 100%,60px 60px,60px 60px}
.nodo{width:100%;height:100%;background:linear-gradient(#FFFFFF,#EEF3FA);border-radius:26px;border:5px solid #FFD24A;box-shadow:0 14px 34px #0009;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:10px}
.nic{width:150px;height:150px;display:flex;align-items:flex-end;justify-content:center}.nic svg{width:100%;height:100%}
.ntx{font-weight:700;font-size:34px;color:#0F1D3A;line-height:1.05;text-align:center;white-space:nowrap}
.nodo.rec{justify-content:space-evenly;padding:14px 64px 14px 14px}
.rl{width:100%;font-weight:700;font-size:31px;line-height:1.1;color:#0F1D3A;text-align:left;padding:8px 0 8px 12px;border-left:8px solid #17707A}
.flt{width:100%;height:100%;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:34px;color:#fff;white-space:nowrap;text-shadow:0 3px 10px #000a}
.chip.azul2.dos2{flex-direction:column;line-height:1.15;font-size:34px;white-space:normal;text-align:center}.chip.azul2.dos2 b{color:#FFD24A;font-size:40px}.chip.azul2.dos2 small{font-size:26px;font-weight:500;color:#D5E0EE}
.chip.oro.dos3{flex-direction:column;line-height:1.12;font-size:32px;white-space:normal;text-align:center}
.rep{width:100%;height:100%;background:#FFFFFF;border-radius:26px;border:6px solid #1E293B;box-shadow:0 18px 40px #0008;padding:22px 26px;color:#0F1D3A}
.reph{display:flex;align-items:center;gap:12px;font-weight:700;font-size:34px;letter-spacing:1px;color:#0F1D3A;border-bottom:4px solid #E5484D;padding-bottom:10px;margin-bottom:14px}
.reph i{display:block;width:26px;height:26px;border-radius:50%;background:#E5484D;box-shadow:0 0 0 6px #E5484D33}
.repr{display:flex;justify-content:space-between;align-items:center;font-size:30px;font-weight:500;color:#4A5568;padding:12px 0;border-bottom:2px dashed #D5DCE6}.repr b{color:#0F1D3A;font-weight:700;font-size:32px;white-space:nowrap}
.repe{display:flex;justify-content:space-between;align-items:center;gap:14px;font-size:30px;font-weight:500;color:#4A5568;padding:18px 0 0}.repe em{font-style:normal;font-family:InterBlack;font-size:30px;color:#fff;background:#E5484D;border-radius:14px;padding:8px 14px;white-space:nowrap}
.rep.mini{padding:16px 22px}.rep.mini .reph{font-size:30px}.rep.mini .repe em{font-size:28px}
.vou{position:relative;width:100%;height:100%;background:#FFFFFF;border-radius:20px;box-shadow:0 18px 40px #0008;padding:26px 28px;text-align:center;color:#0F1D3A;border-top:16px solid #22C55E}
.vouh{font-weight:700;font-size:36px;letter-spacing:3px;color:#1E7B45}.voum{font-family:InterBlack;font-size:78px;line-height:1.2;color:#0F1D3A;white-space:nowrap}
.voud{font-weight:500;font-size:27px;color:#4A5568}
.sellito.verde{border-color:#22C55E;color:#1A9E4B}
.sol{width:100%;height:100%;background:#FBF8F1;border-radius:24px;border:6px solid #1F3358;box-shadow:0 18px 40px #0008;padding:14px 26px;text-align:center;color:#1F3358}
.solh{font-weight:700;font-size:28px;letter-spacing:1px;white-space:nowrap}.solm{font-family:InterBlack;font-size:70px;line-height:1.2;color:#0F1D3A;white-space:nowrap}
.solc{margin:4px auto 0;width:max-content;font-family:InterBlack;font-size:32px;letter-spacing:2px;border-radius:14px;padding:6px 22px}
.solc.ev{background:#FFD24A;color:#0F1D3A}.solc.no{background:#E5484D;color:#fff;box-shadow:0 0 0 5px #E5484D44}
.folder{padding:0 14px}
'''
