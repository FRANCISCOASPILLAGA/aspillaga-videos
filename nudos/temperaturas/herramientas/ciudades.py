#!/usr/bin/env python3
"""Ciudades del mapa «Temperaturas en el Perú» (Nudos de la Historia).

Uso:
  python3 ciudades.py AAAA-MM-DD             -> URL de Open-Meteo con las 25 ciudades
  python3 ciudades.py AAAA-MM-DD --grupos 5  -> URLs en grupos de 5 puntos (si hay límite diario)
  python3 ciudades.py --lista                -> lista de ciudades con coordenadas

Las condiciones del cielo del mapa son: sol | solnube | nube | lluvia | tormenta | llovizna.
"""
import sys
import unicodedata
from urllib.parse import urlencode

# Orden del molde (columna izquierda de Tumbes a Ica; derecha de Iquitos a Tacna).
# nombre: (latitud, longitud)  — capitales de departamento y los dos puntos de Lima de SENAMHI.
CIUDADES = {
    "Tumbes": (-3.5669, -80.4515),
    "Cajamarca": (-7.1638, -78.5003),
    "Piura": (-5.1945, -80.6328),
    "Chiclayo": (-6.7714, -79.8409),
    "Trujillo": (-8.1116, -79.0287),
    "Huaraz": (-9.5278, -77.5278),
    "Huánuco": (-9.9306, -76.2422),
    "Cerro de Pasco": (-10.6864, -76.2625),
    "Lima Este": (-12.0260, -76.9200),
    "Lima Oeste y Callao": (-12.0560, -77.1180),
    "Huancayo": (-12.0651, -75.2049),
    "Huancavelica": (-12.7861, -74.9760),
    "Ica": (-14.0678, -75.7286),
    "Iquitos": (-3.7437, -73.2516),
    "Moyobamba": (-6.0346, -76.9717),
    "Chachapoyas": (-6.2317, -77.8690),
    "Pucallpa": (-8.3791, -74.5539),
    "Ayacucho": (-13.1588, -74.2232),
    "Abancay": (-13.6339, -72.8814),
    "Puerto Maldonado": (-12.5933, -69.1891),
    "Cusco": (-13.5320, -71.9675),
    "Puno": (-15.8402, -70.0219),
    "Arequipa": (-16.4090, -71.5375),
    "Moquegua": (-17.1983, -70.9357),
    "Tacna": (-18.0066, -70.2463),
}

# Páginas de SENAMHI que sirvieron (30-dic-2026) cuando el observatorio no se pudo abrir.
PAGINAS_SENAMHI = {
    "Tumbes": "https://www.senamhi.gob.pe/?p=pronostico-detalle&dp=24&localidad=0002",
    "Cajamarca": "https://www.senamhi.gob.pe/?p=pronostico-detalle&dp=06&localidad=0011",
    "Piura": "https://www.senamhi.gob.pe/index.php?dp=piura&p=pronostico-detalle",
    "Chiclayo": "https://www.senamhi.gob.pe/main.php?dp=lambayeque&p=pronostico-detalle",
    "Trujillo": "https://www.senamhi.gob.pe/?p=pronostico-detalle&dp=13&localidad=0005",
    "Huaraz": "https://www.senamhi.gob.pe/main.php?dp=ancash&p=pronostico-detalle",
    "Huánuco": "https://www.senamhi.gob.pe/?p=pronostico-detalle&dp=10&localidad=0014",
    "Cerro de Pasco": "https://www.senamhi.gob.pe/index.php?dp=pasco&p=pronostico-detalle",
    "Lima Este": "https://www.senamhi.gob.pe/?p=pronostico-detalle&dp=15&localidad=0116",
    "Lima Oeste y Callao": "https://www.senamhi.gob.pe/?p=pronostico-detalle&dp=15&localidad=0001",
    "Huancayo": "https://www.senamhi.gob.pe/index.php?p=pronostico-detalle&dp=12&localidad=0028",
    "Huancavelica": "https://www.senamhi.gob.pe/index.php?dp=huancavelica&p=pronostico-detalle",
    "Ica": "https://www.senamhi.gob.pe/?p=pronostico-detalle-turistico&localidad=0029",
    "Iquitos": "https://www.senamhi.gob.pe/?p=pronostico-detalle&dp=16&localidad=0021",
    "Moyobamba": "https://www.senamhi.gob.pe/?p=pronostico-detalle&dp=22&localidad=0059",
    "Chachapoyas": "https://www.senamhi.gob.pe/index.php?dp=amazonas&p=pronostico-detalle",
    "Pucallpa": "https://www.senamhi.gob.pe/?p=pronostico-detalle&dp=25&localidad=0024",
    "Ayacucho": "https://www.senamhi.gob.pe/index.php?dp=ayacucho&p=pronostico-detalle",
    "Abancay": "https://www.senamhi.gob.pe/?p=pronostico-detalle&dp=03&localidad=0031",
    "Puerto Maldonado": "https://www.senamhi.gob.pe/index.php?dp=madre-de-dios&p=pronostico-detalle",
    "Cusco": "https://www.senamhi.gob.pe/index.php?dp=cusco&p=pronostico-detalle",
    "Puno": "https://www.senamhi.gob.pe/index.php?dp=puno&p=pronostico-detalle",
    "Arequipa": "https://www.senamhi.gob.pe/index.php?dp=arequipa&p=pronostico-detalle",
    "Moquegua": "https://www.senamhi.gob.pe/index.php?dp=moquegua&p=pronostico-detalle",
    "Tacna": "(localidad 0010; sin página vigente hallada el 30-dic-2026)",
}

COND_VALIDAS = ("sol", "solnube", "nube", "lluvia", "tormenta", "llovizna")


def _sin_tildes(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def condicion_senamhi(texto):
    """Traduce la descripción del cielo de SENAMHI a una de las 6 condiciones del mapa."""
    t = _sin_tildes(texto)
    if "tormenta" in t or "tronada" in t or "descarga" in t:
        return "tormenta"
    if "llovizna" in t or "lluvia ligera" in t:
        if "lluvia moderada" in t or "lluvia fuerte" in t or "chubasco" in t:
            return "lluvia"
        return "llovizna"
    if "lluvia" in t or "chubasco" in t or "precipitac" in t:
        return "lluvia"
    if "nubes dispersas" in t or "nublado parcial" in t or "brillo solar" in t:
        return "solnube"
    if "nublado" in t or "cubierto" in t or "neblina" in t:
        return "nube"
    if "despejado" in t:
        return "sol"
    return "nube"


def condicion_openmeteo(codigo):
    """Código WMO de Open-Meteo -> condición del mapa."""
    c = int(codigo)
    if c == 0:
        return "sol"
    if c in (1, 2):
        return "solnube"
    if c in (3, 45, 48):
        return "nube"
    if 51 <= c <= 57:
        return "llovizna"
    if 95 <= c <= 99:
        return "tormenta"
    return "lluvia"  # 61-67, 71-77 (nieve en la sierra), 80-86


def url_openmeteo(fecha, nombres=None):
    nombres = nombres or list(CIUDADES)
    lat = ",".join(f"{CIUDADES[n][0]:.4f}" for n in nombres)
    lon = ",".join(f"{CIUDADES[n][1]:.4f}" for n in nombres)
    q = {
        "latitude": lat,
        "longitude": lon,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "America/Lima",
        "start_date": fecha,
        "end_date": fecha,
    }
    return "https://api.open-meteo.com/v1/forecast?" + urlencode(q, safe=",/")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    if argv[0] == "--lista":
        for n, (la, lo) in CIUDADES.items():
            print(f"{n:22s} {la:9.4f} {lo:9.4f}")
        return
    fecha = argv[0]
    nombres = list(CIUDADES)
    if "--grupos" in argv:
        k = int(argv[argv.index("--grupos") + 1])
        for i in range(0, len(nombres), k):
            grupo = nombres[i:i + k]
            print("# " + ", ".join(grupo))
            print(url_openmeteo(fecha, grupo))
    else:
        print("# Orden: " + ", ".join(nombres))
        print(url_openmeteo(fecha, nombres))


if __name__ == "__main__":
    main(sys.argv[1:])
