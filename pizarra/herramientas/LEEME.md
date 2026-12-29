# Motor 3D de «La Pizarra del Hincha» (para las corridas automáticas)

Cada corrida programada arranca en un contenedor nuevo: lo único que persiste es este repositorio.
Al empezar, copiar esta carpeta a /home/claude/sim3d (allí la buscan las instrucciones de la tarea):

```
mkdir -p /home/claude/sim3d && cp -r /home/claude/aspillaga-videos/pizarra/herramientas/* /home/claude/sim3d/
cp /home/claude/aspillaga-videos/pizarra/pizarra_cola.md /home/claude/sim3d/pizarra_cola.md
cd /home/claude/sim3d && npm init -y >/dev/null && npm install three@0.160.0 --silent
pip install --break-system-packages -q kokoro-onnx soundfile sherpa-onnx num2words
mkdir -p /home/claude/comun/modelos /home/claude/asr
curl -sSL -o /home/claude/comun/modelos/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -sSL -o /home/claude/comun/modelos/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
curl -sSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2 | tar xj -C /home/claude/asr
```

## Piezas
- `motor.js`: escena 3D (three.js r160) con cancha rayada, arcos con red, publicidad «LA PIZARRA DEL HINCHA», tribunas con público, árboles y torres de luz; jugadores de bloques (naranja, amarillo, arqueros morado/azul, árbitro negro) con carrera, pase, remate, saque de banda, cabezazo, estirada, guardia y brazo en alto; balón con sombra; efectos 3D: línea de fuera de juego con pared (VAR), anillos, flechas en el piso, resaltado de cabeza/cuerpo/pies/brazos. `seek(t)` deja el cuadro exacto del segundo t (sin estado).
- `jugada.html?v=pzNN`: página que carga `pzNN/tiempos.js`, `motor.js` y `pzNN/escena.js`; estilos de la marca (títulos Anton blanco/amarillo, píldoras, chips C1…, subtítulos, logo SVG propio, iconos de guardar/enviar/bandera).
- `pzNN/escena.js`: la jugada del video (escenas con jugadores, trayectorias en el tiempo, balón, cámara por plano, etiquetas y superposiciones, efectos de sonido). DIRECCIÓN: naranja ataca siempre hacia +x, amarillo hacia −x (regla del 29-dic-2026).
- `pzNN/guion.json` (txt = subtítulo, tts = lo que se pronuncia; «ófsaid» para offside) y `pzNN/config.json` (pausas tras cada línea y palabras en amarillo).
- `voces.py <carpeta> 0.92 [ids]`: voz em_alex es-419 (Kokoro). `auditar_diccion.py <carpeta> [ids]`: Whisper palabra por palabra.
- `build.py <carpeta> tiempos | sfx | audio | preview t1,t2 [ancho] | frames 2 [desde hasta] | video`. Música propia (112 BPM, baja y con ducking), silbato, patadas, whoosh, pop, ding; mezcla a −14/−15 LUFS.
- `hoja.py <carpeta>/prev salida.jpg 8`: hoja de contacto de las vistas previas.

## Flujo (≈ 60–75 min)
1. Elegir tema y tipo en `pizarra_cola.md` (anotarlo antes de producir).
2. Copiar `pz09` como `pzNN`, escribir guion.json y config.json; `voces.py`; `auditar_diccion.py`; `build.py tiempos`.
3. Escribir `escena.js` (un plano y un movimiento de cámara por escena; el que tiene el balón siempre dentro del cuadro y atacando el arco rival).
4. `preview` de 25–30 tiempos y revisar con la hoja de contacto; corregir.
5. `frames 2` (≈ 0,22 s por cuadro con 2 procesos: 2700 cuadros ≈ 10 min), `sfx`, `audio`, `video`.
6. Tribunal reducido (1, 5, 9, 10, 12) + verificador de datos; corregir; publicar en Buffer.
