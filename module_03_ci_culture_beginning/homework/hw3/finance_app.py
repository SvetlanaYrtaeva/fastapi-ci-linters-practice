from flask import Flask, request, render_template_string
from datetime import datetime
import re

app = Flask(__name__)

storage = {}

MAIN_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head><title>Учёт финансов</title></head>
<body>
    <h1>Учёт финансов</h1>
    <form method="post" action="/add/">
        <p>Дата (YYYYMMDD): <input name="date" required></p>
        <p>Сумма: <input name="amount" type="number" step="0.01" required></p>
        <p>Категория: <input name="category" required></p>
        <button type="submit">Добавить</button>
    </form>
    <p><a href="/calculate/?type=balance">Баланс</a> | 
       <a href="/calculate/?type=categories">Категории</a></p>
</body>
</html>
'''


def validate_date(date_str):
    if not re.match(r'^\d{8}$', date_str):
        raise ValueError("Дата должна быть в формате YYYYMMDD")
    try:
        datetime.strptime(date_str, '%Y%m%d')
    except ValueError:
        raise ValueError("Неверный формат даты")
    return True


@app.route('/', methods=['GET'])
def index():
    return render_template_string(MAIN_TEMPLATE)


@app.route('/add/', methods=['POST'])
def add():
    try:
        date = request.form['date']
        amount = float(request.form['amount'])
        category = request.form['category']

        validate_date(date)
        storage[date] = (amount, category)

        return "Запись добавлена успешно!"
    except ValueError as e:
        return f"Ошибка: {str(e)}", 400
    except Exception as e:
        return f"Ошибка сервера: {str(e)}", 500


@app.route('/calculate/', methods=['GET'])
def calculate():
    calc_type = request.args.get('type', '')

    if calc_type == 'balance':
        total = sum(amount for amount, _ in storage.values())
        return f"Общий баланс: {total:.2f} руб."

    elif calc_type == 'categories':
        if not storage:
            return "Нет данных для анализа категорий"

        categories = {}
        for date, (amount, category) in storage.items():
            categories[category] = categories.get(category, 0) + amount

        result = "Статистика по категориям:\n"
        for cat, amt in categories.items():
            result += f"{cat}: {amt:.2f} руб.\n"
        return result

    else:
        return "Неверный тип расчёта. Используйте: balance или categories", 400


if __name__ == '__main__':
    app.run(debug=True)
