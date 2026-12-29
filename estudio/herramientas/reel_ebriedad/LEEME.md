# Reel «Este brindis de Año Nuevo le costó S/ 2 750» (martes 29-dic-2026, penal)
Molde «error que cuesta caro» con el motor de reel_central (HTML + seek(t) + Playwright, 30 fps, 90 s).
Escenas nuevas (assets_ebriedad.py): Martín (suéter rojo; pose de brindis con copa a la altura de la cara), esposa e hijo,
policía de tránsito sin logos, autos (el de Martín, taxi y patrullero con luces que parpadean), sala de noche con fuegos,
calle de noche, conos, llaves; set del Estudio sin escritorio ni planta (la pantalla no tapa objetos).
Infografías: medidor del dosaje (relleno con «wipe»), filas de costos que suben al llegar la siguiente, penas en dos tarjetas,
diagrama del principio de oportunidad en 2 × 2 (la primera fila entra centrada y sube).
Uso (con img/ y voz/ en esta carpeta):
  python3 assets_ebriedad.py img
  python3 ../voz.py . 1.0          (luego revisar con ../auditar_diccion.py . y por línea en la mezcla final)
  python3 build.py audio && python3 build.py frames 4 && python3 portada.py
  (portada en los 12 primeros cuadros y ffmpeg como en herramientas/LEEME.md)
Lecciones del tribunal (29-dic): sellos grandes y ladeados hacia arriba (rot −4°); nada de mitades vacías más de 2 s;
el whoosh del corte debe terminar antes de la voz (W_ = 0,32); subtítulo de cifras largas hasta que termine de decirse;
fechas completas también en la pregunta al espectador; «puedes evitar», nunca «evitas»; advertir que negarse al dosaje es delito.
Lecciones de la verificación final (29-dic, v4–v5): lo que viene se muestra como huecos grises numerados que se llenan al decirlo (nunca medio panel vacío); cada subtítulo entra cuando la voz empieza su frase (ajuste automático a la pausa más cercana, ±0,6 s); si una línea dice cifras dígito por dígito, fijar a mano dónde entra el fragmento siguiente (FIJO en build.py); las pausas añadidas van entre palabras, nunca dentro de una cifra («Dosaje | cero coma ocho»); con zoom de cámara, medir el aire también al final del acercamiento.
