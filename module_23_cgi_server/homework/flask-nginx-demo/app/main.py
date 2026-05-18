from flask import Flask, jsonify

app = Flask(__name__,
            static_folder='materials/static_files_serving/static',
            static_url_path='/static')

@app.route('/hello')
def say_hello():
    return jsonify({"response": "Hello, world!"})


@app.route('/hello/<name>')
def say_hello_with_name(name: str):
    return jsonify({"response": f"Hello, {name}!"})

@app.route('/')
def index():
    return '''
    <h1>Главная страница</h1>
    <p><a href="/hello">Hello, world!</a></p>
    <p><a href="/hello/Alice">Hello, Alice!</a></p>
    <img src="/static/images/road2.jpg" alt="Дорога" width="300">
    '''

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Page not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)