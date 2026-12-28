# Lecciones del Estudio (se actualizan con números; nada de suposiciones)

## Estado de la medición (lunes 28 de diciembre de 2026)
- Hoy no hubo números: Windsor tiene las lecturas pausadas (plan gratis con 8 cuentas conectadas; admite 1) y vidIQ quedó en 0 créditos. La corrida de las 18:43 puede reclamar los créditos diarios de vidIQ después de las 19:00 de Lima (00:00 UTC) y leer `vidiq_instagram_my_post_analytics` y `vidiq_facebook_my_post_analytics` (5 créditos cada una).
- Mientras no haya números, no se cambia ningún horario ni se abandona ningún molde.

## Lecciones de proceso (tribunal y auditorías del 28-dic, reel «viaje de menores»)
- Subtítulos: el nombre del Estudio va en un solo bloque de dos líneas («En el Estudio Jurídico / Aspillaga & Asociados»); un contenedor flex sin salto de línea lo corta por los bordes.
- La bandera dibujada con franjas se aplana si su contenedor usa `align-items:center`: fijar `align-items:stretch` en `.flag`.
- Tarjetas y globos: al menos 24 px de aire sobre las cabezas, contando el zoom de cámara.
- Audio: codificar AAC con `-aac_pns 0 -aac_is 0` y limitador; los efectos de sello generaban picos de +4 dBTP.
- En los cortes largos del Estudio (más de 10 s con el mismo plano), intercalar escenas (aeropuerto, terminal, juzgado) para que no parezca «diapositivas con voz».
- Coherencia de la historia: la hora del vuelo, el cielo (noche/día) y la voz («en una noche») deben coincidir.
- Jurídico: decir «permiso notarial» también para los viajes dentro del Perú (así lo piden las empresas) y no prometer resultados («el juez decidirá según el caso»).
- El tribunal pidió siempre «síguenos» (skill invitar-guardar-compartir-seguir).

## Para el reel 3 (corrida de las 18:43 del lunes 28-dic-2026)
- Materias ya usadas hoy: civil (imagen 1), laboral (reel 1), familia (reel 2 e imagen 2). La rutina «Hoy en el Estudio» (17:10) suele elegir consumidor, constitucional o penal: revisar el historial de Windsor antes de elegir.
- Moldes ya usados hoy: diálogo partido (reel 1) y error que cuesta caro (reel 2). Quedan: caricatura con pantallita y píldoras, tema del día, historieta animada, «Hoy en el Estudio».
- El motor del reel está en estudio/herramientas/reel_plantilla/build.py (cambiar guion.json, CH, escenas y SFX).
