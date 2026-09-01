from app import create_app
from app.infrastructure.db.database import db
from app.infrastructure.db.models.place_model import PlaceModel, CategoryModel

PLACES = [
    {"name": "Parque Nacional Sajama", "lat": -18.1206192, "lng": -68.9326729,
     "address": "Provincia Sajama, Oruro, Bolivia", "category": "naturaleza"},
    {"name": "Salar de Coipasa", "lat": -19.3697373, "lng": -68.1713032,
     "address": "Oruro, Bolivia", "category": "naturaleza"},
    {"name": "Lago Uru Uru", "lat": -18.0981722, "lng": -67.1036228,
     "address": "Oruro, Bolivia", "category": "naturaleza"},
    {"name": "Lago Poopó", "lat": -18.8050248, "lng": -67.102425,
     "address": "Oruro, Bolivia", "category": "naturaleza"},
    {"name": "Cala Cala", "lat": -18.0187413, "lng": -66.9261347,
     "address": "Oruro, Bolivia", "category": "naturaleza"},
    {"name": "Pampa Aullagas", "lat": -19.1962117, "lng": -67.0617615,
     "address": "Oruro, Bolivia", "category": "historia"},
    {"name": "Santa Ana de Chipaya", "lat": -19.0409516, "lng": -68.089709,
     "address": "Oruro, Bolivia", "category": "cultura"},
    {"name": "Balneario de Obrajes", "lat": -17.8263499, "lng": -66.9898215,
     "address": "Oruro, Bolivia", "category": "descanso"},
    {"name": "Aguas Termales de Poopó", "lat": -18.5812494, "lng": -66.9322207,
     "address": "Poopó, Oruro, Bolivia", "category": "descanso"},
    {"name": "Santuario de la Virgen del Socavón", "lat": -17.9675355, "lng": -67.1189962,
     "address": "Oruro, Bolivia", "category": "cultura"},
    {"name": "Plaza 10 de Febrero", "lat": -17.9695681, "lng": -67.1147287,
     "address": "Centro, Oruro, Bolivia", "category": "cultura"},
    {"name": "Faro de Conchupata", "lat": -17.9653457, "lng": -67.1130182,
     "address": "Oruro, Bolivia", "category": "historia"},
    {"name": "Plaza Sebastián Pagador", "lat": -17.9513144, "lng": -67.1108456,
     "address": "Oruro, Bolivia", "category": "cultura"},
    {"name": "Casco del Minero", "lat": -17.9268904, "lng": -67.118509,
     "address": "Oruro, Bolivia", "category": "historia"},
    {"name": "Museo Ferroviario de Machacamarca", "lat": -18.1760065, "lng": -67.0188889,
     "address": "Machacamarca, Oruro, Bolivia", "category": "historia"},
    {"name": "Mina San José", "lat": -17.949694, "lng": -67.1317656,
     "address": "Oruro, Bolivia", "category": "historia"},
]

CATEGORY_ICONS = {
    "naturaleza": "🌿", "historia": "🏛", "cultura": "🎭", "descanso": "🌊",
}


def get_or_create_category(name: str) -> CategoryModel:
    slug = name.lower()
    cat = CategoryModel.query.filter_by(slug=slug).first()
    if cat:
        return cat
    cat = CategoryModel(name=name.capitalize(), slug=slug, icon=CATEGORY_ICONS.get(name, "📍"))
    db.session.add(cat)
    db.session.flush()
    return cat


def run():
    created, skipped = 0, 0
    for p in PLACES:
        if PlaceModel.query.filter_by(name=p["name"]).first():
            print(f"Ya existe, se omite: {p['name']}")
            skipped += 1
            continue

        category = get_or_create_category(p["category"])
        place = PlaceModel(
            name=p["name"],
            description=f"{p['name']}, uno de los atractivos turísticos de Oruro. (Dato demo/seed).",
            latitude=p["lat"],
            longitude=p["lng"],
            address=p["address"],
            average_visit_minutes=90,
            price_bob=0,
            rating_avg=0.0,
            rating_count=0,
            is_demo_data=True,
        )
        place.categories.append(category)
        db.session.add(place)
        created += 1
        print(f"Creado: {p['name']}")

    db.session.commit()
    print(f"\nListo. {created} creados, {skipped} ya existían.")


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        run()
