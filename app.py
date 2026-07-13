import io
import os

from flask import Flask, jsonify, render_template, request
from PIL import Image, UnidentifiedImageError

from avomatic.classifier import get_classifier
from avomatic.ripening import STORAGE_CONDITIONS, DEFAULT_STORAGE_KEY, compute_plan
from avomatic.stages import get_stage

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB upload cap

_classifier = get_classifier()


@app.route("/", methods=["GET"])
def home():
    return render_template(
        "index.html",
        storage_conditions=STORAGE_CONDITIONS,
        default_storage_key=DEFAULT_STORAGE_KEY,
    )


@app.route("/api/analyze", methods=["POST"])
def analyze():
    upload = request.files.get("photo")
    if upload is None or upload.filename == "":
        return jsonify(error="사진을 선택해 주세요."), 400

    storage_key = request.form.get("storage", DEFAULT_STORAGE_KEY)
    if storage_key not in STORAGE_CONDITIONS:
        return jsonify(error="알 수 없는 보관 방법입니다."), 400

    try:
        image = Image.open(io.BytesIO(upload.read()))
        image.load()
    except UnidentifiedImageError:
        return jsonify(error="이미지 파일을 읽을 수 없습니다. jpg/png 파일을 올려주세요."), 400

    result = _classifier.predict(image)
    stage = get_stage(result.stage_index)
    plan = compute_plan(result.stage_index, storage_key)
    storage = STORAGE_CONDITIONS[storage_key]

    return jsonify(
        stage={
            "index": stage.index,
            "key": stage.key,
            "label": stage.label_ko,
            "description": stage.description_ko,
            "recommended_use": stage.recommended_use_ko,
        },
        confidence=result.confidence,
        warnings=result.warnings,
        storage={
            "key": storage.key,
            "label": storage.label_ko,
            "temp_c": storage.temp_c,
        },
        plan={
            "status": plan.status,
            "days_to_ready": plan.days_to_ready,
            "days_to_overripe": plan.days_to_overripe,
            "message": plan.message_ko,
        },
    )


@app.route("/health", methods=["GET"])
def health():
    return jsonify(status="ok")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
