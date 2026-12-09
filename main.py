import cv2
import easyocr
import os

# Paths
IMAGE_PATH = os.path.join("images", "car.png")
OUTPUT_PATH = os.path.join("outputs", "result.jpg")

# Check that the test image exists
if not os.path.exists(IMAGE_PATH):
    print(f"Image not found: {IMAGE_PATH}")
    print("Add a vehicle image to the images folder and name it car.png.")
    raise SystemExit

# Read the image
image = cv2.imread(IMAGE_PATH)

if image is None:
    print("Could not open the image. Check its file format and path.")
    raise SystemExit

# Create OCR reader (CPU mode)
reader = easyocr.Reader(["en"], gpu=False)

# Detect and read text
results = reader.readtext(image)

# Draw detected text boxes and save recognized text
for box, text, confidence in results:
    if confidence >= 0.25:
        points = [(int(x), int(y)) for x, y in box]
        cv2.polylines(
            image,
            [__import__("numpy").array(points)],
            isClosed=True,
            color=(0, 255, 0),
            thickness=2
        )

        cv2.putText(
            image,
            text,
            (points[0][0], max(points[0][1] - 10, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        print(f"Detected text: {text} | Confidence: {confidence:.2f}")

# Save the result
cv2.imwrite(OUTPUT_PATH, image)
print(f"Result image saved to: {OUTPUT_PATH}")
