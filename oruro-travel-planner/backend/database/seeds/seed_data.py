"""
Datos iniciales / demo para Oruro Travel Planner.

IMPORTANTE: Todos los lugares aquí están marcados con is_demo_data=True.
Los datos generales (nombre, ubicación aproximada) corresponden a lugares
reales y conocidos de Oruro, Bolivia, pero horarios, precios y descripciones
son APROXIMADOS con fines de demostración: deben verificarse y actualizarse
con información oficial antes de usar en producción.

Ejecutar con: python database/seeds/seed_data.py
(requiere que las migraciones ya se hayan aplicado con `flask db upgrade`)
"""
import os
import sys
from datetime import time, datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app import create_app
from app.infrastructure.db.database import db
from app.infrastructure.db.models.place_model import CategoryModel, PlaceModel, EventModel
from app.infrastructure.db.models.user_model import RoleModel

CATEGORIES = [
    {"name": "Cultura", "slug": "cultura", "icon": "museum"},
    {"name": "Historia", "slug": "historia", "icon": "account_balance"},
    {"name": "Naturaleza", "slug": "naturaleza", "icon": "park"},
    {"name": "Gastronomía", "slug": "gastronomia", "icon": "restaurant"},
    {"name": "Carnaval", "slug": "carnaval", "icon": "celebration"},
    {"name": "Compras", "slug": "compras", "icon": "shopping_bag"},
    {"name": "Mirador", "slug": "mirador", "icon": "visibility"},
    {"name": "Religioso", "slug": "religioso", "icon": "church"},
]

# lat/lng aproximados (centro de Oruro ~ -17.9833, -67.15)
PLACES = [
    dict(
        name="Plaza 10 de Febrero",
        description="Plaza principal de Oruro, corazón cívico de la ciudad, rodeada de "
        "edificios históricos como la Catedral y el Concejo Municipal.",
        latitude=-17.9833, longitude=-67.1500, address="Centro, Oruro",
        average_visit_minutes=45, price_bob=0, opening_time=time(0, 0), closing_time=time(23, 59),
        rating_avg=4.5, rating_count=120, category_slugs=["cultura", "historia"],
    ),
    dict(
        name="Santuario del Socavón",
        description="Basílica y museo dedicados a la Virgen del Socavón, patrona del "
        "Carnaval de Oruro, Patrimonio Oral e Inmaterial de la Humanidad.",
        latitude=-17.9764, longitude=-67.1531, address="Cerro Pie de Gallo, Oruro",
        average_visit_minutes=60, price_bob=10, opening_time=time(9, 0), closing_time=time(18, 0),
        rating_avg=4.8, rating_count=210, category_slugs=["religioso", "carnaval", "cultura"],
    ),
    dict(
        name="Museo Antropológico Eduardo López Rivas",
        description="Museo con piezas arqueológicas de culturas andinas previas al "
        "Imperio Inca, ubicado en el Cerro de Santa Bárbara.",
        latitude=-17.9860, longitude=-67.1420, address="Cerro Santa Bárbara, Oruro",
        average_visit_minutes=90, price_bob=15, opening_time=time(9, 0), closing_time=time(17, 0),
        rating_avg=4.3, rating_count=64, category_slugs=["cultura", "historia"],
    ),
    dict(
        name="Faro de Conchupata / Mirador",
        description="Mirador panorámico con vista a la ciudad de Oruro, ideal para el "
        "atardecer.",
        latitude=-17.9700, longitude=-67.1450, address="Zona Conchupata, Oruro",
        average_visit_minutes=40, price_bob=0, opening_time=time(8, 0), closing_time=time(19, 0),
        rating_avg=4.2, rating_count=38, category_slugs=["mirador", "naturaleza"],
    ),
    dict(
        name="Mercado Campero",
        description="Mercado tradicional con gastronomía local: charquekan, rostro "
        "asado y platos típicos orureños.",
        latitude=-17.9820, longitude=-67.1490, address="Calle Junín, Oruro",
        average_visit_minutes=60, price_bob=25, opening_time=time(7, 0), closing_time=time(20, 0),
        rating_avg=4.4, rating_count=95, category_slugs=["gastronomia", "compras"],
    ),
    dict(
        name="Lago Uru Uru",
        description="Humedal y lago cercano a Oruro con avistamiento de aves y el "
        "conocido 'Puente de las Américas' flotante hecho de botellas PET.",
        latitude=-18.0270, longitude=-67.1330, address="Sur de Oruro",
        average_visit_minutes=120, price_bob=0, opening_time=time(7, 0), closing_time=time(18, 0),
        rating_avg=4.6, rating_count=77, category_slugs=["naturaleza"],
    ),
    dict(
        name="Zona Franca Comercial e industrial - Feria 16 de Julio",
        description="Feria comercial popular con artesanías, textiles y productos "
        "regionales, tradicionalmente los días jueves y domingo.",
        latitude=-17.9790, longitude=-67.1550, address="Zona Norte, Oruro",
        average_visit_minutes=90, price_bob=0, opening_time=time(8, 0), closing_time=time(17, 0),
        rating_avg=4.0, rating_count=42, category_slugs=["compras"],
    ),
    dict(
        name="Casa de la Cultura Simón Iturri Patiño",
        description="Centro cultural con exposiciones de arte, historia local y "
        "eventos culturales periódicos.",
        latitude=-17.9845, longitude=-67.1512, address="Calle Soria Galvarro, Oruro",
        average_visit_minutes=60, price_bob=5, opening_time=time(9, 0), closing_time=time(18, 0),
        rating_avg=4.1, rating_count=29, category_slugs=["cultura"],
    ),
]


def run_seeds():
    app = create_app()
    with app.app_context():
        print("Creando roles...")
        for role_name in ["traveler", "admin"]:
            if not RoleModel.query.filter_by(name=role_name).first():
                db.session.add(RoleModel(name=role_name, description=f"Rol {role_name}"))
        db.session.commit()

        print("Creando categorías...")
        category_by_slug = {}
        for cat in CATEGORIES:
            existing = CategoryModel.query.filter_by(slug=cat["slug"]).first()
            if not existing:
                existing = CategoryModel(name=cat["name"], slug=cat["slug"], icon=cat["icon"])
                db.session.add(existing)
                db.session.flush()
            category_by_slug[cat["slug"]] = existing
        db.session.commit()

        print("Creando lugares demo de Oruro...")
        for p in PLACES:
            if PlaceModel.query.filter_by(name=p["name"]).first():
                continue
            place = PlaceModel(
                name=p["name"],
                description=p["description"],
                latitude=p["latitude"],
                longitude=p["longitude"],
                address=p["address"],
                average_visit_minutes=p["average_visit_minutes"],
                price_bob=p["price_bob"],
                opening_time=p["opening_time"],
                closing_time=p["closing_time"],
                rating_avg=p["rating_avg"],
                rating_count=p["rating_count"],
                is_demo_data=True,
            )
            place.categories = [category_by_slug[s] for s in p["category_slugs"]]
            db.session.add(place)
        db.session.commit()

        print("Creando evento demo (Carnaval de Oruro)...")
        socavon = PlaceModel.query.filter_by(name="Santuario del Socavón").first()
        if not EventModel.query.filter_by(name="Entrada del Carnaval de Oruro (demo)").first():
            db.session.add(
                EventModel(
                    name="Entrada del Carnaval de Oruro (demo)",
                    description="Fecha de ejemplo/demo. Verificar fecha oficial cada año, "
                    "ya que el Carnaval de Oruro sigue el calendario móvil de Cuaresma.",
                    place_id=socavon.id if socavon else None,
                    start_datetime=datetime.utcnow() + timedelta(days=90),
                    is_demo_data=True,
                )
            )
        db.session.commit()

        print(f"Listo. Categorías: {CategoryModel.query.count()}, "
              f"Lugares: {PlaceModel.query.count()}, Eventos: {EventModel.query.count()}")


if __name__ == "__main__":
    run_seeds()
