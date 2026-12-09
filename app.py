import os
import re
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

import easyocr
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename


# --------------------------------------------------
# Flask configuration
# --------------------------------------------------

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
DATABASE = os.path.join(BASE_DIR, "parking.db")

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "webp"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB


# --------------------------------------------------
# EasyOCR
# --------------------------------------------------

reader = easyocr.Reader(["en"], gpu=False)


# --------------------------------------------------
# Database
# --------------------------------------------------

def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS parking_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number TEXT NOT NULL,
            entry_time TEXT NOT NULL,
            exit_time TEXT,
            status TEXT NOT NULL DEFAULT 'IN'
        )
    """)

    # Add missing columns if the database was created by older code.
    columns = {
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(parking_records)"
        ).fetchall()
    }

    if "exit_time" not in columns:
        connection.execute(
            "ALTER TABLE parking_records ADD COLUMN exit_time TEXT"
        )

    if "status" not in columns:
        connection.execute("""
            ALTER TABLE parking_records
            ADD COLUMN status TEXT NOT NULL DEFAULT 'IN'
        """)

    # Preserve existing records and set status based on exit_time.
    connection.execute("""
        UPDATE parking_records
        SET status = CASE
            WHEN exit_time IS NOT NULL AND TRIM(exit_time) != ''
            THEN 'OUT'
            ELSE 'IN'
        END
    """)

    connection.commit()
    connection.close()


initialize_database()


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def get_current_time():
    return datetime.now(ZoneInfo("Asia/Kolkata")).strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )


def normalize_text(text):
    """Remove spaces and punctuation and convert to uppercase."""
    return re.sub(r"[^A-Z0-9]", "", text.upper())


def find_plate_number(ocr_results):
    """
    Find a possible Indian vehicle registration number.

    Example: KL21S8086

    OCR may confuse characters. This function tries limited corrections
    only in the series-letter position. It does not guarantee the plate
    is correct, so the result should be checked against the image.
    """
    all_text = " ".join(ocr_results)
    cleaned_text = normalize_text(all_text)

    # Expected structure:
    # 2 state letters + 1-2 district digits + 1-3 series characters
    # + 4 final digits.
    plate_pattern = re.compile(
        r"([A-Z]{2})(\d{1,2})([A-Z0-9]{1,3})(\d{4})"
    )

    candidates = set()

    for match in plate_pattern.finditer(cleaned_text):
        state, district, series, final_digits = match.groups()

        # First accept a series that already contains a letter.
        if any(char.isalpha() for char in series):
            candidates.add(state + district + series + final_digits)

        # If OCR read a digit in the series, try common digit-to-letter
        # substitutions only in that section.
        corrected_series = (
            series.replace("5", "S")
                  .replace("8", "B")
                  .replace("0", "O")
                  .replace("1", "I")
        )

        if corrected_series != series and any(
            char.isalpha() for char in corrected_series
        ):
            candidates.add(
                state + district + corrected_series + final_digits
            )

    # Do not choose if more than one different candidate was found.
    if len(candidates) == 1:
        return next(iter(candidates)), all_text

    return None, all_text


def get_all_records():
    connection = get_db_connection()

    records = connection.execute("""
        SELECT id, vehicle_number, entry_time, exit_time, status
        FROM parking_records
        ORDER BY id DESC
    """).fetchall()

    connection.close()
    return records


# --------------------------------------------------
# Main page
# --------------------------------------------------

@app.route("/", methods=["GET", "POST"])
def index():
    message = None
    error = None
    detected_text = None
    result_image = None

    if request.method == "POST":
        event_type = request.form.get("event_type", "").strip().lower()
        image_file = request.files.get("vehicle_image")

        if event_type not in {"entry", "exit"}:
            error = "Please select Entry or Exit."

        elif image_file is None or image_file.filename == "":
            error = "Please choose a vehicle image."

        elif not allowed_file(image_file.filename):
            error = "Upload a PNG, JPG, JPEG, BMP, or WEBP image."

        else:
            connection = None

            try:
                # Save the uploaded image.
                safe_name = secure_filename(image_file.filename)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                saved_filename = f"{timestamp}_{safe_name}"
                saved_path = os.path.join(UPLOAD_FOLDER, saved_filename)

                image_file.save(saved_path)
                result_image = f"/static/uploads/{saved_filename}"

                # OCR reads text from the uploaded image.
                ocr_results = reader.readtext(saved_path, detail=0)
                plate_number, detected_text = find_plate_number(ocr_results)

                if not detected_text.strip():
                    error = "No readable text was found. Try a clearer image."

                elif not plate_number:
                    error = (
                        "Could not identify one clear vehicle number. "
                        "Try a clear, close-up image of the number plate."
                    )

                else:
                    current_time = get_current_time()
                    connection = get_db_connection()

                    if event_type == "entry":
                        # Prevent duplicate open entries.
                        open_record = connection.execute("""
                            SELECT id
                            FROM parking_records
                            WHERE REPLACE(UPPER(vehicle_number), ' ', '') = ?
                              AND status = 'IN'
                            ORDER BY id DESC
                            LIMIT 1
                        """, (plate_number,)).fetchone()

                        if open_record:
                            error = (
                                f"{plate_number} already has an open parking "
                                "entry. Register an Exit first."
                            )
                        else:
                            connection.execute("""
                                INSERT INTO parking_records
                                    (vehicle_number, entry_time, exit_time, status)
                                VALUES (?, ?, NULL, 'IN')
                            """, (plate_number, current_time))

                            connection.commit()
                            message = (
                                f"Entry registered for {plate_number} "
                                f"at {current_time}."
                            )

                    else:
                        # Exit requires a matching open entry.
                        open_record = connection.execute("""
                            SELECT id
                            FROM parking_records
                            WHERE REPLACE(UPPER(vehicle_number), ' ', '') = ?
                              AND status = 'IN'
                            ORDER BY id DESC
                            LIMIT 1
                        """, (plate_number,)).fetchone()

                        if not open_record:
                            error = (
                                f"No open parking entry found for {plate_number}. "
                                "Register an Entry first."
                            )
                        else:
                            connection.execute("""
                                UPDATE parking_records
                                SET exit_time = ?, status = 'OUT'
                                WHERE id = ?
                            """, (current_time, open_record["id"]))

                            connection.commit()
                            message = (
                                f"Exit registered for {plate_number} "
                                f"at {current_time}."
                            )

            except Exception as exception:
                error = f"Could not process the image: {exception}"

            finally:
                if connection is not None:
                    connection.close()

    records = get_all_records()

    return render_template(
        "index.html",
        records=records,
        message=message,
        error=error,
        detected_text=detected_text,
        result_image=result_image
    )


# --------------------------------------------------
# Run Flask
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)