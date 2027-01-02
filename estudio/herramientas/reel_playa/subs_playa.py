GAP = {'L01': .12, 'L02': .10, 'L03': .10, 'L04': .12, 'L05': .22, 'L06': .10, 'L07': .10, 'L08': .10, 'L09': .10,
       'L10': .10, 'L11': .10, 'L12': .10, 'L13': .10, 'L14': .10, 'L15': .10, 'L16': .10, 'L17': .10, 'L18': .10}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video: si en la playa te dicen', 'Guarda este video si en la playa te dicen'),
         ('que es privada y que no puedes pasar, escucha esto.', 'que es privada y que no puedes pasar escucha esto')],
 'L02': [('Y al final, qué hacer si te cierran el paso.', 'Y al final qué hacer si te cierran el paso')],
 'L03': [('Este viernes 1 de enero de 2027,', 'Este viernes primero de enero de dos mil veintisiete'),
         ('Martín y Lucía llevan a su hijo a la playa.', 'Martín y Lucía llevan a su hijo a la playa')],
 'L04': [('Pero frente a un condominio,', 'Pero frente a un condominio'), ('el vigilante les cierra el paso.', 'el vigilante les cierra el paso')],
 'L05': [('«Playa privada. Solo propietarios».', 'Playa privada Solo propietarios')],
 'L06': [('Muchas familias se dan media vuelta.', 'Muchas familias se dan media vuelta'), ('Pero espera:', 'Pero espera')],
 'L07': [('Porque en el Perú, las playas son bienes de uso público:', 'Porque en el Perú las playas son bienes de uso público'),
         ('no se venden, y nadie puede adueñarse de ellas.', 'no se venden y nadie puede adueñarse de ellas')],
 'L08': [('Y eso incluye una franja no menor de 50 metros,', 'Y eso incluye una franja no menor de cincuenta metros'),
         ('paralela a la línea de alta marea.', 'paralela a la línea de alta marea')],
 'L09': [('La norma es clara: el ingreso y uso', 'La norma es clara el ingreso y uso'),
         ('de las playas es libre, salvo los casos que señala la ley.', 'de las playas es libre salvo los casos que señala la ley')],
 'L10': [('Y la ley manda que, por lo menos cada 1&nbsp;000 metros,', 'Y la ley manda que por lo menos cada mil metros'),
         ('haya una vía de acceso libre a la playa.', 'haya una vía de acceso libre a la playa')],
 'L11': [('Pero hay salida. Primero, hoy: no discutas.', 'Pero hay salida Primero hoy no discutas'),
         ('Busca el acceso público, y graba lo que pasa.', 'Busca el acceso público y graba lo que pasa')],
 'L12': [('Segundo, mañana: denúncialo ante la municipalidad,', 'Segundo mañana denúncialo ante la municipalidad'),
         ('que debe garantizar el libre ingreso', 'que debe garantizar el libre ingreso'), ('y, si no hay acceso, abrirlo.', 'y si no hay acceso abrirlo')],
 'L13': [('Y avisa también a la Superintendencia', 'Y avisa también a la Superintendencia'),
         ('Nacional de Bienes Estatales y a la Capitanía de Puerto.', 'Nacional de Bienes Estatales y a la Capitanía de Puerto')],
 'L14': [('Y tercero: si te siguen cerrando el paso', 'Y tercero si te siguen cerrando el paso'),
         ('sin razón legal, puede proceder un hábeas corpus,', 'sin razón legal puede proceder un hábeas corpus'), ('por tu derecho a transitar.', 'por tu derecho a transitar')],
 'L15': [('Con tus pruebas, y con un abogado.', 'Con tus pruebas y con un abogado')],
 'L16': [('Como te prometí: calma, pruebas y denuncia.', 'Como te prometí calma pruebas y denuncia'),
         ('Porque la playa es de todos.', 'Porque la playa es de todos')],
 'L17': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos a defender tu libre tránsito.', 'te ayudamos a defender tu libre tránsito')],
 'L18': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942&nbsp;437&nbsp;464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L19': [('Guarda este video, envíaselo a quien va a la playa', 'Guarda este video envíaselo a quien va a la playa'), ('este verano, y síguenos.', 'este verano y síguenos')],
}
ORO = {'guarda', 'video', 'playa', 'privada', 'pasar', 'final', 'paso', 'viernes', '1', 'enero', '2027', 'martín', 'lucía', 'hijo',
       'condominio', 'vigilante', 'propietarios', 'vuelta', 'espera', 'perú', 'playas', 'público', 'venden', 'adueñarse', '50', 'metros',
       'marea', 'clara', 'ingreso', 'libre', 'ley', '1&nbsp;000', 'acceso', 'salida', 'hoy', 'discutas', 'graba', 'mañana', 'denúncialo',
       'municipalidad', 'garantizar', 'superintendencia', 'nacional', 'bienes', 'estatales', 'capitanía', 'puerto', 'tercero', 'hábeas',
       'corpus', 'transitar', 'razón', 'legal', 'menor', 'abrirlo', 'pruebas', 'abogado', 'prometí', 'calma', 'denuncia', 'todos', 'aspillaga', '&', 'asociados', 'tránsito',
       'whatsapp', '942&nbsp;437&nbsp;464', 'síguenos', 'verano'}
