import os
import uuid

import cv2
import easyocr
import numpy as np
from flask import Flask, render_template, request, url_for
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
RESULT_FOLDER = os.path.join(BASE_DIR, "static", "results")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# Load OCR once when the web server starts
reader = easyocr.Reader(["en"], gpu=False)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/", methods=["GET", "POST"])
def index():
    detected_text = []
    uploaded_image = None
    result_image = None
    error = None

    if request.method == "POST":
        file = request.files.get("vehicle_image")

        if not file or file.filename == "":
            error = "Please choose an image."
        elif not allowed_file(file.filename):
            error = "Upload a PNG, JPG, or JPEG image."
        else:
            filename = secure_filename(file.filename)
            unique_name = f"{uuid.uuid4().hex}_{filename}"
            upload_path = os.path.join(UPLOAD_FOLDER, unique_name)
            file.save(upload_path)

            image = cv2.imread(upload_path)

            if image is None:
                error = "Could not read that image. Please try another."
            else:
                results = reader.readtext(image)

                for box, text, confidence in results:
                    if confidence >= 0.25:
                        points = np.array(
                            [(int(x), int(y)) for x, y in box],
                            dtype=np.int32
                        )
                        cv2.polylines(image, [points], True, (0, 255, 0), 2)

                        detected_text.append({
                            "text": text,
                            "confidence": round(float(confidence), 2)
                        })

                result_name = f"result_{uuid.uuid4().hex}.png"
                result_path = os.path.join(RESULT_FOLDER, result_name)
                cv2.imwrite(result_path, image)

                uploaded_image = url_for(
                    "static", filename=f"uploads/{unique_name}"
                )
                result_image = url_for(
                    "static", filename=f"results/{result_name}"
                )

    return render_template(
        "index.html",
        detected_text=detected_text,
        uploaded_image=uploaded_image,
        result_image=result_image,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)
