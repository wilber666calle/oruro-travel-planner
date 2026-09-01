from app import create_app
from app.infrastructure.db.database import db
from app.infrastructure.db.models.place_model import PlaceModel

IMAGE_UPDATES = [
    {
        "name": "Santuario del Socavón",
        "image_url": "https://commons.wikimedia.org/wiki/Special:FilePath/Santuario%20de%20Nuestra%20Se%C3%B1ora%20del%20Socav%C3%B3n%2C%20Oruro.jpg?width=800",
        "attribution": "Parallelepiped09, CC BY-SA 4.0, via Wikimedia Commons",
    },
    {
        "name": "Lago Uru Uru",
        "image_url": "https://commons.wikimedia.org/wiki/Special:FilePath/Lago%20Uru%20Uru%20Chipaya%201.jpg?width=800",
        "attribution": "CC BY 2.0, via Wikimedia Commons",
    },
    {
        "name": "Parque Nacional Sajama",
        "image_url": "https://commons.wikimedia.org/wiki/Special:FilePath/Parque%20Nacional%20Sajama%20-%20Nevado%20Sajama%20-%20Oruro%20-%20Bolivia.jpg?width=800",
        "attribution": "Verificar licencia exacta en Wikimedia Commons antes de publicar",
    },
]


def run():
    updated, missing = 0, 0
    for item in IMAGE_UPDATES:
        place = PlaceModel.query.filter_by(name=item["name"]).first()
        if not place:
            print(f"No encontrado en la BD, se omite: {item['name']}")
            missing += 1
            continue
        place.image_url = item["image_url"]
        updated += 1
        print(f"Actualizado: {item['name']}")
    db.session.commit()
    print(f"\nListo. {updated} actualizados, {missing} no encontrados.")


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        run()
