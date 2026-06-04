import pytest


@pytest.mark.parking
class TestAPI:

    @pytest.mark.parametrize("endpoint", [
        '/clients',
        '/clients/1',
        '/parkings'
    ])
    def test_get_methods_return_200(self, client, endpoint):
        response = client.get(endpoint)
        assert response.status_code == 200

    def test_create_client(self, client):
        response = client.post('/clients', json={
            'name': 'Анна',
            'surname': 'Смирнова',
            'credit_card': '9876543210987654',
            'car_number': 'B456BB'
        })
        assert response.status_code == 201
        result = response.get_json()
        assert result['name'] == 'Анна'
        assert result['surname'] == 'Смирнова'
        assert result['credit_card'] == '9876543210987654'
        assert result['car_number'] == 'B456BB'
        assert 'id' in result

    def test_create_parking(self, client):
        response = client.post('/parkings', json={
            'address': 'пр. Ленина, 50',
            'opened': True,
            'count_places': 20,
            'count_available_places': 20
        })
        assert response.status_code == 201
        result = response.get_json()
        assert result['address'] == 'пр. Ленина, 50'
        assert result['opened'] is True
        assert result['count_places'] == 20
        assert result['count_available_places'] == 20
        assert 'id' in result

    @pytest.mark.parking
    def test_parking_entry(self, client):
        client_resp = client.post("/clients", json={
            "name": "Сергей",
            "surname": "Волков",
            "credit_card": "1111222233334444",
            "car_number": "C789CC"
        })
        client_id = client_resp.get_json()["id"]

        parking_resp = client.post("/parkings", json={
            "address": "ул. Парковая, 10",
            "opened": True,
            "count_places": 5,
            "count_available_places": 5
        })
        parking_id = parking_resp.get_json()["id"]

        response = client.post("/client_parkings", json={
            "client_id": client_id,
            "parking_id": parking_id
        })
        assert response.status_code == 201

        parking_check = client.get(f"/parkings/{parking_id}")
        assert parking_check.get_json()["count_available_places"] == 4

    @pytest.mark.parking
    def test_parking_exit(self, client):
        client_resp = client.post('/clients', json={
            'name': 'Елена',
            'surname': 'Новикова',
            'credit_card': '5555666677778888',
            'car_number': 'D012DD'
        })
        client_id = client_resp.get_json()['id']

        parking_resp = client.post('/parkings', json={
            'address': 'ул. Выездная, 20',
            'opened': True,
            'count_places': 3,
            'count_available_places': 3
        })
        parking_id = parking_resp.get_json()['id']

        entry_resp = client.post('/client_parkings', json={
            'client_id': client_id,
            'parking_id': parking_id
        })
        assert entry_resp.status_code == 201

        response = client.delete('/client_parkings', json={
            'client_id': client_id,
            'parking_id': parking_id
        })
        assert response.status_code == 200

        parking_check = client.get(f"/parkings/{parking_id}")
        assert parking_check.get_json()["count_available_places"] == 3

    def test_parking_closed(self, client):
        parking_response = client.post('/parkings', json={
            'address': 'ул. Закрытая, 1',
            'opened': False,
            'count_places': 5,
            'count_available_places': 5
        })
        parking_id = parking_response.get_json()['id']

        response = client.post('/client_parkings', json={
            'client_id': 1,
            'parking_id': parking_id
        })
        assert response.status_code == 400
        assert 'closed' in response.get_json()['error'].lower()

    def test_no_credit_card(self, client):
        client_resp = client.post('/clients', json={
            'name': 'Олег',
            'surname': 'Морозов',
            'credit_card': None,
            'car_number': 'E345EE'
        })
        client_id = client_resp.get_json()['id']

        parking_resp = client.post('/parkings', json={
            'address': 'ул. Оплата, 5',
            'opened': True,
            'count_places': 2,
            'count_available_places': 2
        })
        parking_id = parking_resp.get_json()['id']

        entry_resp = client.post('/client_parkings', json={
            'client_id': client_id,
            'parking_id': parking_id
        })
        assert entry_resp.status_code == 201

        response = client.delete('/client_parkings', json={
            'client_id': client_id,
            'parking_id': parking_id
        })
        assert response.status_code == 400
        assert 'credit card' in response.get_json()['error'].lower()