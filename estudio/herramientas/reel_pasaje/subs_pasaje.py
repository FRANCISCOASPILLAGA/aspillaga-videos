GAP = {'L01': .16, 'L02': .14, 'L03': .12, 'L04': .14, 'L05': .14, 'L06': .12, 'L07': .12, 'L08': .14, 'L09': .12,
       'L10': .14, 'L11': .12, 'L12': .12, 'L13': .12, 'L14': .14, 'L15': .12, 'L16': .12}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video: si tienes que cambiar la fecha de tu pasaje de bus,', 'Guarda este video si tienes que cambiar la fecha de tu pasaje de bus'), ('no pagues esa penalidad todavía.', 'no pagues esa penalidad todavía')],
 'L02': [('Al final, el error que te quita este derecho.', 'Al final el error que te quita este derecho')],
 'L03': [('Este jueves 31 de diciembre de 2026,', 'Este jueves treinta y uno de diciembre de dos mil veintiséis'), ('Carmen tiene pasajes a Chiclayo para el sábado 2 de enero de 2027.', 'Carmen tiene pasajes a Chiclayo para el sábado dos de enero de dos mil veintisiete')],
 'L04': [('Pero su hijo amaneció con fiebre: nada de viajes este fin de semana.', 'Pero su hijo amaneció con fiebre nada de viajes este fin de semana')],
 'L05': [('«Cambiar la fecha cuesta el 50&nbsp;%: S/&nbsp;180».', 'Cambiar la fecha cuesta el cincuenta por ciento ciento ochenta soles')],
 'L06': [('«Doctor, ¿tengo que pagar eso?».', 'Doctor tengo que pagar eso')],
 'L07': [('«No, Carmen: si avisas con 24 horas de anticipación, o más,', 'No Carmen si avisas con veinticuatro horas de anticipación o más'), ('puedes postergar tu viaje sin penalidad».', 'puedes postergar tu viaje sin penalidad')],
 'L08': [('O pasarle tu pasaje a otra persona, en rutas nacionales.', 'O pasarle tu pasaje a otra persona en rutas nacionales')],
 'L09': [('Primero, hoy: avisa por escrito,', 'Primero hoy avisa por escrito'), ('al menos 24 horas antes de la salida, y guarda la constancia.', 'al menos veinticuatro horas antes de la salida y guarda la constancia')],
 'L10': [('A lo mucho, te pueden cobrar lo que cuesta emitir el nuevo boleto.', 'A lo mucho te pueden cobrar lo que cuesta emitir el nuevo boleto')],
 'L11': [('Segundo: si te lo niegan, usa el Libro de Reclamaciones.', 'Segundo si te lo niegan usa el Libro de Reclamaciones'), ('Deben responderte en 15 días hábiles, como máximo.', 'Deben responderte en quince días hábiles como máximo')],
 'L12': [('Tercero: si no te responden, o te dicen que no,', 'Tercero si no te responden o te dicen que no'), ('denuncia ante Indecopi: puede ordenar', 'denuncia ante Indecopi puede ordenar'), ('que respeten tu derecho y multar a la empresa.', 'que respeten tu derecho y multar a la empresa')],
 'L13': [('Como te prometí, el error es avisar tarde:', 'Como te prometí el error es avisar tarde'), ('con menos de 24 horas, esta regla ya no aplica.', 'con menos de veinticuatro horas esta regla ya no aplica')],
 'L14': [('Carmen avisó ese mismo día, por escrito, y no pagó ninguna penalidad.', 'Carmen avisó ese mismo día por escrito y no pagó ninguna penalidad')],
 'L15': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos a reclamar ante Indecopi.', 'te ayudamos a reclamar ante Indecopi')],
 'L16': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942&nbsp;437&nbsp;464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L17': [('Guarda este video, envíaselo a quien viaja estas fiestas,', 'Guarda este video envíaselo a quien viaja estas fiestas'), ('y síguenos: quizá no te volvamos a aparecer.', 'y síguenos quizá no te volvamos a aparecer')],
}
ORO = {'guarda', 'video', 'fecha', 'pasaje', 'bus', 'penalidad', 'todavía', 'final', 'error', 'derecho', 'jueves', '31', 'diciembre', '2026', '2027',
       'carmen', 'chiclayo', 'sábado', '2', 'enero', 'fiebre', 'viajes', '50&nbsp;%', 's/&nbsp;180', 'doctor', 'pagar', '24', 'horas', 'anticipación',
       'postergar', 'persona', 'nacionales', 'hoy', 'escrito', 'constancia', 'emitir', 'boleto', 'libro', 'reclamaciones', '15', 'días', 'hábiles',
       'máximo', 'indecopi', 'ordenar', 'respeten', 'multar', 'tarde', 'menos', 'aplica', 'aspillaga', '&', 'asociados', 'reclamar', 'whatsapp',
       '942&nbsp;437&nbsp;464', 'perú', 'síguenos', 'fiestas'}
