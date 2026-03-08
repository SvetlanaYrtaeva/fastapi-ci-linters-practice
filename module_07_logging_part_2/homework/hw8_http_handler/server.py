import json
from datetime import datetime
from flask import Flask, request

app = Flask(__name__)

logs = []

@app.route('/log', methods=['POST'])
def log():
    try:
        log_data = request.get_json()
        if log_data:
            if 'timestamp' not in log_data:
                log_data['timestamp'] = datetime.now().isoformat()
            logs.append(log_data)
            return "Log recorded successfully", 200
        return "No JSON data", 400
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/logs', methods=['GET'])
def logs():
    if logs:
        logs_html = "<pre>" + json.dumps(logs, indent=2, ensure_ascii=False) + "</pre>"
        return logs_html, 200
    return "<pre>No logs yet</pre>", 200

@app.route('/logs/clear', methods=['POST'])
def clear_logs():
    global logs
    logs = []
    return "Logs cleared", 200

if __name__ == '__main__':
    app.run(debug=False, port=5000)
