import pytest
from datetime import datetime

from app import create_app
from app.models import db, Client, Parking, ClientParking


@pytest.fixture(scope="function")
def app():
    app = create_app()
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
    )

    with app.app_context():
        db.create_all()

        client_obj = Client(
            name="Иван",
            surname="Петров",
            credit_card="1111222233334444",
            car_number="A123AA",
        )
        parking_obj = Parking(
            address="ул. Тестовая, 1",
            opened=True,
            count_places=10,
            count_available_places=10,
        )

        db.session.add_all([client_obj, parking_obj])
        db.session.commit()

        log_obj = ClientParking(
            client_id=client_obj.id,
            parking_id=parking_obj.id,
            time_in=datetime(2026, 1, 1, 10, 0, 0),
            time_out=datetime(2026, 1, 1, 12, 0, 0),
        )
        db.session.add(log_obj)
        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture(scope="function")
def client(app):
    return app.test_client()


@pytest.fixture(scope="function")
def db_session(app):
    with app.app_context():
        yield db