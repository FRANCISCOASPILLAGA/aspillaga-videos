ICONOS_EXTRA = {
 'familia': '<svg viewBox="0 0 120 120"><circle cx="42" cy="30" r="15" fill="#D29A70" stroke="#0F1D3A" stroke-width="4"/><path d="M20 112V72a22 22 0 0 1 44 0v40z" fill="#5E7F2E" stroke="#0F1D3A" stroke-width="4"/><circle cx="86" cy="58" r="12" fill="#E2AE86" stroke="#0F1D3A" stroke-width="4"/><path d="M71 112V88a15 15 0 0 1 30 0v24z" fill="#F2B632" stroke="#0F1D3A" stroke-width="4"/><path d="M60 88h14" stroke="#0F1D3A" stroke-width="6" stroke-linecap="round"/><path d="M104 22c-6-6-14 0-8 8l8 8 8-8c6-8-2-14-8-8z" fill="#E5484D"/></svg>',
 'corazon': '<svg viewBox="0 0 120 120"><path d="M60 104C20 76 8 52 18 34C28 16 52 18 60 36C68 18 92 16 102 34C112 52 100 76 60 104Z" fill="#E5484D" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><circle cx="40" cy="40" r="7" fill="#fff" opacity=".6"/></svg>',
 'chat': '<svg viewBox="0 0 120 120"><rect x="30" y="6" width="56" height="100" rx="10" fill="#1E293B"/><rect x="36" y="16" width="44" height="76" rx="4" fill="#E9EEF3"/><rect x="40" y="24" width="30" height="12" rx="5" fill="#FFFFFF"/><rect x="48" y="42" width="28" height="12" rx="5" fill="#CFF5DC"/><rect x="40" y="60" width="32" height="12" rx="5" fill="#FFFFFF"/><circle cx="92" cy="92" r="22" fill="#22C55E" stroke="#fff" stroke-width="4"/><path d="M82 92l7 7 13-14" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
 'comisaria': '<svg viewBox="0 0 120 120"><path d="M8 48L60 16l52 32z" fill="#1F3358" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="14" y="48" width="92" height="60" fill="#2F5D8C" stroke="#0F1D3A" stroke-width="4"/><rect x="22" y="58" width="76" height="16" rx="3" fill="#F8FAFC"/><text x="60" y="70" font-size="12" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#0F1D3A">COMISARÍA</text><rect x="50" y="80" width="20" height="28" fill="#F2C14E"/><rect x="24" y="82" width="18" height="14" fill="#DDEBF7"/><rect x="78" y="82" width="18" height="14" fill="#DDEBF7"/></svg>',
}


def icono2(k):
    return ICONOS_EXTRA[k] if k in ICONOS_EXTRA else icono(k)


def opc(ic, tit, sub='', small=''):
    return f'<div class="opc"><div class="oic">{icono2(ic)}</div><b>{tit}</b>' + (f'<span>{sub}</span>' if sub else '') + (f'<small>{small}</small>' if small else '') + '</div>'


def hueco_v(n):
    return f'<div class="hueco v"><div class="hq">{n}</div><div class="hbs"><i></i><i></i></div></div>'


def marco():
    return (f'<div class="marco"><img src="{IMG}/nino_feliz.png" style="height:104px;margin-right:-14px">'
            f'<img src="{IMG}/nino_feliz.png" style="height:88px"></div>')


def sentencia(hl):
    return (f'<div class="sent"><div class="sh">SENTENCIA</div><div class="ss">Régimen de visitas</div>'
            f'<div class="sl"></div><div class="sl s"></div>'
            f'<div class="srow{" on" if hl else ""}"><span>31 DIC. – 1 ENE.</span><b>CON PAPÁ</b></div>'
            f'<div class="sl"></div><div class="sl s"></div><div class="sfirma">Juzgado de Familia</div></div>')


def lock_abierto():
    return f'''<div class="lockh abierto"><div class="lkic">{LOCK_O}</div><div class="lktx"><span>COMO TE PROMETÍ:</span><b>ESTO SÍ PUEDES HACER</b></div></div>'''


def split(pre, t0, t1, apng, gtop, ttop, gbot, tbot, tsw, tbot_fin=None, extra_top=None):
    """diálogo partido: arriba Andrés en su sala, abajo Francisco en el Estudio; quien no habla queda en penumbra"""
    tb, tc, bb, bc = pre + '_tb', pre + '_tc', pre + '_bb', pre + '_bc'
    el(tb, '__HIJOS__', 'left:0;top:0;width:1080px;height:526px;overflow:hidden;', t0, t1, 'none', 0.1, 'none', 0.1, z=2)
    el(tc, '__HIJOS__', 'left:0;top:0;width:1080px;height:526px;transform-origin:230px 300px;', t0, t1, 'none', 0.1, 'none', 0.1,
       kb=[t0, t1, 1.0, 1.05, 0, 0, 0, 0], parent=tb, z=1)
    el(pre + '_tbg', img('bg_sala_media.png'), 'left:0;top:0;width:1080px;height:530px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=tc, z=1)
    el(pre + '_tmar', marco(), 'left:30px;top:104px;width:130px;height:108px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=tc, z=2)
    el(pre + '_ta', img(apng), char(apng, 230, 512, 470), t0, t1, 'none', 0.1, 'none', 0.1, loop='breath', parent=tc, z=3)
    el(pre + '_tn', '<div class="nom2">ANDRÉS · PAPÁ</div>', 'left:770px;top:452px;width:280px;height:58px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=tb, z=6)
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


def construir():
    ELS.clear(); SFX.clear(); CNTS.clear()
    fin = TOTAL
    W_ = 0.32   # el whoosh empieza antes del corte seco (termina antes de la voz)
    PIE = 1012  # pies de los personajes: con el empuje de cámara no tocan el borde de la escena
    # ---------- elementos fijos
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Historia ilustrativa · Familia</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)

    # ---------- ESCENA A: gancho (¿tu ex no te deja ver a tus hijos?) + promesa del final (candado)
    a0, a1 = COVER, S['L03'] - 0.18
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='300px 620px')
    el('A_bg', img('bg_sala.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_an', img('andres_cel_enojado.png'), char('andres_cel_enojado.png', 300, PIE, 860), a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=6)
    el('A_q', '<div class="hook"><b>¿TU EX NO TE DEJA</b><b>VER A TUS HIJOS?</b></div>', 'left:40px;top:14px;width:1000px;height:200px;', T0, S['L02'] - 0.1, 'punch', 0.35, 'fade', 0.2, z=9)
    t_an = fr('L01', 1, 0.45)
    el('A_an2', '<div class="chip rojo">EN AÑO NUEVO</div>', 'left:580px;top:236px;width:440px;height:86px;', t_an, a1, 'pop', 0.3, 'none', 0.1, z=8)
    t_v = ch('L01', 2) + 0.1
    el('A_err', '<div class="sellito vivo">NO COMETAS ESTE ERROR</div>', 'left:470px;top:600px;width:580px;height:96px;', t_v, a1, 'stamp', 0.3, 'none', 0.1, rot=-4, z=8)
    SFX.extend([(T0, 'pop', 0.8), (t_an, 'pop', 0.6), (t_v, 'sello', 0.5)])
    t_no = T0 + 0.7
    el('A_not', '<div class="notif"><div class="nh"><i></i>Mamá de mis hijos · ahora</div><div class="nt">Este año se quedan conmigo. <b>No vengas.</b></div></div>',
       'left:440px;top:356px;width:600px;height:150px;', t_no, a1, 'right', 0.35, 'none', 0.1, z=8)
    el('A_ex', '<div class="ocirc" style="background:#E5484D;color:#fff;border-color:#fff;font-size:40px">!</div>', 'left:350px;top:560px;width:64px;height:64px;', t_no - 0.25, a1, 'pop', 0.25, 'none', 0.1, loop='beat', z=9)
    SFX.extend([(t_no - 0.25, 'pop', 0.6), (t_no, 'ding', 0.3)])
    el('A_lock', candado_card(False), 'left:140px;top:14px;width:800px;height:196px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: hoy, miércoles 30; la sentencia le da a Andrés el Año Nuevo con sus hijos
    b0, b1 = S['L03'] - 0.18, S['L04'] - 0.15
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.05, 0, 0, 0, 0], orig='320px 640px')
    el('B_bg', img('bg_sala.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_mar', marco(), 'left:40px;top:150px;width:150px;height:124px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=3)
    el('B_an', img('andres_feliz.png'), char('andres_feliz.png', 290, PIE, 840), b0, b1, 'left', 0.45, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_cal', calendario('miércoles 30 de diciembre', '2026', 'hoy'), 'left:612px;top:30px;width:430px;height:236px;', b0 + 0.3, b1, 'pop', 0.3, 'none', 0.1, z=8)
    t_s = ch('L03', 1) - 0.05
    el('B_sent', sentencia(False), 'left:612px;top:300px;width:430px;height:380px;', t_s, b1, 'up', 0.35, 'none', 0.1, z=8)
    t_hl = ch('L03', 2) - 0.05
    el('B_sent2', sentencia(True), 'left:612px;top:300px;width:430px;height:380px;', t_hl, b1, 'none', 0.1, 'none', 0.1, z=9)
    SFX.extend([(b0 + 0.3, 'flip', 0.35), (t_s, 'pop', 0.8), (t_hl, 'ding', 0.3)])

    # ---------- ESCENA C: el mensaje de su ex
    c0, c1 = S['L04'] - 0.15, S['L05'] - 0.2
    SFX.append((c0 - W_, 'whoosh', 0.9))
    cam('camC', c0, c1, [c0, c1, 1.0, 1.04, 0, 0, 0, 0], orig='260px 640px')
    el('C_bg', img('bg_sala.png'), 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=1)
    el('C_an', img('andres_cel_preocupada.png'), char('andres_cel_preocupada.png', 250, PIE, 820), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    el('C_tel', '<div class="chatp"><div class="chath"><i></i>Mamá de mis hijos</div></div>', 'left:548px;top:36px;width:492px;height:930px;', c0, c1, 'right', 0.35, 'none', 0.1, z=7)
    el('C_yo', '<div class="bub yo">Mañana paso por los niños a las 6 p.&nbsp;m.</div>', 'left:650px;top:170px;width:360px;height:150px;', c0 + 0.2, c1, 'pop', 0.3, 'none', 0.1, z=8)
    t_typ = ch('L04', 0) + 0.35
    t_msg = ch('L04', 1) - 0.05
    el('C_esc', '<div class="esc"><i></i><i></i><i></i></div>', 'left:580px;top:356px;width:150px;height:64px;', t_typ, t_msg, 'pop', 0.2, 'fade', 0.1, loop='dots', z=8)
    el('C_ella', '<div class="bub ella" style="flex-direction:column;align-items:flex-start;justify-content:center">Este año se quedan conmigo.<span style="color:#E5484D">No vengas.</span></div>',
       'left:572px;top:356px;width:430px;height:170px;', t_msg, c1, 'pop', 0.3, 'none', 0.1, z=8)
    t_ex = E['L04'] - 0.45
    el('C_ex', '<div class="ocirc" style="background:#E5484D;color:#fff;border-color:#fff">!</div>', 'left:360px;top:232px;width:96px;height:96px;', t_ex, c1, 'pop', 0.25, 'none', 0.1, z=9)
    SFX.extend([(c0 + 0.2, 'pop', 0.6), (t_msg, 'ding', 0.35), (t_ex, 'pop', 0.7)])

    # ---------- ESCENA D: diálogo partido 1 (Andrés: no le paso la pensión / Francisco: ese error te puede costar caro)
    d0, d1 = S['L05'] - 0.2, S['L07'] - 0.18
    SFX.append((d0 - W_, 'whoosh', 0.9))
    split('D', d0, d1, 'andres_cel_enojado.png',
          '<div class="globo izq">«¿Ah, sí? Entonces<br>no le paso la pensión<br>de enero».<i></i></div>', S['L05'] + 0.1,
          '<div class="globo der">«Andrés, ese error<br>te puede costar caro».<i></i></div>', S['L06'] - 0.05, S['L06'] - 0.12)
    t_er = fr('L06', 0, 0.3)
    el('D_err', '<div class="sellito vivo" style="font-size:46px">¡ERROR!</div>', 'left:110px;top:24px;width:300px;height:92px;', t_er, d1, 'stamp', 0.3, 'none', 0.1, rot=-4, parent='D_tb', z=10)
    SFX.append((t_er, 'sello', 0.5))

    # ---------- ESCENA E: la pensión y las visitas no se cambian una por otra
    e0, e1 = S['L07'] - 0.18, S['L08'] - 0.15
    SFX.append((e0 - W_, 'whoosh', 0.9))
    el('E_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', e0, e1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camE', e0, e1, [e0, e1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    t_p, t_vi, t_st = S['L07'] + 0.05, fr('L07', 0, 0.28), fr('L07', 0, 0.52)
    for k, (st, tt) in enumerate([('left:50px;top:140px;width:440px;height:500px;', t_p), ('left:590px;top:140px;width:440px;height:500px;', t_vi)]):
        el(f'E_h{k}', hueco_v(k + 1), st, e0, tt + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camE', z=4)
    el('E_pen', opc('bolsa', 'PENSIÓN', 'la paga Andrés', 'cada mes, como fijó el juez'), 'left:50px;top:140px;width:440px;height:500px;', t_p, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    el('E_vis', opc('familia', 'VISITAS', 'derecho de sus hijos', 'como dice la sentencia'), 'left:590px;top:140px;width:440px;height:500px;', t_vi, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    el('E_neq', '<div class="ocirc" style="font-size:64px">≠</div>', 'left:490px;top:340px;width:100px;height:100px;', t_vi + 0.15, e1, 'pop', 0.25, 'none', 0.1, parent='camE', z=7)
    el('E_st', '<div class="sellito rojo" style="font-size:46px">NO SE CAMBIAN UNA POR OTRA</div>', 'left:70px;top:700px;width:940px;height:130px;', t_st, e1, 'stamp', 0.3, 'none', 0.1, rot=-3, parent='camE', z=8)
    el('E_an', img('andres_preocupada.png'), char('andres_preocupada.png', 960, 1052, 230), e0, e1, 'up', 0.35, 'none', 0.1, loop='breath', z=6)
    SFX.extend([(t_p, 'pop', 0.9), (t_vi, 'pop', 0.9), (t_vi + 0.15, 'pop', 0.5), (t_st, 'sello', 0.5)])

    # ---------- ESCENA F: omisión de asistencia familiar (art. 149 del Código Penal)
    f0, f1 = S['L08'] - 0.15, S['L09'] - 0.15
    SFX.append((f0 - W_, 'whoosh', 0.9))
    el('F_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', f0, f1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camF', f0, f1, [f0, f1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    el('F_tit', '<div class="chip rojo dos">SI NO PAGAS LA PENSIÓN<br>QUE FIJÓ EL JUEZ</div>', 'left:110px;top:30px;width:860px;height:170px;', f0, f1, 'down', 0.25, 'none', 0.1, parent='camF', z=6)
    t_fi, t_3 = ch('L08', 1) - 0.05, ch('L08', 2) - 0.05
    el('F_s1', '<div class="sellito rojo" style="font-size:60px">PENSIÓN IMPAGA</div>', 'left:190px;top:320px;width:700px;height:140px;', f0 + 0.35, t_fi + 0.1, 'stamp', 0.3, 'fade', 0.15, rot=-3, parent='camF', z=7)
    el('F_s2', '<div class="sellito rojo" style="font-size:60px">DENUNCIA</div>', 'left:290px;top:640px;width:500px;height:130px;', fr('L08', 1, 0.3), t_3 + 0.1, 'stamp', 0.3, 'fade', 0.15, rot=-3, parent='camF', z=7)
    el('F_an', img('andres_preocupada.png'), char('andres_preocupada.png', 120, 1052, 230), f0, f1, 'up', 0.35, 'none', 0.1, loop='breath', z=6)
    SFX.extend([(f0 + 0.35, 'sello', 0.4), (fr('L08', 1, 0.3), 'sello', 0.4)])
    el('F_h1', '<div class="hueco"><div class="hq">1</div><div class="hbs"><i></i><i></i></div></div>', 'left:60px;top:240px;width:960px;height:300px;', f0, t_fi + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camF', z=4)
    el('F_fi', f'<div class="fila"><div class="fic">{icono2("denuncia")}</div><div class="ftx"><span>Te pueden denunciar por</span><b style="font-size:54px;line-height:1.05">OMISIÓN DE ASISTENCIA FAMILIAR</b></div></div>',
       'left:60px;top:240px;width:960px;height:300px;', t_fi, f1, 'left', 0.35, 'none', 0.1, parent='camF', z=5)
    el('F_h2', '<div class="hueco"><div class="hq">2</div><div class="hbs"><i></i><i></i></div></div>', 'left:60px;top:580px;width:960px;height:250px;', f0, t_3 + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camF', z=4)
    el('F_3', '<div class="calc rojo"><b>HASTA 3 AÑOS</b><span>de cárcel, o servicio comunitario</span></div>', 'left:60px;top:580px;width:960px;height:250px;', t_3, f1, 'pop', 0.3, 'none', 0.1, parent='camF', z=5)
    el('F_art', '<div class="chip azul2">Art. 149 del Código Penal</div>', 'left:240px;top:870px;width:600px;height:80px;', t_3 + 0.5, f1, 'up', 0.3, 'none', 0.1, parent='camF', z=6)
    SFX.extend([(f0 + 0.05, 'sello', 0.4), (t_fi, 'pop', 0.9), (t_3, 'sello', 0.5), (t_3 + 0.5, 'pop', 0.6)])

    # ---------- ESCENA G: 3 cuotas, seguidas o no → REDAM (Ley 28970)
    g0, g1 = S['L09'] - 0.15, S['L10'] - 0.2
    SFX.append((g0 - W_, 'whoosh', 0.9))
    el('G_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', g0, g1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camG', g0, g1, [g0, g1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    el('G_tit', '<div class="chip azul">CUOTAS DE LA PENSIÓN</div>', 'left:190px;top:30px;width:700px;height:96px;', g0, g1, 'down', 0.25, 'none', 0.1, parent='camG', z=6)
    meses = [('ENERO', False), ('FEBRERO', True), ('MARZO', False), ('ABRIL', False)]
    tA, tB = ch('L09', 0) + 0.25, fr('L09', 0, 0.62)
    for k, (m, ok) in enumerate(meses):
        x = 40 + 255 * k; tt = tA + (tB - tA) * k / 3
        el(f'G_mh{k}', f'<div class="hueco v" style="padding:6px"><div class="hq" style="width:96px;height:96px;font-size:56px">{k + 1}</div></div>', f'left:{x}px;top:160px;width:235px;height:240px;', g0, tt + 0.15, 'fade', 0.15, 'fade', 0.2, parent='camG', z=4)
        el(f'G_m{k}', f'<div class="mes{" ok" if ok else ""}"><div class="mh"></div><div class="mm" style="font-size:38px">{m}</div><div class="ma">2027</div></div>', f'left:{x}px;top:160px;width:235px;height:240px;', tt, g1, 'pop', 0.25, 'none', 0.1, parent='camG', z=5)
        el(f'G_k{k}', f'<div class="pm {"ok" if ok else "x"} tick">{OK if ok else XX}</div>', f'left:{x + 160}px;top:{160 + 168}px;width:66px;height:66px;', tt + 0.2, g1, 'pop', 0.25, 'none', 0.1, parent='camG', z=6)
        SFX.append((tt, 'flip', 0.5))
    t_c = fr('L09', 0, 0.82)
    el('G_cnt', '<div class="calc rojo"><b>3 CUOTAS SIN PAGAR</b><span>seguidas o no</span></div>', 'left:110px;top:440px;width:860px;height:200px;', t_c, g1, 'up', 0.3, 'none', 0.1, parent='camG', z=6)
    t_r = ch('L09', 1) + 0.35
    el('G_red', '<div class="sellito rojo" style="font-size:84px">REDAM</div>', 'left:300px;top:670px;width:480px;height:150px;', t_r, g1, 'stamp', 0.3, 'none', 0.1, rot=-4, parent='camG', z=7)
    el('G_art', '<div class="chip azul2" style="font-size:25px">Registro de Deudores Alimentarios Morosos · Ley 28970</div>', 'left:40px;top:860px;width:1000px;height:76px;', ch('L09', 2) - 0.05, g1, 'up', 0.3, 'none', 0.1, parent='camG', z=6)
    SFX.extend([(t_c, 'pop', 0.9), (t_r, 'sello', 0.5), (ch('L09', 2) - 0.05, 'pop', 0.6)])

    # ---------- ESCENA H: diálogo partido 2 (¿y si me los traigo a la fuerza? / Tampoco… esto sí puedes hacer)
    h0, h1 = S['L10'] - 0.2, S['L12'] - 0.15
    SFX.append((h0 - W_, 'whoosh', 0.9))
    t_lk = ch('L11', 1) - 0.05
    split('H', h0, h1, 'andres_preocupada.png',
          '<div class="globo izq">«¿Y si voy y me los<br>traigo a la fuerza?».<i></i></div>', S['L10'] + 0.05,
          '<div class="globo der">«Tampoco. Nada de peleas<br>delante de tus hijos».<i></i></div>', S['L11'] - 0.05, S['L11'] - 0.12, tbot_fin=t_lk)
    el('H_lock', lock_abierto(), 'left:30px;top:186px;width:640px;height:200px;', t_lk, h1, 'pop', 0.35, 'none', 0.1, parent='H_bb', z=8)
    SFX.extend([(t_lk, 'pop', 0.8), (t_lk + 0.35, 'candado', 0.9)])

    # ---------- ESCENA I: guarda el mensaje, comisaría con la sentencia, constatación policial
    i0, i1 = S['L12'] - 0.15, S['L13'] - 0.15
    SFX.append((i0 - W_, 'whoosh', 0.9))
    el('I_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', i0, i1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camI', i0, i1, [i0, i1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    el('I_tit', '<div class="chip verde grande2">ESTO SÍ PUEDES HACER</div>', 'left:110px;top:24px;width:860px;height:110px;', i0, i1, 'down', 0.25, 'none', 0.1, parent='camI', z=6)
    pasos = [('chat', 'GUARDA EL<br>MENSAJE', i0 + 0.02), ('comisaria', 'VE A LA<br>COMISARÍA', fr('L12', 0, 0.52)), ('constancia', 'PIDE UNA<br>CONSTATACIÓN', fr('L12', 1, 0.38))]
    for k, (ic, tx, tt) in enumerate(pasos):
        x = 30 + 345 * k
        el(f'I_h{k}', f'<div class="hueco v"><div class="hq">{k + 1}</div><div class="hbs"><i></i><i></i></div></div>', f'left:{x}px;top:180px;width:330px;height:520px;', i0, tt + 0.15, 'fade', 0.15, 'fade', 0.2, parent='camI', z=4)
        el(f'I_p{k}', f'<div class="nodo"><div class="nic">{icono2(ic)}</div><div class="ntx" style="font-size:33px">{tx}</div></div>', f'left:{x}px;top:180px;width:330px;height:520px;', tt, i1, 'pop', 0.3, 'none', 0.1, parent='camI', z=5)
        el(f'I_k{k}', f'<div class="pm ok tick">{OK}</div>', f'left:{x + 133}px;top:640px;width:64px;height:64px;', tt + 0.35, i1, 'pop', 0.25, 'none', 0.1, parent='camI', z=6)
        SFX.extend([(tt, 'pop', 0.9), (tt + 0.35, 'tick', 1.0)])
    el('I_sen', '<div class="chip azul2">Lleva tu sentencia</div>', 'left:290px;top:760px;width:500px;height:80px;', fr('L12', 1, 0.1), i1, 'up', 0.3, 'none', 0.1, parent='camI', z=6)

    # ---------- ESCENA J: pide al juez que haga cumplir su sentencia: multas; si se resiste, cambio de tenencia
    j0, j1 = S['L13'] - 0.15, S['L14'] - 0.15
    SFX.append((j0 - W_, 'whoosh', 0.9))
    el('J_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', j0, j1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camJ', j0, j1, [j0, j1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    el('J_tit', f'<div class="chip azul" style="gap:14px"><span style="width:62px;height:62px;display:inline-block">{icono("balanza")}</span>PIDE AL JUEZ QUE SE CUMPLA</div>', 'left:60px;top:26px;width:960px;height:104px;', j0, j1, 'down', 0.25, 'none', 0.1, parent='camJ', z=6)
    t_m, t_t = fr('L13', 1, 0.2), ch('L13', 2) - 0.05
    for k, (st, tt) in enumerate([('left:40px;top:180px;width:470px;height:500px;', t_m), ('left:570px;top:180px;width:470px;height:500px;', t_t)]):
        el(f'J_h{k}', hueco_v(k + 1), st, t_m - 0.05, tt + 0.2, 'fade', 0.2, 'fade', 0.25, parent='camJ', z=4)
    el('J_juez', f'<div class="nodo"><div class="nic">{icono("balanza")}</div><div class="ntx" style="font-size:44px">EL JUEZ HACE<br>CUMPLIR SU<br>SENTENCIA</div></div>', 'left:240px;top:170px;width:600px;height:520px;', j0 + 0.02, t_m + 0.05, 'pop', 0.3, 'fade', 0.15, parent='camJ', z=8)
    SFX.append((j0 + 0.02, 'pop', 0.8))
    el('J_mul', opc('bolsa', 'MULTAS', 'apremios de ley', 'para que cumpla la sentencia'), 'left:40px;top:180px;width:470px;height:500px;', t_m, j1, 'pop', 0.3, 'none', 0.1, parent='camJ', z=5)
    el('J_res', '<div class="chip rojo" style="font-size:30px">SI SE RESISTE</div>', 'left:640px;top:150px;width:330px;height:64px;', fr('L13', 1, 0.62), j1, 'pop', 0.25, 'none', 0.1, parent='camJ', z=7)
    el('J_ten', opc('familia', 'CAMBIO DE<br>TENENCIA', 'se puede pedir', 'en un nuevo proceso'), 'left:570px;top:180px;width:470px;height:500px;', t_t, j1, 'pop', 0.3, 'none', 0.1, parent='camJ', z=5)
    el('J_art', '<div class="chip azul2 dos2"><small>Art. 91 del Código de los Niños y Adolescentes</small><small>Art. 53 del Código Procesal Civil</small></div>', 'left:90px;top:720px;width:900px;height:130px;', t_t + 0.5, j1, 'up', 0.3, 'none', 0.1, parent='camJ', z=6)
    SFX.extend([(t_m, 'pop', 0.9), (fr('L13', 1, 0.62), 'pop', 0.6), (t_t, 'pop', 0.9), (t_t + 0.5, 'pop', 0.6)])

    # ---------- ESCENA K: Andrés siguió pagando, guardó sus pruebas y pidió ayuda; ver a papá es un derecho de sus hijos
    k0, k1 = S['L14'] - 0.15, S['L16'] - 0.25
    SFX.append((k0 - W_, 'whoosh', 0.9))
    cam('camK', k0, k1, [k0, k1, 1.0, 1.05, 0, 0, 0, 0], orig='320px 640px')
    el('K_bg', img('bg_sala.png'), 'left:0;top:0;width:1080px;height:1060px;', k0, k1, 'none', 0.1, 'none', 0.1, parent='camK', z=1)
    el('K_mar', marco(), 'left:40px;top:150px;width:150px;height:124px;', k0, k1, 'none', 0.1, 'none', 0.1, parent='camK', z=3)
    el('K_an', img('andres_feliz.png'), char('andres_feliz.png', 290, PIE, 840), k0, k1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camK', z=5)
    el('K_lst', '<div class="lst k" style="padding:14px 30px"><div class="lsth">ANDRÉS:</div><div class="lsti"><i></i>Siguió pagando</div><div class="lsti"><i></i>Guardó sus pruebas</div><div class="lsti"><i></i>Pidió ayuda a tiempo</div></div>',
       'left:560px;top:230px;width:490px;height:290px;', k0 + 0.1, S['L15'] - 0.1, 'right', 0.35, 'fade', 0.2, z=8)
    for k, f in enumerate((0.05, 0.36, 0.70)):
        tt = fr('L14', 0, f)
        el(f'K_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:590px;top:{295 + 60 * k}px;width:50px;height:50px;', tt, S['L15'] - 0.1, 'pop', 0.25, 'fade', 0.2, z=9)
        SFX.append((tt, 'tick', 1.0))
    el('K_der', pildora(icono2('corazon'), 'VER A PAPÁ<br>TAMBIÉN ES<br>UN DERECHO<br>DE SUS HIJOS'), 'left:590px;top:190px;width:440px;height:500px;', S['L15'] - 0.05, k1, 'up', 0.3, 'none', 0.1, z=8)
    SFX.append((S['L15'] - 0.05, 'ding', 0.3))

    refs = [(COVER, S['L07'] - 0.18, 'Historia ilustrativa: nombres y hechos inventados'),
            (S['L07'] - 0.18, S['L08'] - 0.15, 'Información general; cada caso requiere evaluación'),
            (S['L08'] - 0.15, S['L09'] - 0.15, 'Art. 149 del Código Penal: omisión de asistencia familiar'),
            (S['L09'] - 0.15, S['L10'] - 0.2, 'Ley 28970 y D. S. 008-2019-JUS (reglamento del REDAM)'),
            (S['L10'] - 0.2, S['L12'] - 0.15, 'Historia ilustrativa'),
            (S['L12'] - 0.15, S['L13'] - 0.15, 'El Peruano, 30-08-2026: Defensa Pública (Minjusdh)'),
            (S['L13'] - 0.15, S['L14'] - 0.15, 'Art. 91 del Código de los Niños y Adolescentes'),
            (S['L14'] - 0.15, S['L16'] - 0.25, 'Historia ilustrativa'),
            (S['L16'] - 0.25, S['L17'] - 0.2, 'Información general; cada caso requiere evaluación')]
    for k, (a, b, tx) in enumerate(refs):
        el(f'ref{k}', f'<div class="ref">{tx}</div>', 'left:40px;top:1496px;width:1000px;height:54px;', a, b, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA N: el Estudio (los 3 abogados al decir el nombre)
    n0, n1 = S['L16'] - 0.25, S['L17'] - 0.2
    SFX.append((n0 - W_, 'whoosh', 0.9))
    el('N_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1060px;', n0, fin, 'none', 0.1, 'none', 0.1, z=1)
    cam('camN', n0, n1, [n0, n1, 1.0, 1.07, 0, 0, 0, 0], z=3, orig='540px 760px')
    el('N_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:34px;width:700px;height:236px;', n0 + 0.1, fin, 'down', 0.45, 'none', 0.1, loop='breath', z=4)
    hG = 600
    el('N_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 250, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=6)
    el('N_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 830, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_chip1', '<div class="chip azul" style="font-size:33px">Hacemos cumplir tu régimen de visitas</div>', 'left:110px;top:290px;width:860px;height:74px;', ch('L16', 1) - 0.1, n1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.append((ch('L16', 1) - 0.1, 'pop', 0.9))

    # ---------- ESCENA O: WhatsApp, guardar, enviar y seguir
    o0 = n1
    hH = 420; piesH = 1040
    cam('camO', o0, fin, [o0, fin, 1.0, 1.03, 0, 0, 0, 0], z=4, orig='540px 1000px')
    el('O_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 330, piesH, hH), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=5)
    el('O_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, piesH, hH), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=6)
    el('O_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 750, piesH, hH), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=5)
    el('O_wa', whatsapp(), 'left:110px;top:290px;width:860px;height:322px;', o0, S['L18'] - 0.2, 'pop', 0.4, 'none', 0.1, z=8)
    t_fl = ch('L17', 2, 1) - 0.45
    el('O_peru2', f'<div class="waperu2">Atendemos en todo el Perú {bandera(44)}</div>', 'left:110px;top:540px;width:860px;height:56px;', ch('L17', 2) - 0.05, S['L18'] - 0.2, 'fade', 0.3, 'none', 0.1, z=9)
    SFX.extend([(S['L17'] + 4.75, 'ding', 0.4), (t_fl, 'pop', 0.7)])   # al terminar de decir el número
    el('O_cta', cta(), 'left:110px;top:292px;width:860px;height:262px;', S['L18'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', z=8)
    SFX.append((S['L18'] - 0.2, 'pop', 0.9))
    t_sig = E['L18'] - 0.75
    t_tap = min(E['L18'] + 0.2, fin - 0.6)
    el('O_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:586px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', z=9)
    el('O_tap', '<div class="tap"></div>', 'left:500px;top:574px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, z=10)
    el('O_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:586px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, z=9)
    t_btn = min(E['L18'] + 0.32, fin - 0.5)
    el('O_btn', f'<div class="wabtn">{WAICO}<b>942&nbsp;437&nbsp;464</b></div>', 'left:220px;top:1318px;width:640px;height:104px;', t_btn, fin, 'pop', 0.35, 'none', 0.1, loop='pulse', parent='root', z=46)
    SFX.extend([(t_sig, 'pop', 0.8), (t_tap, 'pop', 0.9), (t_btn, 'ding', 0.18)])
