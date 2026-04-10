from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hotel.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class Room(db.Model):
    __tablename__ = 'room'
    id = db.Column(db.Integer, primary_key=True)
    floor = db.Column(db.Integer, nullable=False)
    guestNum = db.Column(db.Integer, nullable=False)
    beds = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Integer, nullable=False)
    booked = db.Column(db.Boolean, default=False)


with app.app_context():
    db.create_all()

    if Room.query.count() == 0:
        db.session.add_all([
            Room(floor=2, guestNum=1, beds=1, price=2000),
            Room(floor=1, guestNum=2, beds=1, price=2500)
        ])
        db.session.commit()
        print("Тестовые данные добавлены")


@app.route('/room', methods=['GET'])
def get_room():
    guests_num = int(request.args.get('guestsNum', 2))
    available = Room.query.filter_by(booked=False).filter(
        Room.guestNum >= guests_num
    ).all()

    rooms = [
        {
            "roomId": room.id,
            "floor": room.floor,
            "guestNum": room.guestNum,
            "beds": room.beds,
            "price": room.price
        }
        for room in available
    ]
    return jsonify({"rooms": rooms}), 200


@app.route('/add-room', methods=['POST'])
def add_room():
    data = request.get_json()
    new_room = Room(
        floor=data['floor'],
        guestNum=data['guestNum'],
        beds=data['beds'],
        price=data['price']
    )
    db.session.add(new_room)
    db.session.commit()
    return get_room()[0], 200


@app.route('/booking', methods=['POST'])
def booking():
    data = request.get_json()
    room_id = data['roomId']
    room = Room.query.filter_by(id=room_id, booked=False).first()
    if not room:
        return jsonify({"error": "Already booked"}), 409
    room.booked = True
    db.session.commit()
    return '', 200


if __name__ == '__main__':
    print("Сервер готов! Тест: http://127.0.0.1:5000/room?guestsNum=2")
    app.run(debug=True, port=5000)