GAP = {'L01': .18, 'L02': .16, 'L03': .14, 'L04': .16, 'L05': .14, 'L06': .22, 'L07': .14, 'L08': .14, 'L09': .16,
       'L10': .14, 'L11': .16, 'L12': .14, 'L13': .14, 'L14': .12, 'L15': .16, 'L16': .14, 'L17': .14}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video: si tu ex no te deja', 'Guarda este video si tu ex no te deja'), ('ver a tus hijos en Año Nuevo,', 'ver a tus hijos en Año Nuevo'), ('no cometas el error de Andrés.', 'no cometas el error de Andrés')],
 'L02': [('Al final, lo que sí debes hacer.', 'Al final lo que sí debes hacer')],
 'L03': [('Miércoles 30 de diciembre de 2026.', 'Miércoles treinta de diciembre de dos mil veintiséis'), ('Según la sentencia, Andrés pasa', 'Según la sentencia Andrés pasa'), ('este Año Nuevo con sus hijos.', 'este Año Nuevo con sus hijos')],
 'L04': [('Pero su ex le escribe:', 'Pero su ex le escribe'), ('«Este año se quedan conmigo. No vengas».', 'Este año se quedan conmigo No vengas')],
 'L05': [('«¿Ah, sí? Entonces no le paso la pensión de enero».', 'Ah sí Entonces no le paso la pensión de enero')],
 'L06': [('Andrés, ese error te puede costar caro.', 'Andrés ese error te puede costar caro')],
 'L07': [('La pensión y las visitas no se cambian una por otra.', 'La pensión y las visitas no se cambian una por otra')],
 'L08': [('Si no pagas la pensión que fijó el juez,', 'Si no pagas la pensión que fijó el juez'), ('te pueden denunciar por omisión de asistencia familiar:', 'te pueden denunciar por omisión de asistencia familiar'), ('hasta 3 años de cárcel o servicio comunitario.', 'hasta tres años de cárcel o servicio comunitario')],
 'L09': [('Y con 3 cuotas impagas, seguidas o no,', 'Y con tres cuotas impagas seguidas o no'), ('te pueden inscribir en el registro', 'te pueden inscribir en el registro'), ('de deudores alimentarios morosos.', 'de deudores alimentarios morosos')],
 'L10': [('«¿Y si voy y me los traigo a la fuerza?»', 'Y si voy y me los traigo a la fuerza')],
 'L11': [('Tampoco. Nada de peleas delante de tus hijos.', 'Tampoco Nada de peleas delante de tus hijos'), ('Como te prometí, esto sí puedes hacer:', 'Como te prometí esto sí puedes hacer')],
 'L12': [('Guarda el mensaje. Ve a la comisaría', 'Guarda el mensaje Ve a la comisaría'), ('con tu sentencia y pide una constatación policial.', 'con tu sentencia y pide una constatación policial')],
 'L13': [('Y pide al juez que haga cumplir su sentencia:', 'Y pide al juez que haga cumplir su sentencia'), ('puede imponer multas, y si ella se resiste,', 'puede imponer multas y si ella se resiste'), ('podrías pedir el cambio de tenencia.', 'podrías pedir el cambio de tenencia')],
 'L14': [('Andrés siguió pagando, guardó sus pruebas y pidió ayuda a tiempo.', 'Andrés siguió pagando guardó sus pruebas y pidió ayuda a tiempo')],
 'L15': [('Porque ver a papá también es un derecho de sus hijos.', 'Porque ver a papá también es un derecho de sus hijos')],
 'L16': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos a hacer cumplir tu régimen de visitas.', 'te ayudamos a hacer cumplir tu régimen de visitas')],
 'L17': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942&nbsp;437&nbsp;464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L18': [('Guarda este video,', 'Guarda este video'), ('envíaselo a quien lo necesite y síguenos.', 'envíaselo a quien lo necesite y síguenos')],
}
ORO = {'guarda', 'video', 'video:', 'ex', 'hijos', 'año', 'nuevo', 'nuevo,', 'error', 'andrés', 'final', 'hacer', 'miércoles', '30', 'diciembre', '2026',
       'sentencia', 'pensión', 'enero', 'caro', 'visitas', 'juez', 'denunciar', 'omisión', 'asistencia', 'familiar', '3', 'años', 'cárcel', 'servicio', 'comunitario.', 'cuotas',
       'registro', 'deudores', 'fuerza', 'peleas', 'prometí', 'mensaje', 'comisaría', 'constatación', 'policial', 'multas', 'tenencia', 'pagando',
       'pruebas', 'tiempo', 'derecho', 'aspillaga', '&', 'asociados', 'régimen', 'whatsapp', '942&nbsp;437&nbsp;464', 'perú', 'síguenos'}
