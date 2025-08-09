from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
import uuid

app = Flask(__name__)
CORS(app)

EVENTS_FILE = os.path.join(os.path.dirname(__file__), "events.json")

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "images")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/upload-image", methods=["POST"])
def upload_image():
    file = request.files.get("image")
    if not file:
        return jsonify({"error": "No file uploaded"}), 400

    ext = os.path.splitext(str(file.filename))[1]
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    return jsonify({"filename": filename}), 200

@app.route("/images/<filename>")
def get_image(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


def load_events():
    if not os.path.exists(EVENTS_FILE):
        return []
    with open(EVENTS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_events(events):
    with open(EVENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(events, f, indent=2)

@app.route("/events", methods=["GET"])
def get_events():
    events = load_events()
    return jsonify(events)

@app.route("/add-event", methods=["POST"])
def add_event():
    new_event = request.get_json()
    if not new_event:
        return jsonify({"error": "Invalid data"}), 400

    events = load_events()
    events.append(new_event)
    save_events(events)
    return jsonify(new_event), 200


@app.route("/delete-event/<int:event_id>", methods=["DELETE"])
def delete_event(event_id):
    events = load_events()
    updated_events = [event for event in events if event.get("id") != event_id]
    save_events(updated_events)
    return jsonify({"success": True}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
