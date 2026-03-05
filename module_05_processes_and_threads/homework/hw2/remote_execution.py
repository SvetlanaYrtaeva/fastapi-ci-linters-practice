from flask import Flask, render_template_string
from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField
from wtforms.validators import DataRequired, NumberRange
import subprocess
import sys
from markupsafe import escape

app = Flask(__name__)
app.secret_key = 'dev-secret-key'
app.config['WTF_CSRF_ENABLED'] = False


class CodeForm(FlaskForm):
    code = StringField(
        'Код',
        validators=[DataRequired(message="This field is required")]
    )
    timeout = IntegerField(
        'Тайм-аут',
        validators=[
            NumberRange(
                min=1,
                max=30,
                message="Тайм-аут должен быть от 1 до 30 секунд"
            )
        ]
    )



def run_python_code_in_subprocess(code: str, timeout: int):
    cmd = [sys.executable, '-c', code]
    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout, stderr = process.communicate(timeout=timeout)

        if process.returncode == 0:
            return f"Результат:\n{stdout}", None
        return f"Ошибка:\n{stderr or stdout}", None

    except subprocess.TimeoutExpired:
        process.kill()
        try:
            process.communicate(timeout=1)
        except Exception:
            pass
        return None, "Исполнение кода не уложилось в данное время."


@app.route('/', methods=['GET'])
def index():
    form = CodeForm()
    return render_template_string("""
        <h1>Python Code Executor</h1>
        <form method="post" action="/run_code">
            {{ form.hidden_tag() }}
            <p>{{ form.code.label }}<br>{{ form.code(rows=5, cols=50)|safe }}</p>
            <p>{{ form.timeout.label }} {{ form.timeout()|safe }} сек</p>
            <button type="submit">Выполнить</button>
        </form>
    """, form=form)


@app.route('/run_code', methods=['POST'])
def run_code():
    form = CodeForm()
    if form.validate_on_submit():
        result, error = run_python_code_in_subprocess(form.code.data, form.timeout.data)
        if error:
            return render_template_string("""
                <h2>{{ error }}</h2>
                <p><strong>Код:</strong> {{ code }}</p>
                <p><strong>Тайм-аут:</strong> {{ timeout }} сек</p>
                <a href="/">← Назад</a>
            """, error=escape(error), code=escape(form.code.data), timeout=form.timeout.data)
        return render_template_string("""
            <h2>Успешно</h2>
            <pre>{{ result }}</pre>
            <a href="/">← Новый код</a>
        """, result=escape(result))

    errors_html = ""
    for field, errs in form.errors.items():
        for err in errs:
            errors_html += f"<li>{escape(err)}</li>"

    return render_template_string("""
        <h2>Ошибки:</h2>
        <ul>{% autoescape false %}{{ errors_html }}{% endautoescape %}</ul>
        <form method="post" action="/run_code">
            {{ form.hidden_tag() }}
            {{ form.code(rows=5, cols=50)|safe }}
            {{ form.timeout()|safe }} сек
            <button>Попробовать снова</button>
        </form>
    """, form=form, errors_html=errors_html)


if __name__ == '__main__':
    app.run(debug=True, host="127.0.0.1", port=5000)
