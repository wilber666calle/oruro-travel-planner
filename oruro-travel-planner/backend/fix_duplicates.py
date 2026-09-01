from app import create_app
from app.infrastructure.db.database import db
from app.infrastructure.db.models.place_model import PlaceModel

DUPLICATE_IDS = [17, 18]  # Santuario de la Virgen del Socavón, Faro de Conchupata


def run():
    for pid in DUPLICATE_IDS:
        place = PlaceModel.query.get(pid)
        if not place:
            print(f"id {pid} no existe, se omite.")
            continue
        print(f"Eliminando duplicado: id {pid} — {place.name}")
        db.session.delete(place)
    db.session.commit()
    print("Listo.")


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        run()
