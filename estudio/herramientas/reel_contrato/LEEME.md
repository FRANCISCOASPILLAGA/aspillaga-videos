# Reel «Por esperar a que pasen las fiestas, Diego ya no pudo reclamar S/ 9 000» (miércoles 30-dic-2026, laboral)
Molde «error que cuesta caro» con el motor de reel_ebriedad (HTML + seek(t) + Playwright, 30 fps, 90 s).
Escenas nuevas (assets_contrato.py): Diego (operario con chaleco naranja), su jefe (dueño serio del carrusel del 29-dic),
almacén con y sin letrero; pila de 8 contratos (huecos que se llenan), meses que pasan (enero→abril), «4 años > 3», reposición o S/ 9 000,
máximos de 3 y 5 años, «No te renovamos» → DESPIDO, calendario de 30 días hábiles y lista de pruebas.
Uso (con img/ y voz/ en esta carpeta):
  python3 assets_contrato.py img
  python3 ../voz.py . 1.0          (luego ../auditar_diccion.py .)
  python3 build.py audio && python3 build.py frames 3 && python3 portada.py
  (portada en los 12 primeros cuadros y ffmpeg como en herramientas/LEEME.md; rerender.py re-renderiza solo tramos)
Lecciones del tribunal (30-dic):
- Subtítulos en frases enteras de 2 s o más (salvo cortes naturales de puntuación); las frases de más de 44 caracteres van a 46 px y nunca en 3 renglones.
- Las escenas de diagrama arrancan con sus huecos numerados desde el primer cuadro (si no, hay un «flash» vacío de 0,2–0,3 s); si los huecos esperan más de 1 s, llenar el centro con un sello que diga lo que dice la voz (p. ej., «DESPIDO»).
- El monto del gancho entra fijo (sin contador con cifras intermedias) cuando la portada ya lo mostró.
- Un globo no puede tapar un letrero del fondo: usar la versión del fondo sin letrero.
- Portada: la pregunta con fecha completa («jueves 31 de diciembre de 2026») si en la imagen aparece otra fecha.
- Pendiente de la plantilla (jurado 9): la barra superior «GUARDA ESTE VIDEO» queda en la zona 0–230 px que tapa la interfaz.
