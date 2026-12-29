# Motor B de La Pizarra del Hincha (escena 3D en un solo HTML) — usado en la pieza 04 (Cienciano 2003)

Hecho el martes 29 de diciembre de 2026 en la corrida de la 1:47 p. m. (antes de que el motor principal, `../motor.js`, estuviera en el repositorio).
El motor principal de la página es el de `pizarra/herramientas/` (ver su LEEME). Este motor B queda como alternativa: un solo HTML con
muñecos articulados de cuerpo redondeado, tribunas, volcán, confeti, tiza 3D y capas 2D (portada, marcador, contador de jugadores, karaoke).
Aquí la carpeta de la pieza se llama `pz9` (no confundir con `pz09` del motor principal, que es la Regla 01).

## Restaurar en un contenedor nuevo
```bash
mkdir -p /home/claude/sim3d && cp -r /home/claude/aspillaga-videos/pizarra/herramientas/motor_b/* /home/claude/sim3d/
cp /root/.claude/skills/synced/*/video-3d-cinematico/motor/web/lib/three.module.js /home/claude/sim3d/web/
pip install --break-system-packages -q kokoro-onnx soundfile
mkdir -p /home/claude/tts && cd /home/claude/tts && \
  curl -sSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx && \
  curl -sSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

## Piezas
- `web/jugada_pz9.html`: escena 3D (three.js r170): cancha 105×68 con tribunas, torres de luz y vallas propias; muñecos
  estilizados articulados (correr, patear, saltar en barrera, atajar, celebrar, mostrar tarjeta); balón con estela; tiza 3D
  (flechas y líneas punteadas); capas 2D (portada, «Guarda este video», tarjetas, marcador, contador de jugadores,
  subtítulos karaoke, fuentes, placa final). `window.setup(tl)` y `window.renderAt(t)` devuelven el cuadro en JPEG.
- `cap.py`: captura con Playwright (Chromium + SwiftShader). Modo `frames` (cuadros sueltos para revisar) y `video` (tramo a MP4).
- `render_chunks.sh carpeta pagina.html`: renderiza por tramos de 10 s (solo rehace los tramos borrados) y los une.
- `voces.py carpeta velocidad`: voz em_alex (Kokoro, fonemas es-419) por oración + tiempos por palabra (`voz/tiempos.json`).
- `pzNN/tl.py`: arma la línea de tiempo (`tl.json`) y la pista de voz; `pzNN/audio.py`: música y efectos propios + mezcla (−14 LUFS).
- `hoja.py`: hoja de contacto de cuadros para revisar.

## Para una pieza nueva
1. Copiar `pz9` como `pzNN` y escribir `guion.json` (campo `v` = lo que se lee, con números en palabras; `s` = subtítulo).
2. `python3 voces.py /home/claude/sim3d/pzNN 1.0` → `python3 pzNN/tl.py` (ajustar la ruta dentro).
3. Copiar `web/jugada_pz9.html` como `web/jugada_pzNN.html` y reescribir los planos (`setup` y `scene`) y las capas (`overlays`).
4. Revisar cuadros con `cap.py ... frames` + `hoja.py`; luego `render_chunks.sh` y `audio.py`; unir con ffmpeg.
5. Regla de dirección: antes y después del render, revisar hacia qué arco va cada jugador con balón.

## Dicción
- Auditar con `../auditar_diccion.py` (Whisper small de sherpa-onnx). Lecciones del 29-dic-2026: «Viernes» al inicio de frase sale como «Piernes» (usar «El viernes…»); «la ida» tras pausa sale «baída» (fonema «lˈa ˈiða»); «¡Gol!» suelto sale «Gole» (fonema «ɡˈoːl!»); «va hombro» sale «vasombro» (escribir «va, hombro»). `pz9/arreglo_diccion.py` rehace frases sin mover la línea de tiempo.
