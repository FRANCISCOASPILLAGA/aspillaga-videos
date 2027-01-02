# Lecciones del Estudio (se actualizan con números; nada de suposiciones)

## Auditoría del viernes 1-ene-2027, 19:26 (vidIQ: 20 créditos diarios reclamados a las 19:10; 10 usados, quedan 10 para la corrida de las 7:43 del 2-ene)
- **Facebook:** «error que cuesta caro» con pestañas (pensión, hoy 13:17) ya tiene **207 vistas** (202 de alcance) a las 6 h; el drama 2D de la chapa (hoy 08:38) 116 a las 11 h; el feriado (31-dic 08:38) llegó a 341. Los reels de la noche siguen abajo: papeleta (31-dic 19:20) 30 a las 24 h, hábeas (30-dic 20:01) 42, CTS de otra rutina (31-dic 18:55) 38.
- **Mismo molde, distinta hora:** «error con pestañas» a las 13:17 → 207 en 6 h; a las 19:20 → 30 en 24 h (unas 7 veces menos).
- **Instagram:** pensión 66 vistas (5,1 s de tiempo medio; 65,6 % de salto) a las 6 h; chapa apenas 15 (10,8 s; 80 % de salto), aunque el drama 2D había sido el mejor de IG (feriado 119, hábeas 92). Papeleta 25 (16,4 s). Diálogo partido sigue al fondo (pasaje 7, visitas 7).

## Decisiones del 1-ene, 18:43 (apoyadas en los números de arriba)
- **Horario (se mueve):** en FB, los 4 reels publicados entre las 18:55 y las 21:00 quedaron en 24–42 vistas, frente a 207–212 de la franja de 13:15–13:50 y 116–341 de la mañana. Desde el sábado 2-ene, el reel 3 se produce en la corrida de las 12:43 y se publica al menos 30 minutos después del reel 2 (antes de las 15:00); la corrida de las 18:43 queda para el informe, las métricas y, si el reel 3 no salió al mediodía, para recuperarlo. Se le avisa a Francisco para que lo confirme o lo cambie.
- **DUPLICAR** «error que cuesta caro» con cifra en soles y pestañas (mejor del día en FB y en IG).
- **MANTENER** el drama 2D, pero variando el gancho (la chapa no repitió en IG lo del feriado y el hábeas).
- **PROBAR** «tema del día» (playa, publicado a las 19:23): medir a las 7:43 y a las 24 h.

## Lecciones de proceso del 1-ene, corrida de las 18:43 (reel 3, constitucional, «tema del día» con pestañas)
- Motor nuevo: reel_playa/ (parche.py sobre reel_pension; subs_playa.py + escenas_playa.py; assets_playa.py con Martín de polo verde y short, Lucía en coral, el vigilante de uniforme beige con la mano en alto, fondos de playa abierta y de la reja del condominio). Diagramas propios en SVG: corte de la playa con la franja de 50 m y vista desde arriba con las vías de acceso cada 1 000 m.
- Jurídico (auditorías A y B): la Ley 26856, art. 1 dice «una franja no menor de 50 metros de ancho paralela a la línea de alta marea» (PDF de la SBN); la municipalidad abre el acceso solo «en caso de incumplimiento» (art. 28 del D. S. 050-2006-EF); el hábeas corpus, «sin razón legal» (restricción arbitraria) y con el art. 200.1 de la Constitución (procede contra «persona»); citar el art. 33 de la Ley 31307, no el 33.7 («territorio nacional»). TC Exp. 03640-2021-HC (club privado de Cerro Azul, según la Defensoría): no se citó porque no se leyó completo.
- Voz: «hábeas» con 'ˈaβeˌas' Whisper oye «avias»; con 'ˈabeˌas' (b oclusiva) oye «aveas» = [ˈabeas], correcto. Usar esa sustitución en voz_drama.py.
- Tribunal: la 3.ª pestaña debe decir literalmente «PASADO» (formato hoy, mañana y pasado), con el subtítulo en 20 px; en el cierre, «Guárdalo» y «Envíaselo» se iluminan cuando la voz los dice y «+ Síguenos» entra con «síguenos» (84–88 s no puede quedar quieto); la nota al pie cambia con el subtítulo, no antes.
- Render: cambiar el tempo de una línea temprana (L03) obliga a re-renderizar desde ahí; ajustar todas las duraciones antes del primer render completo.
- Tiempos: de 18:45 a 19:23 (38 min) con motor adaptado, fondos y personajes nuevos, investigación en paralelo, 2 auditorías, una vuelta del tribunal, un render completo y 2 re-renders parciales.

## Auditoría del viernes 1-ene-2027, 07:50 (vidIQ: 15 créditos extra; IG 25 reels, FB 25 publicaciones, TikTok 20 videos)
- **Facebook:** el drama 2D con pestañas «Trabajó el 1 de enero» (31-dic 08:38) llegó a **331 vistas** (310 de alcance) en 23 h: el mejor reel propio de la página (antes: visitas, diálogo partido, 209). Siguen: promesa (drama) 92, brindis (error) 80, contrato (error) 43, hábeas (drama, publicado a las 20:01) 39, papeleta (error con pestañas, a las 12 h) 29, CTS (otra rutina) 20, pasaje (diálogo partido) 16. Imágenes: 0–3 vistas.
- **Instagram:** los 3 dramas 2D son los 3 reels más vistos de la cuenta: promesa 122 (36,2 s), feriado 119 (18,1 s), hábeas 92 (20,2 s). Todo lo demás ≤ 36 vistas. Papeleta: 7 vistas pero 16,0 s de tiempo medio (buena retención, poca distribución). Diálogo partido: pasaje 4 vistas (2,4 s), visitas 7 (4,1 s). Contrato y pensión de viudez siguen en 0.
- **TikTok (rutina de TikTok):** 130–760 vistas; arriba «¿Te toca trabajar el 1 de enero?» 760, «la casa que compraste estando casado» 721 y «pelea por el taxi» 659.
- **Horario:** el mejor reel de FB salió a las 08:38 (331) y el segundo a las 13:47 (209); los de la noche quedaron más abajo (hábeas 20:01 → 39; papeleta 19:20 → 29 a las 12 h), pero también hay reels de mañana con poco (central de riesgo 09:27 → 12).

## Decisiones del 1-ene (apoyadas en los números de arriba)
- **DUPLICAR** el drama 2D con pestañas (ganador en FB y en IG): reel 1 de hoy en ese molde, con otra materia (civil y penal: «¿Te cambiaron la chapa?»), publicado a las 08:38.
- **MANTENER** «error que cuesta caro» con personajes animados y pestañas (papeleta: 16 s de retención en IG) para un reel del día; **FRENAR** el diálogo partido en IG (4–7 vistas en sus 2 últimas piezas).
- **Horario: sin cambio en la tarea.** En FB, 3 días por franja: mañana 331, 43 y 12; mediodía 209, 80 y 16; noche 92, 39 y 29 (a las 12 h). El molde pesa más que la hora y los datos no bastan para mover las corridas. Sí se decide: el reel más fuerte del día (drama 2D) va en la franja de la mañana.
- La tarea pide 3 moldes distintos al día: el drama 2D va en el reel 1 (el de la mejor franja) y los otros dos toman su técnica (personajes animados, historia con giro y pestañas) dentro de otro molde.

## Lecciones de proceso del 1-ene, corrida de las 7:43 (reel 1, drama 2D con pestañas, inquilinos)
- Jurídico (auditor A, obligatorio): con un solo mes de deuda no hay causal de desalojo por falta de pago (art. 1697 CC: mes anterior + otro mes + 15 días, salvo pacto distinto): decir siempre «según el caso» o «si se cumplen los requisitos de ley». Desalojo notarial (Ley 30933): FUA o escritura pública con DOS cláusulas (allanamiento a futuro y sometimiento expreso); el notario constata y el juez de paz letrado ordena. El art. 920 CC no procede contra el propietario: nunca aconsejar «recupera tu casa por tu cuenta». «Te ayudamos a recuperar…» suena a promesa: usar «a reclamar».
- Diseño (jurado 9): notas al pie largas → tarjeta de ancho completo y letra de 27 px, nunca fuera del marco; sellos anchos (≥ 700 px) no entran con «stamp» (2,1×) sino con «stamp2» (1,45×) o «pop»; la utilería en la mano se dibuja con la mano encima del objeto (si no, «flota») y, si la mano cae bajo y = 1290, el personaje sube (gradas, pies a 1580) para que el subtítulo no la tape.
- Voz: «En la puerta…» al inicio se come el «En» (usar «Pegado en la puerta…»); «Debe setecientos» → Whisper oye «Debes» (usar «Su deuda: setecientos soles»); «resuelve en» → «resuelven» (usar «tiene veinticuatro horas para resolver»); «Milagros» al inicio de frase → «Pilagros» (anteponer «Y»).
- Tiempos: de 07:54 a 08:38 con motor copiado, investigación en paralelo (subagente), 2 auditorías, 3 vueltas del jurado 9 y 3 renders completos (~1,5 min cada uno).

## Auditoría del jueves 31-dic-2026, 19:22 (vidIQ, IG)
- El drama 2D sigue arriba en retención: feriado (hoy 08:40) 57 vistas y 22,5 s a las 11 h; hábeas 91 y 20,5 s; promesa 122 y 36,2 s.
- El diálogo partido se cae en IG: pasaje (13:38) 0 vistas a las 6 h; visitas 7 vistas y 4,1 s (aunque en FB tuvo 202). Tercer reel con 0 vistas en IG (contrato, pensión de viudez, pasaje): pedir a Francisco que revise avisos o restricciones en la app.
- Decisión para el 1-ene: 2 de 3 reels en drama 2D (materias distintas) y el tercero en «error que cuesta caro»; el diálogo partido solo para FB hasta entender el 0 de IG.
- Proceso (orden suprema de esfuerzo medio, 31-dic): una sola vuelta de tribunal con un subagente que juzga como 5 jurados, y solo se re-renderizan los tramos corregidos (rerender.py).

## Auditoría del jueves 31 de diciembre de 2026, 07:50 de Lima (vidIQ: 10 créditos extra; IG 24 reels y FB 25 publicaciones)
- **Facebook (primera lectura desde el 29-dic):** reels: visitas (diálogo partido, familia, 30-dic 13:47) **202 vistas**, el mejor reel propio en FB; promesa (drama 2D, 29-dic 21:30) 91; brindis («error que cuesta caro», 29-dic 15:32) 79; divorcio/separación (otra rutina) 54; pensión de viudez («Hoy en el Estudio») 39; contrato 34; hábeas corpus (drama 2D, a las 12 h) 27; departamento 24; viaje de menores 19; renuncia 17; central de riesgo 11. **Imágenes: 0 a 4 vistas** (historietas 1, 3 y 2; diferencias 4; carruseles 0; reto 3; hurto o robo 0).
- **Instagram:** hábeas corpus (drama 2D) 60 vistas y **19,2 s** de tiempo medio a las 12 h (2.º en retención); promesa (drama 2D) sigue en 122 vistas y 36,2 s (no subió desde el 30-dic); usurpación (otra rutina) 12 vistas y 10,8 s; visitas apenas 3 vistas y 2,0 s (al revés que en FB); «¿Trabajas el 1 de enero? triple» (otra rutina, 27-dic) 35 vistas pero 3,4 s.
- **Anomalía IG que sigue:** el reel del contrato (30-dic 08:45) y «Hoy en el Estudio» pensión de viudez (29-dic) siguen con 0 vistas a las 23 y 38 h.
- TikTok: sin lectura hoy (sin créditos diarios hasta las 19:00 de Lima).

## Decisiones del 31-dic (apoyadas en los números de arriba)
- **Imágenes: FRENADAS** en FB (mediana ≈ 1,5 vistas frente a ≈ 34 de los reels): se aplica la regla de Francisco del 30-dic (90 % reels; en Facebook solo reels; imágenes solo como carruseles útiles en IG). Hoy no hay imagen 1 ni imagen 2.
- **DUPLICAR** el drama 2D (lidera la retención en IG y es 2.º en FB): reel 1 de hoy, laboral («Trabajó el 1 de enero»), con el formato «hoy, mañana y fin de mes».
- **MANTENER** el diálogo partido (202 vistas en FB): reel 2 de las 12:43 en ese molde, otra materia. **MANTENER** «error que cuesta caro» (79 en FB, 11,2 s en IG): candidato para el reel 3 de las 18:43. No se hacen 2 dramas al día: la tarea pide moldes distintos en los 3 reels.
- Tema de temporada con buen alcance: «¿Trabajas el 1 de enero?» (35 vistas en IG, el más visto de los no-drama) se rehízo como drama para ganar retención.
- Horarios: sin cambios (falta la regla de 3 días); ojo con la franja de 13:47 (202 en FB).

## Lecciones de proceso del 31-dic, corrida de las 7:43 (reel 1, drama 2D con pestañas)
- Motor nuevo: estudio/herramientas/reel_triple/ (copia de reel_habeas): personajes Kevin (cocinero con gorro y mandil), su jefe (calvo con bigote) y Mila; fondos pollería (calendario de pared por fecha; versión sin pizarra y versión sin letreros) y sala de Año Nuevo con «¡FELIZ 2027!» (versión sin guirnalda ni reloj para primeros planos); utilería boleta, calendario grande, tarjeta del cálculo; mecanismo CLS (clases por tiempo) para pestañas y tarjetas.
- **Formato «hoy, mañana y pasado»:** 3 pestañas arriba (y 236–342; activa en amarillo, al final en verde), título grande al inicio y, por pestaña, su dato (chip) y su consejo (chip verde «CONSEJO» en y 410–530). El jurado 12 exigió el consejo en cada pestaña.
- Tribunal: nada de cajas vacías más de 1 s (primero un inserto con la cifra y luego la tarjeta que se llena en 0,7 s; filas que aparecen al decirlas); ningún contador de un plazo empieza en 0 («0 años» se lee como dato falso); objetos en las manos en primer plano caen bajo los subtítulos: mostrarlos aparte, encima de y = 1290, o como recuadro arriba a la izquierda; ningún sello sale del cuadro ni entra a x > 940.
- Jurídico: «vale el triple» siempre con su condición (sin descanso sustitutorio); el pie del ×3 nombra las tres partes (feriado + día trabajado + sobretasa); no hay plazo legal para dar el descanso sustitutorio, así que la boleta «debe» traer el pago solo si no se dio el descanso; Res. 1594-2026-SUNAFIL/TFL (descanso otorgado y acreditado = sin pago adicional); inspección en «algunas» microempresas a cargo de la región desde el 10-07-2026.
- Voz: «Kevin gana» → Whisper oye «que venga a» (usar «El sueldo de Kevin es de…»); «Jueves» al inicio se oye «Cueves» (anteponer «Este»); «Si no te pagan» se perdía bajo la música (anteponer «Y»).
- Tiempos: de 07:54 a 08:40 con motor copiado, historia nueva, 2 auditorías y 2 vueltas de tribunal; el render completo tarda ~2 min con 2 CPU.

## Lecciones de proceso del 31-dic, corrida de las 12:43 (reel 2, consumidor, diálogo partido con pestañas)
- Motor nuevo: estudio/herramientas/reel_pasaje/ (parche.py arma build.py desde reel_visitas). Pestañas «hoy / 15 días hábiles / después» como 3 elementos por estado (normal, «on», «done») con sus tiempos, sin tocar el JS. Subtítulos de más de 64 caracteres a 42 px (clase «xl»): nunca 3 renglones.
- Tribunal (J1, J9 y J12 lo marcaron a la vez): las tarjetas grises numeradas de espera ya se ven como «plantilla sin terminar» si duran más de 1 s. Desde hoy, cada tarjeta entra con pop cuando la voz la nombra, sin hueco previo.
- Diseño: pies de fuente a 28 px y de 60 caracteres como máximo (uno de 68 se salía del cuadro); nada de tableros o letreros del fondo asomando detrás del gancho o de una cabeza (fondo sin texto en esas zonas, o caja sólida encima); sellos a ≥ 30 px de globos y personajes, y con el borde derecho en x ≤ 915.
- Retención: el remate guardado para el final debe VERSE (p. ej., «PUEDEN COBRARTE S/ 180» que vuelve a caer), no solo decirse. «+ Síguenos» entra cuando la voz dice «síguenos».
- Voz: «Tercero:» al inicio → en la mezcla Whisper oye «Cerceros» (usar «Y tercero:»); «No, Carmen. Si…» → «carmens» (usar «No, Carmen: si…»). Atempo 1,03–1,05 en las líneas largas ajusta a 90 s sin perder dicción.
- Jurídico: el 66.7 exige aviso previo y fehaciente de 24 h o más y solo permite cobrar el costo efectivo de emitir el nuevo boleto; el DU 061-2010 es inconstitucional (no citarlo); atribuir cada dato a su fuente exacta (la nota de Indecopi del 04-11-2026 no habla del costo de emisión). «Ya no aplica» se cambió por «la ley ya no te garantiza el cambio sin penalidad» (más preciso).
- Tiempos: de 12:52 a 13:38 (46 min) con motor adaptado, investigación, 2 auditorías y 2 vueltas del tribunal; el render completo tarda ~1,5 min con 2 CPU.

## Auditoría del miércoles 30 de diciembre de 2026, 19:01 de Lima (vidIQ: 20 créditos; IG reels y TikTok; FB no disponible)
- **Instagram — el drama animado 2D es, por lejos, lo mejor de la cuenta:** «Trato de 10 años» (29-dic, 21:31) lleva 122 vistas y **36,2 s de tiempo medio** (40 % del video; salto 52,8 %). El máximo anterior de retención era 11,2 s (el brindis). La mediana de los reels de la cuenta sigue en ~6–10 vistas.
- IG, resto: brindis («error que cuesta caro», 29-dic) 21 vistas y 11,2 s; «¿Despido o renuncia?» (diferencias, 30-dic 12:37) 4 vistas y 9,9 s; desalojo notarial (otra rutina, 29-dic) 11 vistas y 5,8 s; visitas (diálogo partido, 30-dic 13:49) 2 vistas y 2,8 s a las 5 h; pantallita (central de riesgo) 6 vistas y 2,4 s.
- **Anomalía IG:** el reel 1 de hoy (contrato, 08:45) y «Hoy en el Estudio» pensión de viudez (29-dic 17:18) tienen 0 vistas a las 10 y 26 horas. Instagram podría no estar distribuyéndolos: pedir a Francisco que los revise en la app (avisos o restricciones).
- TikTok (rutina de TikTok): 30-dic 92–168 vistas (recientes); 29-dic 271–457; los máximos de la semana siguen siendo «Viviste años con tu pareja» (844, 25-dic 19:30) y «Te niegan un préstamo» (840, 23-dic 19:30). Las de las 19:30 siguen arriba.
- Facebook: vidIQ respondió «temporalmente no disponible»; Windsor sigue con las lecturas pausadas. Sin dato nuevo de FB.

## Decisiones del 30-dic, 18:43 (apoyadas en los números de arriba)
- **DUPLICAR** el drama animado 2D: el reel 3 de hoy va en ese molde (constitucional: control de identidad y hábeas corpus en Año Nuevo).
- **MANTENER** «error que cuesta caro» (11,2 s) y «diálogo partido» (medir mañana: hoy solo 5 h de vida).
- **FRENADO** sigue la pantallita (2,4 s).
- Mañana, jueves 31-dic: si el drama del hábeas corpus pasa de 20 s de tiempo medio en IG a las 24 h, 2 de los 3 reels diarios irán en drama 2D (materias distintas). Horarios: el drama del 29-dic salió a las 21:31; con 1 sola pieza no se mueve el horario (regla de 3 días).

## Lecciones de proceso del 30-dic, corrida de las 18:43 (reel 3, drama 2D del hábeas corpus)
- Motor nuevo: estudio/herramientas/reel_habeas/ (copia de reel_drama con personajes Rosa, Mateo y policía; fondos de sala de Año Nuevo, calle con bodega, comisaría por fuera y por dentro, juzgado de noche; fuegos artificiales y circulina animados).
- Voz Kokoro: «hábeas» con los fonemas por defecto suena «ábias»: usar 'ˈaβeˌas' o 'ˈaβeˈas' (Whisper oye «aveas» = hábeas). «de ene i» al final de la frase se oye «DNA»: ponerlo en medio. «Si eres…» al inicio se funde («Tieres»): anteponer «Y». «Sube» → «Subed»: usar «Súbete». «ma» → «mas»: usar «mamá». El policía: em_santa bajado ~2 semitonos (asetrate 0,87) y 0,5 s de pausa con el personaje anterior.
- Jurídico: el control de identidad NO es automático (art. 205.2: facilidades para mostrar el documento en el lugar; 205.4: según la gravedad del hecho o el ámbito de la operación; STC 01356-2024-PHC/TC, fundada); las 4 horas son para peruanos (12 para extranjeros) y se cuentan desde la intervención; ante una detención arbitraria, el juez resuelve de inmediato (art. 34, Ley 31307). Las horas de la historia deben verse en pantalla (la de la intervención incluida).
- Diseño (tribunal): las etiquetas, cintas y chapas van debajo de los 230 px (desde hoy: etiqueta a y = 240, «Historia ilustrativa» a y = 352, chips y franjas a y ≥ 410, primeros planos 60 px más abajo); un letrero o un reloj del fondo no puede quedar tapado por una cabeza o un chip (subirlo o usar el fondo sin letrero en los primeros planos); nada de texto de utilería bajo los subtítulos (la etiqueta de la bolsa y el rótulo de la carpeta se suben o se quitan); el policía habla con boca seria (sin lengua), para que no parezca burla.
- Retención (jurado 1): en la parte legal, alternar tarjeta e inserto de la historia cada 1,5–2,5 s, y empezar «Esto dice la ley» todavía dentro de la historia.
- Privacidad: el complemento de privacidad bloquea los scripts que juntan el correo de la cuenta con nombres que parecen de clientes. En los reels ya no va el correo dentro del video (va en la portada y en la descripción) y los documentos de utilería no llevan nombres.

## Auditoría del miércoles 30 de diciembre de 2026, 07:50 de Lima
- Sin lecturas nuevas: Windsor sigue con las lecturas pausadas y vidIQ está en 0 créditos hasta las 19:00 de Lima. Las decisiones de hoy se apoyan en las lecturas del 29-dic (FB 07:55; IG 19:05).
- Dato nuevo del historial de Windsor: la rutina «Hoy en el Estudio» sí publicó el 29-dic (17:17–17:18, pensión de viudez: FB carrusel + reel, IG reel). En IG, a las 2 h, tenía 0 vistas (lectura 19:05): medirla de nuevo hoy.

## Decisiones del 30-dic (apoyadas en los números del 29-dic)
- **Duplicar** «error que cuesta caro» (mejor retención en IG: 9,9 s el brindis y 6,9 s el viaje de menores): REEL 1 de hoy en laboral («no te renovamos el 31 de diciembre» + 30 días hábiles), con otra apertura (no «le costó»: «ya no pudo reclamar»).
- **Mantener** la historieta de 4 viñetas por la meta (imagen 1, civil: pirotecnia) y medirla frente a la del préstamo (29-dic).
- **Frenado** el molde «pantallita y píldoras» en IG (2 de 2 bajo 3 s de retención): hoy no se usa.
- **Pendiente de medir** (18:43, después de las 19:00): drama 2D «trato de 10 años» (29-dic) frente al brindis; si supera 6 s de retención media en IG, repetir el molde en el reel 3 de hoy.
- Ningún horario cambia todavía (faltan lecturas de 3 días seguidos).

## Auditoría del martes 29 de diciembre de 2026, 07:55 de Lima (vidIQ: solo 5 créditos extra; se leyeron 25 publicaciones de Facebook)
- Facebook, reels del lunes 28-dic (lectura a las 11–22 h de publicados): «departamento en planos» (molde pantallita y píldoras, 20:53) 24 vistas en ~11 h; «nunca firmes tu renuncia» (diálogo partido, 09:51) 15 vistas en ~22 h; «viaje de menores» (error que cuesta caro, 15:18) 14 vistas en ~16,5 h. El piloto de la pantallita es el que más rinde por hora (≈2,2 vistas/h frente a 0,7–0,8 de los otros).
- Facebook, imágenes del 28-dic: historieta 1 vista y diferencias 3 vistas. Mediana de las 25 publicaciones leídas: 4 vistas.
- Facebook, «Hoy en el Estudio» de las 17:15: 25-dic 217 vistas, 26-dic 213, 27-dic 45. Sigue siendo la franja que más rinde en FB, pero bajó el 27-dic.
- Instagram y TikTok: sin lectura hoy (créditos diarios de vidIQ ya usados en el día UTC; se renuevan a las 19:00 de Lima). Se leen en la corrida de las 18:43.

## Decisiones del 29-dic (apoyadas en los números de arriba)
- **Repetir** el molde pantallita y píldoras (superó la mediana de FB: 24 frente a 4) con otro tema: se hizo el reel 1 «Pagaste tu deuda… y sigues como deudor».
- **Duplicar** el mecanismo ganador de TikTok («Te niegan un préstamo por una deuda que ya pagaste», 836 vistas) en FB e IG: hecho en el reel 1, con la norma nueva (Ley 32327 y Res. SBS 01741-2026).
- **Variar** la pantallita: el tribunal (jurado 1) la sintió «diapositivas con voz» entre 31 y 53 s; se intercalaron una infografía a pantalla completa y un diagrama animado. Medir el martes 30-dic si esta versión retiene más.
- **Mantener** las imágenes por la meta, aunque rinden poco (1–3 vistas en FB); el esfuerzo va a los reels.
- No se mueve ningún horario: faltan 3 días de lecturas de los reels nuevos.

## Números al lunes 28 de diciembre de 2026, 20:56 de Lima (vidIQ; 20 créditos diarios, se usaron 20)
- TikTok es, por lejos, la red que más rinde: 15 videos del 21 al 27-dic promedian 401 vistas (mediana 410; mín. 199, máx. 836) y 2,4 me gusta por cada 100 vistas.
- Facebook: mediana de 4 vistas por publicación (18 publicaciones del 25 al 27-dic). Solo dos llegaron a ~215 vistas, y salieron a las 17:15 de Lima, el mismo minuto que los reels «Hoy en el Estudio» en IG (contenido inferido por la hora; Windsor no deja leer el texto).
- Instagram: cuenta nueva y chica: reels con mediana de 10 vistas (máx. 35), imágenes y carruseles 1–2 vistas.
- Hoy (28-dic) todo es muy reciente: reels de FB 12–14 vistas e IG 4–7 a las pocas horas; se miden de nuevo el martes 29-dic a las 7:43.

## Qué dicen los números (decisiones)
- TikTok, ganadores por valoración: «Te niegan un préstamo por una deuda que ya pagaste» (836 vistas, 25 me gusta), «Compraste un terreno y otro lo inscribió primero» (541; 16), «Dos años sin vacaciones» (498; 20), «Tu papá falleció sin testamento y el banco no te deja retirar» (457). Patrón: problema personal concreto con plata o propiedad, en segunda persona. **Duplicar**: rehacer ese mecanismo con otro caso (p. ej., «te siguen cobrando una deuda que ya pagaste»).
- Horario TikTok: 19:30 promedia 428 vistas (7 videos) y 12:30, 402 (7 videos): diferencia chica; **mantener** ambos.
- Facebook: el mejor rendimiento vino de «Hoy en el Estudio» a las 17:15 (≈ 215 vistas, unas 50 veces la mediana). **Mantener** esa franja y vigilar que la rutina de las 17:10 publique (el 28-dic no salió nada del Estudio en FB a esa hora).
- Instagram: los reels rinden unas 10 veces más que las imágenes; las imágenes se mantienen por la meta, pero el esfuerzo va a los reels. **Probar** la semana que viene un reel de prueba (`trial_params`) para llegar a no seguidores.
- No se cambia ningún horario de FB ni de IG hasta tener al menos 3 días de lecturas de los reels nuevos.

## Lecciones de proceso (tribunal y auditorías del 28-dic, reel «viaje de menores»)
- Subtítulos: el nombre del Estudio va en un solo bloque de dos líneas («En el Estudio Jurídico / Aspillaga & Asociados»); un contenedor flex sin salto de línea lo corta por los bordes.
- La bandera dibujada con franjas se aplana si su contenedor usa `align-items:center`: fijar `align-items:stretch` en `.flag`.
- Tarjetas y globos: al menos 24 px de aire sobre las cabezas, contando el zoom de cámara.
- Audio: codificar AAC con `-aac_pns 0 -aac_is 0` y limitador; los efectos de sello generaban picos de +4 dBTP.
- En los cortes largos del Estudio (más de 10 s con el mismo plano), intercalar escenas (aeropuerto, terminal, juzgado) para que no parezca «diapositivas con voz».
- Coherencia de la historia: la hora del vuelo, el cielo (noche/día) y la voz («en una noche») deben coincidir.
- Jurídico: decir «permiso notarial» también para los viajes dentro del Perú (así lo piden las empresas) y no prometer resultados («el juez decidirá según el caso»).
- El tribunal pidió siempre «síguenos» (skill invitar-guardar-compartir-seguir).

## Piloto del molde «caricatura oficial con pantallita de la prueba y píldoras» (reel 3, 28-dic, consumidor)
- Motor: estudio/herramientas/reel_pantallita/ (build.py, estilos.css, assets3.py, portada.py, guion.json, duraciones.json). Escenas nuevas: obra con cerco, sala de ventas, oficina de Indecopi; personajes Luis (chaqueta terracota), vendedor (polo naranja) y agente (chaleco marrón).
- Lo que pidió el tribunal y ya quedó como regla del molde: cortes secos (sin fundidos) con whoosh 0,22 s antes; empuje lento de cámara en cada plano y en cada píldora, anclado en la pantallita (origen x = 1000) para no acercarla al borde; pantallita y tarjetas a ≥ 50 px del borde derecho; contador animado en la cifra del gancho; ninguna tarjeta ni subtítulo dura menos de 2 s; el último subtítulo termina 0,3 s después de la voz y en la placa final entra el botón verde grande del WhatsApp; «Atendemos en todo el Perú» con bandera entra justo al decir «Perú»; efectos ~16 dB bajo la voz y música con atenuación sostenida en las pausas; los ✓ de una lista caen en la palabra exacta; la historia termina antes de pagar la promesa del inicio («Como te prometí: …»), justo antes del Estudio.
- Jurídico (dos auditorías + jurado 5): al citar la prescripción del art. 121 decir siempre desde cuándo corre (desde la falta o, si sigue, desde que termina); el 115.1 f) solo procede si cumplir ya no es posible o razonable y hay que pedirlo en la denuncia.
- Pendiente del molde (jurado 11): la barra superior y la franja inferior quedan bajo la interfaz de TikTok y Reels; revisarlo en la plantilla de la serie.

## Para mañana (martes 29-dic-2026)
- 7:43: medir otra vez los 3 reels de hoy y el piloto; si el piloto supera la mediana de su red, repetir el molde con otro tema; si no, variar el gancho.
- Rehacer el mecanismo ganador de TikTok en un reel (deuda que ya pagaste / centrales de riesgo).
- Materias usadas hoy: civil (imagen 1), laboral (reel 1), familia (reel 2 e imagen 2), consumidor (reel 3).
- El motor del reel está en estudio/herramientas/reel_plantilla/build.py (cambiar guion.json, CH, escenas y SFX).

## Lecciones de proceso del 29-dic (tribunal y auditorías)
- Centrales de riesgo: la regularización de la Ley 32327 solo cubre pagos posteriores al último RCD publicado (art. 5.2, Res. SBS 02531-2025); si pasó más de un mes y la deuda sigue «vencida», es rectificación por reclamo. Los 2 días hábiles del art. 42.3 son de las centrales PRIVADAS; decir siempre que actualizar no es borrar el historial.
- Reclamos a bancos: citar el art. 88.1 de la Ley 29571 (Ley 31763) y la Res. SBS 04036-2022 (15 días hábiles), no el art. 24.1; reclamar antes no es requisito para ir a Indecopi.
- Conciliación: el art. 18 de la Ley 26872 dice «título ejecutivo» desde la Ley 31165 (2021); la ejecución se pide al juez. La conciliación previa es obligatoria por distritos conciliatorios (Lima y Callao desde 2001; el resto según calendarios, el último D. S. 025-2025-JUS): no decir «en todo el Perú».
- Diseño: con empuje de cámara, los pies de los personajes van a y ≤ 1012 en la escena (si no, se cortan); cifras y teléfonos en subtítulos con espacios de no separación (&nbsp;); ninguna ficha < 2 s; las cifras grandes caben con margen ≥ 30 px en su tarjeta; sellos y etiquetas no se montan entre sí.
- Voz: «aún aparecía» se funde («a una parecía»), «avisa a» y «ese avisara» también: reformular antes de grabar. Whisper por trozos de 25 s inventa errores en los cortes: auditar el MP4 línea por línea.
- Historietas: el motor nuevo en HTML (estudio/herramientas/historieta/) da mejor acabado que el de PIL; el chat de la viñeta 2 debe mostrar la prueba (la promesa de pago) si luego se dice que el chat sirve como prueba.
- Reel «error que cuesta caro» (penal, 29-dic): el tribunal marcó dos veces el medio panel vacío; la solución que aprobó es mostrar lo que viene como huecos grises numerados que se llenan al decirlo. Los subtítulos se ajustan solos a la pausa más cercana (±0,6 s) para entrar con la voz; con cifras dichas dígito por dígito se fija a mano el corte siguiente. Las pausas añadidas van entre palabras, nunca dentro de una cifra («Dosaje | cero coma ocho»): así Whisper deja de oír «Dos ajes». Con zoom de cámara, medir el aire al final del acercamiento.

## Métricas de IG leídas el 29-dic (vidIQ) y decisiones
- Retención en IG (tiempo medio de visualización): «error que cuesta caro» (brindis) 9,9 s; diálogo partido (renuncia) 7,5 s; viaje de menores 6,9 s; pantallita (central de riesgo) 2,75 s; pantallita (departamento en planos) 1,7 s. El máximo sigue siendo «3 pisos» (119 vistas).
- Decisión: SE FRENA el molde «pantallita y píldoras» en IG (2 de 2 por debajo de 3 s). SE DUPLICA «error que cuesta caro» (con gancho negativo y cifra en soles) y se mantiene «diálogo partido».
- Las cifras son muy bajas (de 2 a 23 vistas): son tendencias, no leyes. Volver a medirlas el 30-dic.
- El drama animado 2D (promesa de matrimonio, 29-dic) se mide el 30-dic y el 31-dic frente al brindis.

## Lecciones del piloto «drama animado 2D» (29-dic)
- El tribunal de 12 tomó 4 vueltas. Errores encontrados: la boca y el parpadeo (CSS), plano legal de 24 s, el plazo vago («Poco después»), la tarjeta que se desborda al estrecharla y el botón tapado por los subtítulos.
- Regla del molde: después de cambiar el ancho de una tarjeta, revisar a tamaño real cada tarjeta, no solo la que se tocó.
- Pendiente para la próxima pieza del molde: subtítulos de 4 palabras como máximo, a tamaño fijo; subtítulos por debajo de las manos (y ≈ 1440); textos de 2 s como mínimo; íconos planos en vez de emojis; insertos cada 2–3 s también en la parte de Francisco.

## Lecciones de proceso del 30-dic (historieta de la pirotecnia y reel 1 laboral)
- Historieta: el motor nuevo de comic.py se reusa importándolo (comic_pirotecnia.py + assets_pirotecnia.py). Ajustes que pidió el tribunal: citas legales a ≥ 17 px; «Historia ilustrativa» a 21 px; el título con margen para la cuadrícula 3:4 de Instagram (ancho ≤ 996 px); la cola del globo no entra al cabello; nada cortado en el borde de la viñeta (planta, sol); objetos «colgando» (tendedero) siempre anclados.
- Jurídico (pirotecnia): decir «la pirotecnia puede ser» actividad riesgosa (no hay casación que lo diga), el art. 1972 exige «hecho determinante» de tercero y la conciliación es obligatoria solo donde rige (Lima y Callao, por ejemplo), salvo excepciones.
- Jurídico (despido): el art. 36 del TUO dice «30 días naturales»; los días hábiles salen del art. 58 del D. S. 001-96-TR y del criterio de la Corte Suprema; decir siempre «desde el día siguiente al despido»; la indemnización del art. 38 es del régimen general (en mypes es menor: art. 56 del D. S. 013-2013-PRODUCE); no presentar el monto como seguro («ya no pudo reclamar», no «perdió»).
- Reel: el tribunal marcó DOS veces los subtítulos de menos de 2 s (29-dic en el drama, 30-dic en el reel 1): desde hoy, subtítulos en frases enteras de 2 s o más (salvo cortes de puntuación), las frases de más de 44 caracteres a 46 px y nunca en 3 renglones. Proponerlo a Francisco como regla escrita de la skill del Estudio.
- Reel: las escenas de diagrama deben arrancar con sus huecos numerados desde el primer cuadro (si no, queda un «flash» vacío de 0,2–0,3 s en cada corte).
- Tiempos: con el motor ya hecho, imagen + reel con tribunal completo tomaron de 07:46 a 08:44 (la historieta se publicó a las 08:09).

## Lecciones de proceso del 30-dic, corrida de las 12:43 (imagen 2 penal y reel 2 familia)
- Imagen «diferencias» con historia: el objeto del tema (el celular) debe verse grande y entero en las dos escenas; si una columna muestra la pena agravada, la otra también (penas comparables, con la pena sin agravantes debajo); poner el nombre de cada personaje junto a él; la versión TikTok va a 900 px de ancho centrada en x ≈ 470 (zonas de la interfaz).
- Jurídico (hurto/robo): el umbral de la falta del art. 444 es el 10 % de la UIT (Ley 31787), no la RMV; el robo de celular es agravado (art. 189, inc. 9, D. Leg. 1578: 12 a 20 años); decir «en la comisaría o ante la Fiscalía».
- Reel «diálogo partido» (nuevo motor reel_visitas): media pantalla arriba y abajo con penumbra en quien no habla; dos voces (em_alex y em_santa) pasan la dicción. El tribunal pidió movimiento desde el primer segundo (aviso del chat y «!»), un personaje pequeño reaccionando en las infografías y que ninguna tarjeta gris espere más de 1 s sola: se llena con un sello o una tarjeta central que diga lo que dice la voz (lo marcó también el 29 y el 30-dic por la mañana).
- Subtítulos: cuando el ajuste automático no encuentra la pausa (±0,6 s), fijar el corte a mano en FIJO midiendo las pausas del WAV (hoy L03, L09 y L16).
- Voz: «este Año Nuevo a Andrés» fundió la «a»; se reformuló («Andrés pasa este Año Nuevo con sus hijos»).
- Jurídico (familia): el art. 88 del CNA se presenta como requisito que el juez evalúa según el interés superior del niño (no absoluto: Cas. 3841-2009 Lima); la variación de tenencia del art. 91 va en un nuevo proceso; la Cas. 2154-2018-Arequipa (no vinculante) dice que las visitas no se condicionan al pago.
- Tiempos: imagen 2 (con 2 vueltas de tribunal) de 12:46 a 13:13; reel 2 con motor nuevo y 2 vueltas, de 13:14 a 13:48.

## Lecciones de proceso del 1-ene, corrida de las 12:43 (reel 2, familia, «error que cuesta caro» con pestañas)
- Motor nuevo: reel_pension/ (parche.py sobre reel_papeleta; se agregó la animación «stamp2» y se reasignaron las líneas fijas del WhatsApp y el cierre a L18/L19).
- Diseño (tribunal y vista previa): nada de tarjetas en espera vacías (la liquidación entra con sus 12 meses; el total aparece al decir la cifra, nunca «S/ 0» esperando); la clase .prh ya existía en estilos.css (usar nombres nuevos para clases nuevas); «+ Síguenos» a y ≤ 562 en el cierre para no tapar caras; sellos en el piso entre personajes, no a la altura de las caras.
- Jurídico: la cuenta del art. 566 CPC se ordena con la sentencia aunque haya apelación (no decir «sentencia firme»); el art. 568 da traslado al obligado por 3 días (hábiles por arts. 141 y 147); el 566-A exige liquidación, requerimiento y consentimiento del representante del menor.
- Tiempos: de 12:45 a 13:18 con motor adaptado, investigación, 2 auditorías, una vuelta de tribunal y un solo render completo (+ tramos corregidos).
