from flask import Flask, request, jsonify
from celery_config import celery
from celery.result import GroupResult
import config
import os
import uuid

app = Flask(__name__)

app.config.update(
    CELERY_BROKER_URL=config.CELERY_BROKER_URL,
    CELERY_RESULT_BACKEND=config.CELERY_RESULT_BACKEND,
)

UPLOAD_DIR = "uploads"
BLURRED_DIR = "blurred"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(BLURRED_DIR, exist_ok=True)


@app.route("/blur", methods=["POST"])
def blur():
    email = request.form.get("email")
    files = request.files.getlist("images")
    if not email or not files:
        return jsonify({"error": "Missing parameters"}), 400

    order_id = str(uuid.uuid4())
    tasks = []

    for f in files:
        src_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}{os.path.splitext(f.filename)[1]}")
        dst_path = os.path.join(BLURRED_DIR, f"blur_{uuid.uuid4()}.jpg")
        f.save(src_path)

        tasks.append(celery.blur_and_send_task.s(src_path, dst_path, order_id, email))

    job = celery.group(*tasks).apply_async()
    return jsonify({"task_id": job.id}), 202


@app.route("/status/<task_id>", methods=["GET"])
def status(task_id):
    res = GroupResult.restore(task_id)
    if not res:
        return jsonify({"error": "Task not found"}), 404

    ready = sum(1 for t in res.results if t.ready())
    return jsonify({
        "status": "finished" if res.ready() else "processing",
        "progress": {"done": ready, "total": len(res.results)}
    }), 200


if __name__ == "__main__":
    app.run(debug=True)