TABS = [('HOY', 'te notifican'), ('3 DÍAS', 'hábiles · responde'), ('DESPUÉS', 'si no pagas')]

IC_DOC = '<svg viewBox="0 0 120 120"><path d="M26 10h50l22 22v78H26z" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M76 10v22h22" fill="#E2E8F0" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M40 52h44M40 68h44M40 84h30" stroke="#9AA6B8" stroke-width="6" stroke-linecap="round"/></svg>'
IC_RELOJ = '<svg viewBox="0 0 120 120"><circle cx="60" cy="66" r="46" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="6"/><rect x="50" y="6" width="20" height="12" rx="4" fill="#0F1D3A"/><path d="M60 66V36M60 66l20 12" stroke="#1A9E4B" stroke-width="8" stroke-linecap="round"/><circle cx="60" cy="66" r="6" fill="#0F1D3A"/></svg>'
IC_BANCO = '<svg viewBox="0 0 120 120"><path d="M10 44L60 14l50 30z" fill="#1F3358" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="16" y="44" width="88" height="10" fill="#0F1D3A"/><g fill="#9AA6B8"><rect x="24" y="58" width="12" height="36"/><rect x="46" y="58" width="12" height="36"/><rect x="68" y="58" width="12" height="36"/><rect x="88" y="58" width="12" height="36"/></g><rect x="12" y="96" width="96" height="12" rx="3" fill="#0F1D3A"/><circle cx="60" cy="32" r="7" fill="#FFD24A"/></svg>'
IC_FOTO = '<svg viewBox="0 0 120 120"><rect x="12" y="24" width="96" height="76" rx="12" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><path d="M20 90l26-30 18 18 14-14 22 26z" fill="#5F8F6B"/><circle cx="84" cy="46" r="9" fill="#FFD24A"/></svg>'
IC_RECIBO = '<svg viewBox="0 0 120 120"><path d="M28 10h64v100l-10-8-11 8-11-8-10 8-11-8-11 8z" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M40 36h40M40 52h40M40 68h26" stroke="#9AA6B8" stroke-width="6" stroke-linecap="round"/><text x="60" y="94" font-size="18" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#1A9E4B">S/</text></svg>'
IC_FOLDER = '<svg viewBox="0 0 120 120"><path d="M8 30h40l10 12h54v62H8z" fill="#F2C14E" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><rect x="24" y="52" width="72" height="40" rx="4" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="4"/><path d="M34 64h52M34 76h36" stroke="#9AA6B8" stroke-width="5" stroke-linecap="round"/></svg>'
IC_LISTA = '<svg viewBox="0 0 120 120"><rect x="18" y="10" width="84" height="100" rx="10" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><g fill="#E5484D"><circle cx="38" cy="36" r="7"/><circle cx="38" cy="60" r="7"/><circle cx="38" cy="84" r="7"/></g><path d="M54 36h34M54 60h34M54 84h26" stroke="#9AA6B8" stroke-width="6" stroke-linecap="round"/></svg>'
XMINI = '<svg viewBox="0 0 40 40" width="26" height="26"><circle cx="20" cy="20" r="18" fill="#E5484D"/><path d="M13 13l14 14M27 13L13 27" stroke="#fff" stroke-width="5" stroke-linecap="round"/></svg>'
MESES = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SET', 'OCT', 'NOV', 'DIC']


def tab_html(lb, sb, est=''):
    return f'<div class="tab{(" " + est) if est else ""}"><b>{lb}</b><span>{sb}</span></div>'


def sentencia_alim():
    return ('<div class="sent"><div class="sh">SENTENCIA</div><div class="ss">Pensión de alimentos</div>'
            '<div class="srow"><span>Monto</span><b>S/&nbsp;500 al mes</b></div>'
            '<div class="srow on"><span>Pago</span><b>Cuenta de ahorros</b></div>'
            '<div class="sl"></div><div class="sl s"></div><div class="sfirma" style="font-size:23px;color:#334155;font-weight:700">Juzgado de Paz Letrado</div></div>')


def cuenta(txt_b, txt_em=''):
    em = f'<em>{txt_em}</em>' if txt_em else ''
    return (f'<div class="cuenta2"><div class="ci">{IC_BANCO}</div><div class="ct"><span>Cuenta de ahorros</span>'
            f'<b>{txt_b}</b>{em}</div></div>')


def recibo_x():
    return ('<div class="recibo"><div class="rh">RECIBO</div><div class="rln"></div><div class="rln"></div><div class="rln s"></div>'
            f'<div class="rx"><svg viewBox="0 0 100 100" width="150" height="150"><path d="M18 18l64 64M82 18L18 82" stroke="#E5484D" stroke-width="14" stroke-linecap="round"/></svg></div></div>')


def construir():
    ELS.clear(); SFX.clear(); CNTS.clear()
    fin = TOTAL
    W_ = 0.32   # el whoosh empieza antes del corte seco
    PIE = 1012
    # ---------- elementos fijos
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Historia ilustrativa · Familia</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)

    # ---------- ESCENA A: gancho (12 × S/ 500 pagados en la mano = S/ 6 000 que te pueden cobrar) + pestañas + candado
    a0, a1 = COVER, S['L03'] - 0.16
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='300px 700px')
    el('A_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_ra', img('raul_efectivo_preo.png'), char('raul_efectivo_preo.png', 300, PIE, 640), a0, a1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camA', z=6)
    el('A_q', '<div class="hook hook2"><b>EN EFECTIVO Y SIN RECIBO</b></div>', 'left:40px;top:14px;width:1000px;height:130px;', T0, S['L02'] - 0.1, 'punch', 0.35, 'fade', 0.2, z=9)
    t_p1 = T0 + 0.6; t_p2 = T0 + 1.1
    el('A_p1', '<div class="precio a"><b style="font-size:56px">12 × S/&nbsp;500</b><span>pagados en la mano</span></div>', 'left:40px;top:222px;width:450px;height:160px;', t_p1, a1, 'pop', 0.3, 'none', 0.1, z=8)
    el('A_o', '<div class="ocirc" style="font-size:50px">=</div>', 'left:500px;top:262px;width:80px;height:80px;', t_p2 - 0.25, a1, 'pop', 0.25, 'none', 0.1, z=9)
    el('A_p2', '<div class="precio r"><b id="cntA">S/&nbsp;0</b><span>que te pueden cobrar</span></div>', 'left:590px;top:222px;width:450px;height:160px;', t_p2, a1, 'pop', 0.3, 'none', 0.1, loop='beat', z=8)
    CNTS.append(['cntA', t_p2 + 0.05, t_p2 + 1.25, 6000, 'S/&nbsp;'])
    SFX.extend([(T0, 'pop', 0.8), (t_p1, 'ding', 0.35), (t_p2 - 0.25, 'pop', 0.5), (t_p2, 'sello', 0.5), (t_p2 + 1.25, 'ding', 0.3)])
    t_mt = T0 + 1.6
    el('A_mt', '<div class="minitabs"><i>HOY</i><i>3 DÍAS HÁBILES</i><i>DESPUÉS</i></div>', 'left:500px;top:404px;width:540px;height:66px;', t_mt, a1, 'up', 0.3, 'none', 0.1, z=8)
    SFX.append((t_mt, 'pop', 0.6))
    t_er = fr('L01', 1, 0.35)
    el('A_err', '<div class="sellito vivo" style="font-size:29px;letter-spacing:1px">ERROR QUE CUESTA CARO</div>', 'left:450px;top:862px;width:460px;height:88px;', t_er, a1, 'stamp', 0.3, 'none', 0.1, rot=-4, z=8)
    SFX.append((t_er, 'sello', 0.5))
    lk = ('<div class="lockh"><div class="lkic">' + LOCK_C + '</div><div class="lktx"><span>AL FINAL TE DIGO</span>'
          '<b style="font-size:42px;line-height:1.05">LA FORMA SEGURA<br>DE PAGARLA</b></div></div>')
    el('A_lock', lk, 'left:140px;top:14px;width:800px;height:190px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: viernes 1 de enero de 2027: Raúl le lleva a su hijo la pensión de enero, S/ 500
    b0, b1 = S['L03'] - 0.16, S['L04'] - 0.14
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.05, 0, 0, 0, 0], orig='540px 760px')
    el('B_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_cal', calendario('viernes 1 de enero', '2027', 'Año Nuevo'), 'left:600px;top:24px;width:440px;height:236px;', b0 + 0.3, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(b0 + 0.1, 'whoosh', 0.5), (b0 + 0.3, 'flip', 0.35)])
    el('B_ma', img('mama_recibe.png'), char('mama_recibe.png', 760, PIE, 620), b0, b1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_ni', img('nino_feliz.png'), char('nino_feliz.png', 960, PIE, 620), b0, b1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camB', z=5)
    t_ra = ch('L03', 1) - 0.05
    el('B_ra', img('raul_efectivo.png'), char('raul_efectivo.png', 280, PIE, 620), t_ra, b1, 'left', 0.4, 'none', 0.1, loop='breath', parent='camB', z=6)
    t_500 = fr('L03', 1, 0.78)
    el('B_500', '<div class="chip oro2" style="font-size:30px">PENSIÓN DE ENERO: S/&nbsp;500</div>', 'left:40px;top:60px;width:540px;height:84px;', t_500, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(t_ra, 'pop', 0.7), (t_500, 'ding', 0.4)])

    # ---------- ESCENA C: el juez le ordenó abrir una cuenta de ahorros; él prefiere darla en la mano
    c0, c1 = S['L04'] - 0.14, S['L05'] - 0.16
    SFX.append((c0 - W_, 'whoosh', 0.9))
    cam('camC', c0, c1, [c0, c1, 1.04, 1.08, 0, 0, 0, 0], orig='540px 760px')
    el('C_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=1)
    t_mano = fr('L04', 1, 0.55)
    el('C_ra1', img('raul_efectivo.png'), char('raul_efectivo.png', 280, PIE, 620), c0, t_mano, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=6)
    el('C_ra2', img('raul_da.png'), char('raul_da.png', 280, PIE, 620), t_mano, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=6)
    el('C_ma1', img('mama_recibe.png'), char('mama_recibe.png', 760, PIE, 620), c0, t_mano, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    el('C_ma2', img('mama_billetes.png'), char('mama_billetes.png', 760, PIE, 620), t_mano, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    el('C_ni', img('nino_feliz.png'), char('nino_feliz.png', 960, PIE, 620), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    t_se = fr('L04', 0, 0.12)
    el('C_sent', sentencia_alim(), 'left:40px;top:16px;width:520px;height:330px;', t_se, c1, 'pop', 0.3, 'none', 0.1, z=8)
    t_cu = fr('L04', 0, 0.62)
    el('C_cu', cuenta('Solo para la pensión'), 'left:590px;top:60px;width:450px;height:150px;', t_cu, c1, 'pop', 0.3, 'none', 0.1, z=8)
    el('C_mano', '<div class="sellito rojo" style="font-size:40px">EN LA MANO</div>', 'left:330px;top:390px;width:380px;height:96px;', t_mano + 0.1, c1, 'stamp', 0.3, 'none', 0.1, rot=-3, z=9)
    SFX.extend([(t_se, 'flip', 0.45), (t_cu, 'pop', 0.8), (t_mano, 'pop', 0.6), (t_mano + 0.1, 'sello', 0.5)])

    # ---------- ESCENA D: «Hay confianza» · nunca pide recibo: ese es su error
    d0, d1 = S['L05'] - 0.16, S['L07'] - 0.16
    SFX.append((d0 - W_, 'whoosh', 0.9))
    cam('camD', d0, d1, [d0, d1, 1.0, 1.04, 0, 0, 0, 0], orig='300px 760px')
    el('D_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=1)
    el('D_ra', img('raul_feliz.png'), char('raul_feliz.png', 300, PIE, 660), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=6)
    el('D_ma', img('mama_billetes.png'), char('mama_billetes.png', 800, PIE, 620), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=5)
    el('D_gl', '<div class="globo" style="font-size:46px">«Hay confianza».<i style="left:200px"></i></div>',
       'left:60px;top:150px;width:480px;height:150px;', S['L05'] - 0.05, d1, 'pop', 0.3, 'none', 0.1, z=8)
    t_rc = S['L06'] + 0.05
    el('D_rc', recibo_x(), 'left:620px;top:40px;width:400px;height:300px;', t_rc, d1, 'pop', 0.3, 'none', 0.1, z=8)
    el('D_rc0', '<div class="chip rojo" style="font-size:34px">RECIBOS: NINGUNO</div>', 'left:620px;top:360px;width:400px;height:76px;', t_rc + 0.35, d1, 'pop', 0.3, 'none', 0.1, z=8)
    t_er = fr('L06', 0, 0.72)
    el('D_se', '<div class="sellito vivo" style="font-size:46px">SU ERROR</div>', 'left:390px;top:830px;width:320px;height:100px;', t_er, d1, 'stamp', 0.3, 'none', 0.1, rot=-4, z=9)
    SFX.extend([(S['L05'] - 0.05, 'pop', 0.8), (t_rc, 'flip', 0.5), (t_rc + 0.35, 'pop', 0.7), (t_er, 'sello', 0.5)])

    # ---------- ESCENA E1: meses después, la liquidación: 0 depósitos · 12 pensiones impagas = S/ 6 000 + intereses
    e0, e1 = S['L07'] - 0.16, S['L09'] - 0.15
    SFX.append((e0 - W_, 'whoosh', 0.9))
    el('E_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', e0, e1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camE', e0, e1, [e0, e1, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('E_md', '<div class="chip oro2">MESES DESPUÉS</div>', 'left:40px;top:40px;width:420px;height:84px;', e0 + 0.05, e1, 'down', 0.3, 'none', 0.1, parent='camE', z=6)
    t_lq = fr('L07', 0, 0.55)
    LQX, LQY, LQW = 40, 150, 600
    el('E_lq', '<div class="liq"><div class="lh">LIQUIDACIÓN DE PENSIONES</div><div class="lgr"></div>'
       '</div>',
       f'left:{LQX}px;top:{LQY}px;width:{LQW}px;height:500px;', t_lq, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    cw = (LQW - 36 - 14) / 2
    t_12 = t_lq + 0.3
    for k, m in enumerate(MESES):
        col, row = k // 6, k % 6
        x = LQX + 18 + col * (cw + 14); y = LQY + 64 + 14 + row * 54
        tm = t_12 + 0.09 * k
        el(f'E_m{k}', f'<div class="mesx"><span>{m}</span><b>S/&nbsp;500</b>{XMINI}</div>', f'left:{x:.0f}px;top:{y}px;width:{cw:.0f}px;height:46px;',
           tm, e1, 'pop', 0.25, 'none', 0.1, parent='camE', z=6)
        if k % 3 == 0:
            SFX.append((tm, 'tick', 0.7))
    t_6 = ch('L08', 1) + 0.02
    el('E_hl', '<div class="hlrow2"></div>', f'left:{LQX + 6}px;top:{LQY + 70}px;width:{LQW - 12}px;height:{6 * 54 + 16}px;', ch('L08', 0) + 0.05, t_6, 'zoom', 0.25, 'fade', 0.2, parent='camE', z=7)
    el('E_tot', '<div class="liq" style="background:transparent;box-shadow:none"><div class="lt"><span>TOTAL</span><b id="cntE">S/&nbsp;0</b></div></div>', f'left:{LQX + 18}px;top:{LQY + 500 - 16 - 70}px;width:{LQW - 36}px;height:70px;', t_6, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=7)
    CNTS.append(['cntE', t_6 + 0.05, t_6 + 0.9, 6000, 'S/&nbsp;'])
    SFX.append((ch('L08', 0) + 0.05, 'ding', 0.3))
    SFX.append((t_6 + 1.0, 'sello', 0.45))
    t_int = fr('L08', 1, 0.62)
    el('E_int', '<div class="chip rojo" style="font-size:36px">+ INTERESES</div>', 'left:680px;top:372px;width:340px;height:80px;', t_int, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=7)
    t_cu = ch('L07', 1) + 0.05
    el('E_cu', cuenta('0 depósitos', 'S/&nbsp;0'), 'left:680px;top:150px;width:360px;height:190px;', t_cu, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=6)
    el('E_ra', img('raul_sobre.png'), char('raul_sobre.png', 860, PIE, 560), e0, e1, 'up', 0.35, 'none', 0.1, loop='breath', parent='camE', z=6)
    SFX.extend([(e0 + 0.05, 'pop', 0.7), (t_lq, 'flip', 0.5), (t_cu, 'pop', 0.8), (t_int, 'pop', 0.8)])

    # ---------- ESCENA E2: Francisco en el Estudio: art. 1229 del Código Civil (la prueba del pago)
    f0, f1 = S['L09'] - 0.15, S['L10'] - 0.15
    SFX.append((f0 - W_, 'whoosh', 0.9))
    cam('camE2', f0, f1, [f0, f1, 1.0, 1.04, 0, 0, 0, 0], orig='800px 700px')
    el('E2_bg', img('bg_estudio.png'), 'left:0;top:0;width:1080px;height:1060px;', f0, f1, 'none', 0.1, 'none', 0.1, parent='camE2', z=1)
    el('E2_fr', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 810, PIE, 740), f0, f1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camE2', z=5)
    el('E2_pl', f'<div class="placa"><img src="{LOGO}" style="width:250px"><div style="font-size:17px">Abog. Francisco Aspillaga Muñoz</div></div>',
       'left:690px;top:22px;width:330px;height:132px;', f0, f1, 'down', 0.3, 'none', 0.1, z=7)
    t_ley = fr('L09', 0, 0.3)
    el('E2_ley', '<div class="ley"><div class="lh2">CÓDIGO CIVIL · ART. 1229</div>'
       '<div class="lq">«La prueba del pago incumbe a quien pretende haberlo efectuado».</div></div>',
       'left:40px;top:150px;width:580px;height:300px;', t_ley, f1, 'pop', 0.3, 'none', 0.1, z=7)
    t_lp = ch('L09', 1) - 0.1
    el('E2_lp', '<div class="calc"><small>En palabras simples:</small><span style="font-size:38px">La prueba del pago le toca<br>a quien dice que pagó</span></div>',
       'left:40px;top:480px;width:580px;height:230px;', t_lp, f1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.extend([(f0 + 0.1, 'pop', 0.5), (t_ley, 'flip', 0.5), (t_lp, 'pop', 0.8)])

    # ---------- PESTAÑAS «hoy / 3 días hábiles / después» (formato hoy, mañana y pasado)
    g0 = S['L10'] - 0.15
    h0 = S['L11'] - 0.15
    i0 = S['L13'] - 0.15
    j0 = S['L15'] - 0.15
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

    # ---------- ESCENA F: pestaña 1, HOY: hay salida; no ignores la liquidación y revísala mes por mes
    fF = h0
    SFX.append((g0 - W_, 'whoosh', 0.9))
    el('F_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', g0, fF, 'none', 0.1, 'none', 0.1, z=1)
    cam('camF', g0, fF, [g0, fF, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    t_ti = ch('L10', 1) - 0.05
    el('F_sal', '<div class="sellito verde" style="font-size:52px">¡HAY SALIDA!</div>', 'left:190px;top:136px;width:700px;height:110px;', g0 + 0.1, t_ti, 'stamp', 0.3, 'fade', 0.2, rot=-2, parent='camF', z=7)
    el('F_tit', f'<div class="chip verde grande3" style="font-size:40px"><span class="ic">{IC_DOC}</span>NO IGNORES LA LIQUIDACIÓN</div>', 'left:40px;top:130px;width:1000px;height:110px;', t_ti, fF, 'down', 0.25, 'none', 0.1, parent='camF', z=6)
    el('F_ls', '<div class="lst" style="padding:14px 30px"><div class="lsth">REVISA:</div><div class="lsti"><i></i>Los meses</div><div class="lsti"><i></i>Los montos</div><div class="lsti"><i></i>Los intereses</div></div>',
       'left:40px;top:270px;width:560px;height:290px;', t_ti + 0.25, fF, 'pop', 0.3, 'none', 0.1, parent='camF', z=5)
    for k, f in enumerate((0.58, 0.72, 0.86)):
        tt = fr('L10', 1, f)
        el(f'F_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:72px;top:{338 + 60 * k}px;width:50px;height:50px;', tt, fF, 'pop', 0.25, 'none', 0.1, parent='camF', z=7)
        SFX.append((tt, 'tick', 1.0))
    el('F_ra', img('raul_cel.png'), char('raul_cel.png', 820, 1040, 620), g0, fF, 'up', 0.35, 'none', 0.1, loop='breath', parent='camF', z=6)
    t_cs = fr('L10', 1, 0.62)
    el('F_cs', '<div class="consejo"><b>CONSEJO</b><span>Revísala mes por mes</span></div>', 'left:40px;top:590px;width:560px;height:150px;', t_cs, fF, 'up', 0.3, 'none', 0.1, parent='camF', z=6)
    SFX.extend([(g0 + 0.1, 'sello', 0.45), (t_ti, 'pop', 0.8), (t_ti + 0.25, 'pop', 0.7), (t_cs, 'pop', 0.6)])

    # ---------- ESCENA G: pestaña 2, 3 DÍAS HÁBILES: respóndela con tus pruebas (mensajes, fotos, recibos); el juez las evalúa
    gG = i0
    SFX.append((h0 - W_, 'whoosh', 0.9))
    el('G_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', h0, gG, 'none', 0.1, 'none', 0.1, z=1)
    cam('camG', h0, gG, [h0, gG, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('G_tit', f'<div class="chip verde grande3"><span class="ic">{IC_RELOJ}</span>RESPÓNDELA A TIEMPO</div>', 'left:140px;top:130px;width:800px;height:100px;', h0 + 0.05, gG, 'down', 0.25, 'none', 0.1, parent='camG', z=6)
    t_3d = fr('L11', 0, 0.42)
    el('G_3d', '<div class="calc"><b style="font-size:84px">3 DÍAS HÁBILES</b><small>para responder la liquidación</small></div>', 'left:40px;top:252px;width:1000px;height:170px;', t_3d, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    t_pr = ch('L11', 1) + 0.05
    el('G_pr', '<div class="prs"><div class="prsh">TUS PRUEBAS:</div></div>', 'left:40px;top:446px;width:580px;height:282px;', t_pr, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    items = [(ICONOS_EXTRA['chat'], 'Mensajes: ella confirma', 0.0), (IC_FOTO, 'Fotos', 0.74), (IC_RECIBO, 'Recibos', 0.9)]
    for k, (ic, tx, f) in enumerate(items):
        tt = fr('L11', 1, f)
        el(f'G_p{k}', f'<div class="pri"><span class="pic4">{ic}</span>{tx}</div>', f'left:66px;top:{506 + 70 * k}px;width:530px;height:70px;', tt, gG, 'left', 0.3, 'none', 0.1, parent='camG', z=6)
        SFX.append((tt, 'pop', 0.7))
    t_ps = S['L12'] - 0.05
    el('G_ps', '<div class="sellito verde" style="font-size:34px;letter-spacing:1px">PUEDEN SERVIR COMO PRUEBA</div>', 'left:40px;top:748px;width:640px;height:96px;', t_ps, gG, 'stamp2', 0.3, 'none', 0.1, rot=-2, parent='camG', z=7)
    t_ev = fr('L12', 0, 0.62)
    el('G_ev', '<div class="chip azul" style="font-size:36px">EL JUEZ LAS EVALÚA</div>', 'left:40px;top:862px;width:560px;height:76px;', t_ev, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=7)
    el('G_ra', img('raul_senala.png'), char('raul_senala.png', 840, 1040, 600), h0, gG, 'up', 0.35, 'none', 0.1, loop='breath', parent='camG', z=6)
    SFX.extend([(h0 + 0.05, 'pop', 0.8), (t_3d, 'pop', 0.9), (t_pr, 'flip', 0.4), (t_ps, 'sello', 0.5), (t_ev, 'pop', 0.8)])

    # ---------- ESCENA H: pestaña 3, DESPUÉS: si no pagas lo aprobado: fiscal (omisión), hasta 3 años o servicio comunitario, REDAM
    hH = j0
    SFX.append((i0 - W_, 'whoosh', 0.9))
    el('H_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', i0, hH, 'none', 0.1, 'none', 0.1, z=1)
    cam('camH', i0, hH, [i0, hH, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('H_tit', '<div class="chip rojo">SI NO PAGAS LO APROBADO</div>', 'left:140px;top:130px;width:800px;height:92px;', i0 + 0.05, hH, 'down', 0.25, 'none', 0.1, parent='camH', z=6)
    t_n1 = ch('L13', 1) + 0.05
    el('H_n1', f'<div class="flujo"><span class="fi">{IC_FOLDER}</span><div><b>COPIAS AL FISCAL</b><span>por omisión de asistencia familiar</span></div></div>',
       'left:40px;top:246px;width:620px;height:120px;', t_n1, hH, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_om = ch('L13', 2) + 0.05
    el('H_hl', '<div class="hlrow2"></div>', 'left:30px;top:236px;width:640px;height:140px;', t_om, ch('L13', 3), 'zoom', 0.25, 'fade', 0.2, parent='camH', z=6)
    t_pe = ch('L13', 3) + 0.05
    el('H_pe', '<div class="pena"><b>HASTA 3 AÑOS</b><span>o servicio comunitario<br>(20 a 52 jornadas)</span></div>', 'left:40px;top:382px;width:620px;height:190px;', t_pe, hH, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_rd = S['L14'] + 0.1
    el('H_rd', f'<div class="flujo"><span class="fi">{IC_LISTA}</span><div><b>REDAM</b><span>registro de deudores: 3 cuotas impagas, sucesivas o no</span></div></div>',
       'left:40px;top:588px;width:620px;height:130px;', t_rd, hH, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_cs = ch('L14', 1) - 0.05
    el('H_cs', '<div class="consejo"><b>CONSEJO</b><span>No llegues a eso</span></div>', 'left:40px;top:736px;width:620px;height:130px;', t_cs, hH, 'up', 0.3, 'none', 0.1, parent='camH', z=6)
    el('H_ra', img('raul_sobre_triste.png'), char('raul_sobre_triste.png', 860, 1040, 600), i0, hH, 'up', 0.35, 'none', 0.1, loop='breath', parent='camH', z=6)
    SFX.extend([(i0 + 0.05, 'pop', 0.8), (t_n1, 'flip', 0.5), (t_om, 'ding', 0.3), (t_pe, 'sello', 0.5), (t_rd, 'pop', 0.9), (t_cs, 'pop', 0.7)])

    # ---------- ESCENA I: como te prometí, la forma segura: en la cuenta que ordenó el juez; cada depósito queda registrado
    iI = k0
    t16 = S['L16'] - 0.1
    SFX.append((j0 - W_, 'whoosh', 0.9))
    el('I_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', j0, iI, 'none', 0.1, 'none', 0.1, z=1)
    cam('camI', j0, iI, [j0, iI, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 560px')
    lko = ('<div class="lockh abierto"><div class="lkic">' + LOCK_O + '</div><div class="lktx"><span>COMO TE PROMETÍ:</span>'
           '<b style="font-size:42px">LA FORMA SEGURA</b></div></div>')
    el('I_lk', lko, 'left:140px;top:128px;width:800px;height:170px;', j0 + 0.02, t16, 'pop', 0.35, 'fade', 0.2, parent='camI', z=6)
    t_c1 = j0 + 0.7
    el('I_c1', f'<div class="cmp no"><div class="cmpi">{XX}</div><b>EN LA MANO</b><span>sin recibo</span></div>', 'left:40px;top:330px;width:480px;height:290px;', t_c1, t16, 'pop', 0.3, 'fade', 0.2, parent='camI', z=5)
    t_c2 = ch('L15', 1) + 0.05
    el('I_c2', f'<div class="cmp si"><div class="cmpi">{OK}</div><b style="font-size:40px">EN LA CUENTA</b><span>que ordenó el juez</span></div>', 'left:560px;top:330px;width:480px;height:290px;', t_c2, t16, 'pop', 0.3, 'fade', 0.2, parent='camI', z=5)
    t_vo = ch('L15', 2) + 0.05
    el('I_vo', '<div class="vou"><div class="vouh" style="font-size:28px;letter-spacing:2px">DEPÓSITO REGISTRADO</div><div class="voum">S/&nbsp;500</div><div class="voud">Pensión de enero de 2027</div></div>',
       'left:300px;top:650px;width:480px;height:262px;', t_vo, t16, 'pop', 0.3, 'fade', 0.2, parent='camI', z=6)
    el('I_h1', '<div class="chip verde" style="font-size:40px">TU HIJO RECIBE LO SUYO</div>', 'left:140px;top:150px;width:800px;height:88px;', S['L16'] + 0.05, iI, 'pop', 0.3, 'none', 0.1, parent='camI', z=7)
    t_h2 = fr('L16', 0, 0.62)
    el('I_h2', '<div class="chip oro2" style="font-size:40px">Y TÚ PUEDES PROBARLO</div>', 'left:140px;top:256px;width:800px;height:88px;', t_h2, iI, 'pop', 0.3, 'none', 0.1, parent='camI', z=7)
    el('I_ra', img('raul_feliz.png'), char('raul_feliz.png', 420, PIE, 640), t16, iI, 'up', 0.35, 'none', 0.1, loop='breath', parent='camI', z=6)
    el('I_ni', img('nino_feliz.png'), char('nino_feliz.png', 660, PIE, 640), t16 + 0.15, iI, 'up', 0.35, 'none', 0.1, loop='breath', parent='camI', z=6)
    SFX.extend([(j0 + 0.02, 'pop', 0.8), (j0 + 0.4, 'candado', 0.9), (t_c1, 'pop', 0.7), (t_c2, 'pop', 0.9), (t_vo, 'ding', 0.4),
                (t16, 'whoosh', 0.5), (S['L16'] + 0.05, 'pop', 0.8), (t_h2, 'ding', 0.35)])

    refs = [(COVER, S['L04'] - 0.14, 'Historia ilustrativa: nombres y hechos inventados'),
            (S['L04'] - 0.14, S['L05'] - 0.16, 'Art. 566 del CPC: cuenta de ahorros solo para la pensión'),
            (S['L05'] - 0.16, S['L07'] - 0.16, 'Historia ilustrativa: nombres y hechos inventados'),
            (S['L07'] - 0.16, S['L09'] - 0.15, 'Art. 568 del CPC: liquidación de pensiones e intereses'),
            (S['L09'] - 0.15, g0, 'Art. 1229 del Código Civil: la prueba del pago'),
            (g0, h0, 'Art. 568 del CPC: traslado de la liquidación al obligado'),
            (h0, i0, 'Art. 568 del CPC (3 días) y arts. 141 y 147 (días hábiles)'),
            (i0, j0, 'Art. 566-A CPC · art. 149 Código Penal · Ley 28970'),
            (j0, k0, 'Art. 566 del CPC: la cuenta solo sirve para la pensión'),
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
    el('N_chip1', '<div class="chip azul" style="font-size:36px">Te ayudamos a revisar tu liquidación</div>', 'left:110px;top:290px;width:860px;height:74px;', ch('L17', 1) - 0.1, n1, 'pop', 0.3, 'none', 0.1, z=7)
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
    t_sig = E['L19'] - 0.75
    t_tap = min(E['L19'] + 0.2, fin - 0.6)
    el('O_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:562px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', z=9)
    el('O_tap', '<div class="tap"></div>', 'left:500px;top:550px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, z=10)
    el('O_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:562px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, z=9)
    t_btn = min(E['L19'] + 0.32, fin - 0.5)
    el('O_btn', f'<div class="wabtn">{WAICO}<b>942&nbsp;437&nbsp;464</b></div>', 'left:220px;top:1318px;width:640px;height:104px;', t_btn, fin, 'pop', 0.35, 'none', 0.1, loop='pulse', parent='root', z=46)
    SFX.extend([(t_sig, 'pop', 0.8), (t_tap, 'pop', 0.9), (t_btn, 'ding', 0.18)])

