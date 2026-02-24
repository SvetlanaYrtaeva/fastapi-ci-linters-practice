import datetime
import random
import os
import re
from flask import Flask

app = Flask(__name__)

CARS = ['Chevrolet', 'Renault', 'Ford', 'Lada']
CATS = ['корниш-рекс', 'русская голубая', 'шотландская вислоухая', 'мейн-кун', 'манчкин']
counter_visits = 0

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BOOK_FILE = os.path.join(BASE_DIR, 'war_and_peace.txt')

def get_book_words():
    try:
        with open(BOOK_FILE, encoding='utf-8') as book:
            text = book.read()
            words = re.findall(r'\b[a-zа-яё]+\b', text.lower())
            return words
    except FileNotFoundError:
        return ['книга', 'не', 'найдена']

book_words = get_book_words()

@app.route('/hello_world', endpoint='hello_world')
def test_function():
    return 'Привет, мир!'

@app.route('/cars', endpoint='cars')
def test_function():
    return ', '.join(CARS)

@app.route('/cats', endpoint='cats')
def test_function():
    return random.choice(CATS)

@app.route('/get_time/now', endpoint='get_time_now')
def test_function():
    current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    return f'Точное время: {current_time}'

@app.route('/get_time/future', endpoint='get_time_future')
def test_function():
    time_after_hour = (datetime.datetime.now() + datetime.timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')
    return f'Точное время через час будет {time_after_hour}'

@app.route('/get_random_word', endpoint='get_random_word')
def test_function():
    if book_words:
        return random.choice(book_words)
    return 'Слов нет'

@app.route('/counter', endpoint='counter')
def test_function():
    global counter_visits
    counter_visits += 1
    return f'Страница открывалась {counter_visits} раз(а)'

if __name__ == '__main__':
    app.run(debug=True)
