"""
Geocodifica los lugares turísticos de Oruro usando Nominatim (OpenStreetMap)
y genera un archivo JSON con name/lat/lng listo para insertar en la tabla `places`.
"""
import json
import time
import requests

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
HEADERS = {"User-Agent": "OruroTravelPlanner/1.0 (contacto@ejemplo.com)"}

PLACES = [
    "Parque Nacional Sajama, Bolivia",
    "Salar de Coipasa, Oruro, Bolivia",
    "Lago Uru Uru, Oruro, Bolivia",
    "Lago Poopó, Oruro, Bolivia",
    "Arenales de Cochiraya, Oruro, Bolivia",
    "Arenales de San Pedro, Oruro, Bolivia",
    "Ciudadela de Alcaya, Oruro, Bolivia",
    "Cala Cala, Oruro, Bolivia",
    "Pumiri Ciudad de Piedra, Oruro, Bolivia",
    "Pampa Aullagas, Oruro, Bolivia",
    "Chullpares de Macaya, Oruro, Bolivia",
    "Santa Ana de Chipaya, Oruro, Bolivia",
    "Balneario de Obrajes, Oruro, Bolivia",
    "Termas de Capachos, Oruro, Bolivia",
    "Aguas Termales de Poopó, Bolivia",
    "Santuario de la Virgen del Socavón, Oruro, Bolivia",
    "Monumento a la Virgen del Socavón, Cerro Santa Bárbara, Oruro, Bolivia",
    "Plaza 10 de Febrero, Oruro, Bolivia",
    "Faro de Conchupata, Oruro, Bolivia",
    "Plaza Sebastián Pagador, Oruro, Bolivia",
    "Casco del Minero, Oruro, Bolivia",
    "Museo Ferroviario, Machacamarca, Oruro, Bolivia",
    "Mina San José, Oruro, Bolivia",
    "Museo Simón I. Patiño, Oruro, Bolivia",
]


def geocode(query: str):
    params = {"q": query, "format": "json", "limit": 1}
    resp = requests.get(NOMINATIM_URL, params=params, headers=HEADERS, timeout=10)
    resp.raise_for_status()
    results = resp.json()
    if not results:
        return None
    return {
        "lat": float(results[0]["lat"]),
        "lng": float(results[0]["lon"]),
        "display_name": results[0]["display_name"],
    }


def main():
    output = []
    for query in PLACES:
        print(f"Buscando: {query}")
        result = geocode(query)
        if result is None:
            output.append({
                "name": query,
                "lat": None,
                "lng": None,
                "status": "NECESITA_REVISION_MANUAL",
            })
            print("  -> NO encontrado, requiere revisión manual")
        else:
            output.append({
                "name": query,
                "lat": result["lat"],
                "lng": result["lng"],
                "matched_as": result["display_name"],
                "status": "ok",
            })
            print(f"  -> {result['lat']}, {result['lng']}")
        time.sleep(1.1)

    with open("oruro_places_geocoded.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    manual = [p for p in output if p["status"] != "ok"]
    print(f"\nListo. {len(output) - len(manual)}/{len(output)} geocodificados automáticamente.")
    if manual:
        print(f"{len(manual)} requieren revisión manual:")
        for p in manual:
            print(f"  - {p['name']}")


if __name__ == "__main__":
    main()
