from datetime import datetime
from flask import Flask
import re

app = Flask(__name__)

GREETINGS = (
    'Хорошего понедельника',
    'Приятного вторника',
    'Хорошей среды',
    'Хорошего четверга',
    'Хорошей пятницы',
    'Доброй субботы',
    'Хорошего воскресенья'
)

DAY_PATTERNS = {
    0: r'понедельника',
    1: r'вторника',
    2: r'среды',
    3: r'четверга',
    4: r'пятницы',
    5: r'субботы',
    6: r'воскресенья'
}

NOMINATIVE_DAYS = [
    'понедельник',
    'вторник',
    'среда',
    'четверг',
    'пятница',
    'суббота',
    'воскресенье'
]


def extract_weekday_from_username(name: str, weekday: int) -> str | None:
    pattern = DAY_PATTERNS[weekday]
    if re.search(pattern, name, re.IGNORECASE):
        return NOMINATIVE_DAYS[weekday]
    return None


@app.route('/hello-world/<name>')
def hello_world(name: str) -> str:
    weekday: int = datetime.today().weekday()
    today_day = NOMINATIVE_DAYS[weekday]

    day_from_username = extract_weekday_from_username(name, weekday)

    if day_from_username:
        return f'Привет, {name}! Сегодня {today_day} как и у тебя!'
    else:
        return f'Привет, {name}! Сегодня {today_day}!'


if __name__ == '__main__':
    app.run(debug=True)
