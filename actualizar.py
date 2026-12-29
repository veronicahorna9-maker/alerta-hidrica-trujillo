import json
import urllib.request
from datetime import datetime, timezone, timedelta

PUNTOS = {
    "san_ildefonso": {"nombre": "Quebrada San Ildefonso", "lat": -8.065, "lon": -78.995},
    "el_leon":       {"nombre": "Quebrada El León",       "lat": -8.030, "lon": -79.055},
    "san_carlos":    {"nombre": "Quebrada San Carlos",    "lat": -8.080, "lon": -78.930},
    "moche_local":   {"nombre": "Río Moche (Quirihuac)",  "lat": -8.085, "lon": -78.880},
    "moche_sierra":  {"nombre": "Cuenca Alta Moche (Otuzco/Salpo)", "lat": -7.903, "lon": -78.563}
}

def consultar_lluvia(lat, lon):
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
        "&hourly=precipitation&past_hours=24&forecast_hours=3&timezone=America/Lima"
    )
    with urllib.request.urlopen(url, timeout=15) as resp:
        data = json.loads(resp.read().decode())
    lluvias = data["hourly"]["precipitation"]
    actual = lluvias[-4] if len(lluvias) >= 4 else 0.0
    acumulado_24h = round(sum(lluvias[:-3]), 1)
    return actual, acumulado_24h

def calcular_nivel(actual, acumulado_24h):
    if actual >= 10.0 or acumulado_24h >= 30.0:
        return "rojo"
    elif actual >= 4.0 or acumulado_24h >= 15.0:
        return "naranja"
    elif actual >= 1.0 or acumulado_24h >= 5.0:
        return "amarillo"
    return "verde"

def main():
    resultados = {}
    for clave, info in PUNTOS.items():
        actual, acum = consultar_lluvia(info["lat"], info["lon"])
        resultados[clave] = {
            "nombre": info["nombre"],
            "lluvia_actual_mm": actual,
            "acumulado_24h_mm": acum,
            "nivel": calcular_nivel(actual, acum)
        }

    prioridad = {"verde": 0, "amarillo": 1, "naranja": 2, "rojo": 3}
    niv_local = resultados["moche_local"]["nivel"]
    niv_sierra = resultados["moche_sierra"]["nivel"]
    nivel_moche = niv_sierra if prioridad[niv_sierra] > prioridad[niv_local] else niv_local

    hora_peru = (datetime.now(timezone.utc) - timedelta(hours=5)).strftime("%Y-%m-%d %H:%M:%S")

    salida = {
        "actualizado_peru": hora_peru,
        "ejes": {
            "san_ildefonso": resultados["san_ildefonso"],
            "el_leon": resultados["el_leon"],
            "san_carlos": resultados["san_carlos"],
            "rio_moche": {
                "nombre": "Río Moche (incluye Cuenca Alta)",
                "lluvia_actual_mm": resultados["moche_local"]["lluvia_actual_mm"],
                "acumulado_24h_mm": resultados["moche_local"]["acumulado_24h_mm"],
                "sierra_acumulado_24h_mm": resultados["moche_sierra"]["acumulado_24h_mm"],
                "nivel": nivel_moche
            }
        }
    }

    with open("estado_trujillo.json", "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
