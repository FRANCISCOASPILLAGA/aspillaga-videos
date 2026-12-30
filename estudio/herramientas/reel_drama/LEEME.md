# Molde «drama animado 2D» (réplica de forma de los dramas animados virales) — reel 3 del martes 29-dic-2026
Referencia que mandó Francisco: @dramamexicana, «Le hizo un trato por 10 años para que sea su esposa» (TikTok, 1,9 M de vistas).
Forma replicada: dibujo 2D plano con trazo negro, cabezas redondas, ojos blancos con pupilas grandes, boca que se abre con la voz,
parpadeo; noche de lluvia azul marino y cocina verde oliva con luz de lámpara; voces por personaje (Lucía ef_dora, Rodrigo em_santa)
y narrador em_alex para la ley y el cierre; subtítulos en mayúsculas amarillo/blanco con contorno negro y «pop»; cintas de tiempo
en serif cursiva beige sobre cinta marrón; cortes secos cada 2–4 s; piano y cuerdas; lluvia animada. Pantalla completa 1080 × 1920.
Uso (en esta carpeta):
  python3 drama_svg.py img                 (fondos y caricaturas oficiales)
  python3 voz_drama.py . [ids]             (voces por línea; luego ../auditar_diccion.py . y subir el tono al final de las preguntas de ef_dora con rubberband)
  python3 build.py audio && python3 build.py frames 2 && python3 portada.py
  (portada en los 12 primeros cuadros y ffmpeg como en herramientas/LEEME.md)
Lecciones del tribunal (29-dic):
- No mezclar transform-box/transform-origin en CSS con pivotes translate() en el atributo transform (la boca se escondía y los ojos bajaban al pecho al parpadear). Antes del tribunal, mirar a tamaño real un cuadro con boca abierta y uno de parpadeo.
- La explicación legal no puede ser un plano largo: insertos del drama cada 2–4 s con una franja del requisito arriba.
- Subtítulos de 840 px como máximo (se achican solos), cortados en los cambios de escena; nada importante a x > 940 entre y = 800 y 1750 ni por debajo de y = 1440; etiquetas fijas a y ≥ 236.
- En el cierre, los pies de los 3 abogados por encima de los subtítulos; la bandera nunca dentro de una línea que pueda encogerse.
- Kokoro ef_dora entona las preguntas como afirmaciones: subir 3–5 semitonos la última sílaba con asendcmd + rubberband.
- Plazo del art. 240 CC: 1 año desde la ruptura, de fecha a fecha; no afirmar caducidad ni prescripción (decisión del dirimente).
