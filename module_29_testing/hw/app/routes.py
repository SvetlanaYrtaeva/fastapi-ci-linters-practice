from flask import Blueprint, request, jsonify
from app.models import db, Client, Parking, ClientParking
from datetime import datetime

api_bp = Blueprint('api', __name__)


@api_bp.route('/clients', methods=['GET'])
def get_clients():
    clients = Client.query.all()
    return jsonify([client.to_dict() for client in clients]), 200


@api_bp.route('/clients/<int:client_id>', methods=['GET'])
def get_client(client_id):
    client = Client.query.get_or_404(client_id)
    return jsonify(client.to_dict()), 200


@api_bp.route('/clients', methods=['POST'])
def create_client():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    client = Client(
        name=data.get('name'),
        surname=data.get('surname'),
        credit_card=data.get('credit_card'),
        car_number=data.get('car_number')
    )
    db.session.add(client)
    db.session.commit()
    return jsonify(client.to_dict()), 201


@api_bp.route('/parkings', methods=['POST'])
def create_parking():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    parking = Parking(
        address=data.get('address'),
        opened=data.get('opened', True),
        count_places=data.get('count_places'),
        count_available_places=data.get('count_available_places', data.get('count_places'))
    )
    db.session.add(parking)
    db.session.commit()
    return jsonify(parking.to_dict()), 201


@api_bp.route('/parkings', methods=['GET'])
def get_parkings():
    parkings = Parking.query.all()
    return jsonify([p.to_dict() for p in parkings]), 200


@api_bp.route('/parkings/<int:parking_id>', methods=['GET'])
def get_parking(parking_id):
    parking = Parking.query.get_or_404(parking_id)
    return jsonify(parking.to_dict()), 200


@api_bp.route('/client_parkings', methods=['POST'])
def client_parking_entry():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    client_id = data.get('client_id')
    parking_id = data.get('parking_id')

    if not client_id or not parking_id:
        return jsonify({'error': 'client_id and parking_id required'}), 400

    client = db.session.get(Client, client_id)
    parking = db.session.get(Parking, parking_id)

    if not client or not parking:
        return jsonify({'error': 'Client or Parking not found'}), 404

    if not parking.opened:
        return jsonify({'error': 'Parking is closed'}), 400

    if parking.count_available_places <= 0:
        return jsonify({'error': 'No available places'}), 400

    existing = ClientParking.query.filter_by(client_id=client_id, parking_id=parking_id).first()
    if existing:
        return jsonify({'error': 'Client already parked'}), 400

    client_parking = ClientParking(
        client_id=client_id,
        parking_id=parking_id,
        time_in=datetime.now()
    )

    parking.count_available_places -= 1
    db.session.add(client_parking)
    db.session.commit()

    return jsonify(client_parking.to_dict()), 201


@api_bp.route('/client_parkings', methods=['DELETE'])
def client_parking_exit():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    client_id = data.get('client_id')
    parking_id = data.get('parking_id')

    if not client_id or not parking_id:
        return jsonify({'error': 'client_id and parking_id required'}), 400

    client_parking = ClientParking.query.filter_by(
        client_id=client_id,
        parking_id=parking_id
    ).first()

    if not client_parking:
        return jsonify({'error': 'No parking record found'}), 404

    client = db.session.get(Client, client_id)
    parking = db.session.get(Parking, parking_id)

    if not client or not parking:
        return jsonify({'error': 'Client or Parking not found'}), 404

    if not client.credit_card:
        return jsonify({'error': 'No credit card attached for payment'}), 400

    client_parking.time_out = datetime.now()
    if client_parking.time_out < client_parking.time_in:
        return jsonify({'error': 'time_out cannot be less than time_in'}), 400

    parking.count_available_places += 1
    db.session.commit()

    return jsonify(client_parking.to_dict()), 200