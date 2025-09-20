from flask import Flask, render_template, request, send_from_directory
import pyttsx3
import os
from datetime import datetime

app = Flask(__name__)
AUDIO_FOLDER = os.path.join("static", "audio")
os.makedirs(AUDIO_FOLDER, exist_ok=True)

engine = pyttsx3.init()

def generate_filename():
    now = datetime.now()
    return f"narration_{now.strftime('%Y%m%d_%H%M%S')}.mp3"

def text_to_speech_offline(text, filename):
    engine.save_to_file(text, filename)
    engine.runAndWait()

@app.route("/", methods=["GET", "POST"])
def index():
    audio_file = None
    if request.method == "POST":
        text = request.form.get("narration_text", "")
        if text.strip():
            filename = generate_filename()
            filepath = os.path.join(AUDIO_FOLDER, filename)
            text_to_speech_offline(text, filepath)
            audio_file = filename
    return render_template("index.html", audio_file=audio_file)

@app.route("/audio/<filename>")
def serve_audio(filename):
    return send_from_directory(AUDIO_FOLDER, filename)

if __name__ == "__main__":
    import webbrowser
    url = "http://127.0.0.1:5000"
    webbrowser.open(url)
    app.run(debug=True, use_reloader=False)
