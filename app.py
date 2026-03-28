from flask import Flask, render_template, request, jsonify, Response
import threading, os, json, time
from database import init_db, log_issue, get_all_issues, get_all_workers, update_worker_seen
from chatbot import get_response
from tts_stt import speak, listen
from wake_word import SimpleWakeWord
from camera import CameraModule

app = Flask(__name__)

# Global state
camera = CameraModule()
current_worker = {"id": "W-000", "name": "Unknown", "language": "en"}
api_available = True  # Set False for pure offline mode


def on_wake_word():
    """Called when 'TECHNO' is detected"""
    speak("Yes, I am here. How can I help you?", current_worker["language"])
    # UI gets notified via SSE (Server-Sent Events)
    with app.app_context():
        pass  # Frontend polls for state


wake_detector = SimpleWakeWord(callback=on_wake_word)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message', '').strip()
    language = data.get('language', 'en')
    worker_id = data.get('worker_id', current_worker['id'])

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    # Get AI response
    result = get_response(user_message, language, use_api=api_available)

    # Log to database
    image_path = None
    if data.get('capture_image'):
        image_path = camera.capture_issue_image(worker_id, result['issue_type'])

    issue_id = log_issue(
        worker_id=worker_id,
        issue_type=result['issue_type'],
        description=user_message,
        severity=result['severity'],
        steps=result['response'],
        image_path=image_path,
        language=language
    )

    # Speak the response
    speak(result['response'], language)

    return jsonify({
        "response": result['response'],
        "severity": result['severity'],
        "issue_type": result['issue_type'],
        "issue_id": issue_id,
        "source": result['source']
    })


@app.route('/api/voice', methods=['POST'])
def voice_input():
    """Listen for speech and return transcription"""
    language = request.json.get('language', 'en')
    text = listen(language=language, timeout=10)
    return jsonify({"text": text, "success": bool(text)})


@app.route('/api/capture', methods=['POST'])
def capture():
    """Capture issue image"""
    worker_id = request.json.get('worker_id', 'W-000')
    issue_type = request.json.get('issue_type', 'general')
    path = camera.capture_issue_image(worker_id, issue_type)
    return jsonify({"path": path, "success": bool(path)})


@app.route('/api/workers')
def workers():
    rows = get_all_workers()
    return jsonify([{"id": r[0], "name": r[1], "dept": r[2], "lang": r[3], "last_seen": r[4]} for r in rows])


@app.route('/api/issues')
def issues():
    rows = get_all_issues()
    return jsonify([{
        "id": r[0], "worker": r[1], "type": r[2],
        "desc": r[3], "severity": r[4], "status": r[5], "time": r[6]
    } for r in rows])


@app.route('/api/set_worker', methods=['POST'])
def set_worker():
    global current_worker
    data = request.json
    current_worker = {"id": data['id'], "name": data['name'], "language": data.get('language', 'en')}
    update_worker_seen(data['id'])
    return jsonify({"success": True})


@app.route('/api/camera_frame')
def camera_frame():
    frame_b64 = camera.get_frame_base64()
    return jsonify({"frame": frame_b64})


if __name__ == '__main__':
    print("=" * 50)
    print("  TECHNOBOT v2.0 — Starting up...")
    print("=" * 50)
    init_db()
    camera.start()
    wake_detector.start()
    print(f"  Open browser at: http://localhost:5000")
    print(f"  Say 'TECHNO' to wake the bot")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)