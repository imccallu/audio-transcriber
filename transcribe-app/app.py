import os
import tempfile
import threading
from flask import Flask, request, render_template, jsonify
from faster_whisper import WhisperModel

app = Flask(__name__)

# Max upload size: 100 MB (no API limit anymore, but keep this sane for a free server)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

ALLOWED_EXTENSIONS = {"mp3", "mp4", "mpeg", "mpga", "m4a", "wav", "webm"}

# "tiny", "base", "small", "medium" -- bigger = more accurate but slower/more RAM.
# "base" is a good balance for a free-tier CPU server.
MODEL_SIZE = os.environ.get("WHISPER_MODEL_SIZE", "base")

_model = None
_model_lock = threading.Lock()


def get_model():
    """Lazily load the model on first request so app startup/boot stays fast."""
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                _model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
    return _model


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/transcribe", methods=["POST"])
def transcribe():
    if "audio_file" not in request.files:
        return jsonify({"error": "No file was uploaded."}), 400

    file = request.files["audio_file"]

    if file.filename == "":
        return jsonify({"error": "No file selected."}), 400

    if not allowed_file(file.filename):
        return jsonify(
            {"error": "Unsupported file type. Use mp3, mp4, m4a, wav, webm, or mpeg."}
        ), 400

    # Save to a temp file with the original extension so the decoder knows the format
    suffix = "." + file.filename.rsplit(".", 1)[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        file.save(tmp.name)
        tmp_path = tmp.name

    try:
        model = get_model()
        segments, info = model.transcribe(tmp_path, beam_size=5)
        text = " ".join(segment.text.strip() for segment in segments).strip()
        return jsonify({"text": text, "detected_language": info.language})
    except Exception as e:
        return jsonify({"error": f"Transcription failed: {str(e)}"}), 500
    finally:
        os.remove(tmp_path)


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
