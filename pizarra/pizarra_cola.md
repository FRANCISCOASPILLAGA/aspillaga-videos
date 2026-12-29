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

## Siguientes (último tipo: c, la 04 en producción · orden sugerido: b → e → a → d → c)
- b) Actualidad del día: revisar Liga 1 2027 (fichajes confirmados por los clubes), Selección peruana, sorteos de Conmebol, Premier League de la semana. Solo hechos confirmados, con fecha completa y fuente.
- c) Ideas: el gol de Maradona a Inglaterra (Mundial de México, domingo 22 de junio de 1986) en la pizarra; el gol de Cubillas a Escocia en Argentina 1978 (verificar fecha y jugada).
- e) Ideas: los Mundiales que jugó el Perú (1930, 1970, 1978, 1982, 2018), con resultados y fuente.
- a) Jugada 03: presión tras pérdida (los 5 segundos); Jugada 04: desmarque de ruptura; Jugada 05: la pared.
- d) Regla 02: la mano (Regla 12); Regla 03: la ley de la ventaja; Regla 04: cuándo interviene el VAR.

## Notas de producción
- Motor y plantilla en `pizarra/herramientas/` (copiar a /home/claude/sim3d al empezar; ver LEEME.md). La carpeta pz09 es la plantilla más reciente (Regla 01).
- Lecciones del tribunal (29-dic-2026, Regla 01): en el formato vertical caben ±12° a los lados de la cámara: encuadrar al que tiene el balón y a su marca en esa franja; etiquetas con altura mínima por escena (lbMinY) para no chocar con títulos; rótulos de jugadores que no tapen a otro jugador (usar dx o anclar a los pies con y 0.01); subtítulos de 820 px por sentido; la línea de fuera de juego se fija donde estaba al momento del pase o del remate; la marca «del Hincha» al cierre va con voz limpia (sin música encima) y fonética «ðel ˈintʃaː»; cada plano de cámara termina dentro de su escena.
