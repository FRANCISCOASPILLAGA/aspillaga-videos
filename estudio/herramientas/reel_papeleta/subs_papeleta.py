GAP = {'L01': .12, 'L02': .10, 'L03': .10, 'L04': .12, 'L05': .30, 'L06': .10, 'L07': .10, 'L08': .10, 'L09': .10,
       'L10': .10, 'L11': .10, 'L12': .10, 'L13': .10, 'L14': .10, 'L15': .10, 'L16': .10}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video: esta papeleta de Año Nuevo', 'Guarda este video esta papeleta de Año Nuevo'),
         ('puede costarte S/&nbsp;77,52, o S/&nbsp;456.', 'puede costarte setenta y siete soles con cincuenta y dos o cuatrocientos cincuenta y seis')],
 'L02': [('Y al final, qué hacer si es injusta.', 'Y al final qué hacer si es injusta')],
 'L03': [('Este viernes 1 de enero de 2027, de madrugada,', 'Este viernes primero de enero de dos mil veintisiete de madrugada'),
         ('Óscar se estaciona en zona rígida para dejar a su mamá.', 'Óscar se estaciona en zona rígida para dejar a su mamá')],
 'L04': [('Un policía le pone una papeleta', 'Un policía le pone una papeleta'),
         ('por estacionar en zona rígida: es una infracción grave.', 'por estacionar en zona rígida es una infracción grave')],
 'L05': [('«Después de las fiestas veo».', 'Después de las fiestas veo')],
 'L06': [('Y la guarda en la guantera: ese es su error.', 'Y la guarda en la guantera ese es su error')],
 'L07': [('En 2027, esa multa es de S/&nbsp;456.', 'En dos mil veintisiete esa multa es de cuatrocientos cincuenta y seis soles')],
 'L08': [('Pero el Reglamento de Tránsito premia al que actúa rápido.', 'Pero el Reglamento de Tránsito premia al que actúa rápido')],
 'L09': [('Primero, hoy: revisa los datos de tu papeleta y tómale una foto.', 'Primero hoy revisa los datos de tu papeleta y tómale una foto')],
 'L10': [('Segundo: si la reconoces y la pagas en los 5 días hábiles siguientes,', 'Segundo si la reconoces y la pagas en los cinco días hábiles siguientes'),
         ('pagas solo el 17&nbsp;%: S/&nbsp;77,52.', 'pagas solo el diecisiete por ciento setenta y siete soles con cincuenta y dos')],
 'L11': [('Para Óscar, hasta el viernes 8 de enero de 2027.', 'Para Óscar hasta el viernes ocho de enero de dos mil veintisiete')],
 'L12': [('Y tercero: desde el sexto día hábil, pagas el 33&nbsp;%:', 'Y tercero desde el sexto día hábil pagas el treinta y tres por ciento'),
         ('S/&nbsp;150,48.', 'ciento cincuenta soles con cuarenta y ocho')],
 'L13': [('Semanas después, a Óscar le notifican la resolución de sanción:', 'Semanas después a Óscar le notifican la resolución de sanción'),
         ('ya paga todo: S/&nbsp;456.', 'ya paga todo cuatrocientos cincuenta y seis soles')],
 'L14': [('Como te prometí: pagar es reconocer la infracción.', 'Como te prometí pagar es reconocer la infracción'),
         ('Por eso, si es injusta, no la pagues:', 'Por eso si es injusta no la pagues'),
         ('presenta tu descargo en esos mismos 5 días hábiles.', 'presenta tu descargo en esos mismos cinco días hábiles')],
 'L15': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos a preparar tu descargo.', 'te ayudamos a preparar tu descargo')],
 'L16': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942&nbsp;437&nbsp;464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L17': [('Guarda este video, envíaselo a quien maneja en estas fiestas, y síguenos.', 'Guarda este video envíaselo a quien maneja en estas fiestas y síguenos')],
}
ORO = {'guarda', 'video', 'papeleta', 'año', 'nuevo', 's/&nbsp;77,52', 's/&nbsp;456', 'final', 'injusta', 'viernes', '1', 'enero', '2027',
       'madrugada', 'óscar', 'zona', 'rígida', 'mamá', 'policía', 'grave', 'fiestas', 'guantera', 'error', 'multa', 'reglamento', 'tránsito',
       'rápido', 'hoy', 'datos', 'foto', 'reconoces', '5', 'días', 'hábiles', '17&nbsp;%', '8', 'tercero', 'sexto', 'hábil', '33&nbsp;%',
       's/&nbsp;150,48', 'semanas', 'resolución', 'sanción', 'todo', 'prometí', 'reconocer', 'infracción', 'descargo', 'aspillaga', '&',
       'asociados', 'whatsapp', '942&nbsp;437&nbsp;464', 'perú', 'síguenos'}
