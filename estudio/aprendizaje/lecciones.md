# Lecciones del Estudio (se actualizan con números; nada de suposiciones)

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
