# Mapa diario «Temperaturas en el Perú» (Nudos de la Historia)

Cada corrida de la tarea diaria arranca en un contenedor nuevo: si `/home/claude/imagenes_dia/temp/` no existe, se crea copiando esta carpeta:

```
mkdir -p /home/claude/imagenes_dia/temp/salidas
cp /home/claude/aspillaga-videos/nudos/temperaturas/herramientas/* /home/claude/imagenes_dia/temp/
```

- `ciudades.py`: las 25 ciudades del molde (coordenadas), la URL de Open-Meteo (`python3 ciudades.py AAAA-MM-DD`, o `--grupos 5`), las páginas de SENAMHI que sirvieron cuando el observatorio no abrió, y la regla que traduce el texto del cielo de SENAMHI a ícono (`condicion_senamhi`).
- `mapa_temp.py`: dibuja la imagen 4:5 (Instagram) y la 3:4 (TikTok; la columna derecha termina en x ≤ 950 y el pie queda sobre y ≈ 1300 para que no lo tapen los botones ni el texto de la app).
  `python3 mapa_temp.py datos_AAAAMMDD.json "salidas/Nudos - Temperaturas AAAA-MM-DD" "Hoy, <día> <n> de <mes> de <año>" "Fuente: SENAMHI · Pronóstico meteorológico"`
  Si faltan ciudades en los datos, no se dibujan y el pie dice cuáles faltan. Escribe también `_layout.json` (posiciones) para revisar cruces y roces.
- `peru_geo.json`: contornos del Perú y países vecinos (Natural Earth 1:10m, dominio público, vía world-atlas).

Datos y fuentes de cada día: `../datos/` (`datos_AAAAMMDD.json`, `fuentes_AAAAMMDD.json` con el texto y la URL de SENAMHI por ciudad, `descripcion_AAAAMMDD.txt`).
