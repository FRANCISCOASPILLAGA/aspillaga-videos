# Cola de «La Pizarra del Hincha» (temas y tipos)

Copia viva en el repositorio: `pizarra/pizarra_cola.md`. Cada corrida programada arranca en un contenedor nuevo:
al empezar, copiarla a `/home/claude/sim3d/pizarra_cola.md` y, al terminar, devolverla aquí (ver `pizarra/herramientas/LEEME.md`).

Tipos (rotar; nunca el mismo dos veces seguidas; anotar el tema ANTES de producir):
- a) Táctica 3D, serie «Jugada NN» (regate, defensa 1 vs 1, presión, desmarque, pared, centro, tiro, marca en córner, salida desde el arco…)
- b) Actualidad del día verificada (Liga 1, Selección peruana, Libertadores/Sudamericana, fichajes confirmados, grandes ligas), con fecha completa y fuente seria
- c) Jugada o gol famoso reconstruido en la pizarra 3D (jugadores genéricos, sin caras)
- d) Reglas del fútbol según las Reglas de Juego vigentes de la IFAB (serie «Regla NN»)
- e) Historia y datos (récords, mundiales, cifras con fuente)

## Publicados y programados (hora de Lima)
| N.º | Publicación | Tipo | Tema | ID de Buffer | Archivo |
|---|---|---|---|---|---|
| 01 | martes 29 de diciembre de 2026, 08:18 | a | Jugada 01: no regatees recto al defensa (1 vs 1 en ataque) | 6b33b3018c7ad6599fc175ab | pizarra/regate_recto_v11.mp4 |
| 02 | martes 29 de diciembre de 2026, 14:44 (estaba programado para el miércoles 30 a las 12:10; salió antes con «compartir ahora») | a | Jugada 02: defender el 1 vs 1 sin tirarte | 6b33cb09929979eff749cb66 | pizarra/defender_1vs1_v2.mp4 |
| 03 | martes 29 de diciembre de 2026, 15:45 (programado; 60 min después de la 02) | d | Regla 01: el fuera de juego (Reglas 11 y 13 de la IFAB 2026/27): 4 claves + 3 jugadas sin offside | 6b34158283506ddadde832ed | pizarra/regla01_fuera_de_juego.mp4 · https://raw.githubusercontent.com/FRANCISCOASPILLAGA/aspillaga-videos/81d17e7db72a19b0245354a8cfc15b48f68b5792/pizarra/regla01_fuera_de_juego.mp4 |
| 04 | martes 29 de diciembre de 2026 — EN PRODUCCIÓN (corrida de la 1:47 p. m.; se programará ≥ 60 min después de la 03, no antes de las 16:45) | c | Gesta: Cienciano campeón de la Copa Sudamericana 2003 (ida 3–3 en Buenos Aires; vuelta 1–0 en Arequipa con 9 hombres; tiro libre de Carlos Lugo) — réplica del tema más viral de «Ritmo de Fútbol» (272 mil vistas) | — | pizarra/cienciano_2003_sudamericana.mp4 |
| — | martes 29 de diciembre de 2026, 15:46 (otra sesión) | imagen · b | ¿Desplante de CR7 a Vitinha o gesto de amistad? (Globe Soccer, Dubái, lunes 28-dic-2026; fuente: Goal) | 6b341c07816c717eb74ce73f | pizarra/pz_cr7_vitinha.jpg |
| — | martes 29 de diciembre de 2026, 15:47 (otra sesión; serie del jugador peruano) | imagen · homenaje | Paolo Guerrero, leyenda (fuentes: Soccerway, ESPN, Caretas) | 6b341c42f825697b226d9618 | pizarra/pz_paolo.jpg |
| 05 | martes 29 de diciembre de 2026, 15:55 (corrida de las 3:47 p. m., shareNow) | imagen · a | Jugada 03: la pared («uno-dos») en 3 pasos — pizarra 2D 1080×1350 (+ 3:4 para TikTok) | 6b341e46f825697b226e7ebb | pizarra/pz_pared.jpg · pizarra/pz_pared_tiktok.jpg · https://www.facebook.com/1472664898362041/posts/1474533821508482 |
| 06 | martes 29 de diciembre de 2026, 16:23 (corrida de las 3:47 p. m., shareNow, 28 min después de la imagen) | video · e/d (historia y datos) | Los 5 Mundiales del Perú: el primer expulsado de la historia fue peruano (Plácido Galindo, 1930) … Cubillas, 10 goles — molde infografía 2D, 90 s, voz em_alex | 6b3424dc929979eff7734af9 | pizarra/mundiales_peru.mp4 · https://raw.githubusercontent.com/FRANCISCOASPILLAGA/aspillaga-videos/136f4f33f5c139c2c61fe92473947f6a7639d7c0/pizarra/mundiales_peru.mp4 · https://facebook.com/356892331671246_1474549518173579 |

## Siguientes (último video: e/d «Los 5 Mundiales del Perú», 16:23; última imagen: a «La pared», 15:55 · orden sugerido: b → a → d → c)
- b) Actualidad del día: revisar Liga 1 2027 (fichajes confirmados por los clubes), Selección peruana, sorteos de Conmebol, Premier League de la semana. Solo hechos confirmados, con fecha completa y fuente.
- c) Ideas: el gol de Maradona a Inglaterra (Mundial de México, domingo 22 de junio de 1986) en la pizarra; el gol de Cubillas a Escocia en Argentina 1978 (verificar fecha y jugada).
- e) HECHO (06): los Mundiales que jugó el Perú. Ideas nuevas: las Copas América del Perú (1939 y 1975), con fecha y fuente.
- a) Jugada 03 la pared: HECHA como imagen (05); falta su video animado. Jugada 04: presión tras pérdida; Jugada 05: desmarque de ruptura.
- d) Regla 02: la mano (Regla 12); Regla 03: la ley de la ventaja; Regla 04: cuándo interviene el VAR.

## Notas de producción
- Motor y plantilla en `pizarra/herramientas/` (copiar a /home/claude/sim3d al empezar; ver LEEME.md). La carpeta pz09 es la plantilla más reciente (Regla 01).
- Lecciones del tribunal (29-dic-2026, Regla 01): en el formato vertical caben ±12° a los lados de la cámara: encuadrar al que tiene el balón y a su marca en esa franja; etiquetas con altura mínima por escena (lbMinY) para no chocar con títulos; rótulos de jugadores que no tapen a otro jugador (usar dx o anclar a los pies con y 0.01); subtítulos de 820 px por sentido; la línea de fuera de juego se fija donde estaba al momento del pase o del remate; la marca «del Hincha» al cierre va con voz limpia (sin música encima) y fonética «ðel ˈintʃaː»; cada plano de cámara termina dentro de su escena.

## PRIORIDAD (referencias de Francisco)
- Corrida de las 3:47 p. m. del martes 29-dic-2026: esta copia del repositorio no tenía secciones «PRIORIDAD» ni el registro de variedad (vivían en el /home/claude/sim3d de otra sesión, que no se subió). Quien tenga las referencias de Francisco (p. ej., los enlaces de Instagram por revisar) debe copiarlas aquí y hacer push, para que las corridas siguientes las vean.

## VARIEDAD OBLIGATORIA / Registro de variedad (regla del martes 29-dic-2026, 14:55)
Nunca repetir el par de colores de las 3 últimas piezas; cambiar el tipo de gancho y la toma inicial respecto de la pieza anterior.
| Hora (Lima) | Pieza | Colores (camisetas / fondo) | Cancha | Gancho | Toma inicial |
|---|---|---|---|---|---|
| 15:45 | Video Regla 01 (fuera de juego) | naranja vs. amarillo | rayada, 3D | explicación («así se cobra…») | 3D (no anotada) |
| 15:46 | Imagen CR7–Vitinha (otra sesión) | trajes negros / fondo morado | sin cancha (escenario) | pregunta | frontal |
| 15:47 | Imagen Paolo Guerrero (otra sesión) | blanco con franja roja / fondo rojo oscuro | sin cancha | homenaje/dato | de espaldas |
| 15:55 | Imagen 05 «La pared» | celeste vs. granate (arquero morado) | de noche, con rayas | «¿Sabías que…?» | cenital |
| 16:23 | Video 06 «Los 5 Mundiales del Perú» | siluetas doradas vs. árbitro gris claro; fondo azul noche con un color por época (sepia, naranja, celeste, menta, magenta) | franja de césped de día al pie | dato sorpresa | primer plano del balón de tiento que se aleja |
Para la próxima pieza: no usar celeste/granate, dorado/gris ni blanco-rojo; gancho distinto de «dato sorpresa» (p. ej., error que cuesta caro, reto, cuenta regresiva); toma inicial distinta (a ras de césped, detrás del arco, tribuna o dron que baja).

## Notas de la corrida de las 3:47 p. m. (martes 29-dic-2026)
- Molde rápido 2D listo en el repositorio: `pizarra/herramientas/pz2d/` (imagen de pizarra: `pz2d.py` + `img_pared.py`) y `pizarra/herramientas/pz10/` (video infografía: `prep.py` → `render.py parte 0 2` y `parte 1 2` en paralelo → `mezcla.py` → concat; 2700 cuadros en ≈ 45 s con 2 procesos). Voz con `voces.py pz10 0.97`; dicción con `auditar_diccion.py` (requiere el modelo Whisper de LEEME).
- Tribunal reducido del video 06: jurados 1 y 9 «corregir» (7/10: titular y sello antes de 2 s; balón encima del sello; árbitro negro sin contraste sobre sepia; marcador pegado a las siluetas; subtítulos y línea de tiempo en la zona de textos de Reels; rótulos chicos; final quieto) → todo corregido antes de publicar. Jurado 12 «publicar» (9/10). Jurado 5 + contraauditor: los 9 datos correctos (RSSSF, FIFA, Wikipedia, La República). Jurado 10 (Whisper): 3 avisos falsos («4-2» escrito con guion, «Kubillas»); −14,8 LUFS.
