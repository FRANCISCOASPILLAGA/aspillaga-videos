GAP = {'L01': .12, 'L02': .10, 'L03': .10, 'L04': .12, 'L05': .30, 'L06': .10, 'L07': .10, 'L08': .10, 'L09': .10,
       'L10': .10, 'L11': .10, 'L12': .10, 'L13': .10, 'L14': .10, 'L15': .10, 'L16': .10, 'L17': .10, 'L18': .10}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video: pagar la pensión de tu hijo', 'Guarda este video pagar la pensión de tu hijo'),
         ('en efectivo y sin recibo te puede costar S/&nbsp;6&nbsp;000.', 'en efectivo y sin recibo te puede costar seis mil soles')],
 'L02': [('Y al final, la forma segura de pagarla.', 'Y al final la forma segura de pagarla')],
 'L03': [('Este viernes 1 de enero de 2027,', 'Este viernes primero de enero de dos mil veintisiete'),
         ('Raúl le lleva a su hijo la pensión de enero: S/&nbsp;500.', 'Raúl le lleva a su hijo la pensión de enero quinientos soles')],
 'L04': [('El juez le ordenó abrir una cuenta de ahorros para pagarla,', 'El juez le ordenó abrir una cuenta de ahorros para pagarla'),
         ('pero él prefiere darla en la mano.', 'pero él prefiere darla en la mano')],
 'L05': [('«Hay confianza».', 'Hay confianza')],
 'L06': [('Y nunca pide recibo: ese es su error.', 'Y nunca pide recibo ese es su error')],
 'L07': [('Meses después, se pide la liquidación,', 'Meses después se pide la liquidación'),
         ('y en la cuenta no hay ni un depósito.', 'y en la cuenta no hay ni un depósito')],
 'L08': [('Figuran 12 pensiones impagas:', 'Figuran doce pensiones impagas'),
         ('S/&nbsp;6&nbsp;000, más intereses.', 'seis mil soles más intereses')],
 'L09': [('Y la ley es clara: la prueba del pago', 'Y la ley es clara la prueba del pago'),
         ('le toca a quien dice que pagó.', 'le toca a quien dice que pagó')],
 'L10': [('Pero hay salida. Primero, hoy:', 'Pero hay salida Primero hoy'),
         ('no ignores la liquidación, y revísala mes por mes.', 'no ignores la liquidación y revísala mes por mes')],
 'L11': [('Segundo: tienes solo 3 días hábiles para responderla,', 'Segundo tienes solo tres días hábiles para responderla'),
         ('con tus pruebas: mensajes en que ella confirma, fotos o recibos.', 'con tus pruebas mensajes en que ella confirma fotos o recibos')],
 'L12': [('Pueden servir como prueba, y el juez las evalúa.', 'Pueden servir como prueba y el juez las evalúa')],
 'L13': [('Y tercero: si no pagas lo aprobado,', 'Y tercero si no pagas lo aprobado'),
         ('el juez puede mandar copias al fiscal', 'el juez puede mandar copias al fiscal'),
         ('por omisión de asistencia familiar:', 'por omisión de asistencia familiar'),
         ('hasta 3 años, o servicio comunitario.', 'hasta tres años o servicio comunitario')],
 'L14': [('Y te pueden inscribir en el registro de deudores alimentarios.', 'Y te pueden inscribir en el registro de deudores alimentarios'),
         ('No llegues a eso.', 'No llegues a eso')],
 'L15': [('Como te prometí, la forma segura:', 'Como te prometí la forma segura'),
         ('paga en la cuenta que ordenó el juez.', 'paga en la cuenta que ordenó el juez'),
         ('Cada depósito queda registrado.', 'Cada depósito queda registrado')],
 'L16': [('Así tu hijo recibe lo suyo, y tú puedes probarlo.', 'Así tu hijo recibe lo suyo y tú puedes probarlo')],
 'L17': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos a revisar tu liquidación.', 'te ayudamos a revisar tu liquidación')],
 'L18': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942&nbsp;437&nbsp;464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L19': [('Guarda este video, envíaselo a quien paga pensión, y síguenos.', 'Guarda este video envíaselo a quien paga pensión y síguenos')],
}
ORO = {'guarda', 'video', 'pensión', 'hijo', 'efectivo', 'recibo', 's/&nbsp;6&nbsp;000', 'final', 'segura', 'viernes', '1', 'enero', '2027',
       'raúl', 's/&nbsp;500', 'juez', 'cuenta', 'ahorros', 'mano', 'confianza', 'error', 'liquidación', 'depósito', '12', 'impagas',
       'intereses', 'ley', 'clara', 'prueba', 'pagó', 'salida', 'hoy', 'mes', '3', 'días', 'hábiles', 'pruebas', 'mensajes', 'fotos',
       'recibos', 'evalúa', 'tercero', 'aprobado', 'fiscal', 'omisión', 'asistencia', 'familiar', 'años', 'comunitario', 'registro',
       'deudores', 'alimentarios', 'prometí', 'registrado', 'probarlo', 'aspillaga', '&', 'asociados', 'whatsapp', '942&nbsp;437&nbsp;464',
       'perú', 'síguenos'}
