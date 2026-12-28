# Herramientas del Estudio (para las corridas automáticas en contenedores nuevos)

Cada corrida de la tarea programada empieza en un contenedor nuevo: lo único que persiste es este repositorio.
Estado del día: `estudio/estado/estado.txt`. Métricas y lecciones: `estudio/aprendizaje/`.

## Preparar el entorno (≈2 min)
```
pip install --break-system-packages -q kokoro-onnx soundfile sherpa-onnx num2words
mkdir -p /home/claude/comun/modelos /home/claude/asr
curl -sSL -o /home/claude/comun/modelos/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -sSL -o /home/claude/comun/modelos/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
curl -sSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2 | tar xj -C /home/claude/asr
```
Poppins, Inter y Lora ya vienen instaladas. Las caricaturas oficiales están en la skill `videos-estudio-aspillaga` (assets/caricaturas).

## Piezas
- `voz.py <carpeta> 1.0 [ids]`: voz em_alex es-419 por fonemas desde `guion.json`; `auditar_diccion.py <carpeta>`: Whisper palabra por palabra («a Spíyaga» = Aspíllaga, cifras = falsas alarmas).
- `personajes.py <img> 900`: mamá, niño, abuela, juez, funcionario y las 3 caricaturas oficiales con contorno crema. `fondos.py <img>`: aeropuerto (día, noche, amanecer), casa, despacho del Estudio, terminal de buses, juzgado.
- `reel_plantilla/build.py`: motor del reel (HTML + seek(t) + Playwright, 30 fps, 90 s): `audio`, `html`, `preview t1,t2`, `frames`. Luego: copiar la portada en los 12 primeros cuadros y codificar:
  `ffmpeg -framerate 30 -i frames/%05d.jpg -i mezcla.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -aac_pns 0 -aac_is 0 -movflags +faststart reel.mp4`
- `reel_plantilla/portada.py`, `imagen2.py` (diferencias 4:5) e `imagen2_tiktok.py` (3:4 compuesta para TikTok).
- `logo_2x.png`: logo real del Estudio (recorte limpio del cierre de los videos).
