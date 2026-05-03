"""
EXP 2 — MNIST Digit Classifier
Uses ANNModel (1).pkl — a trained ANN/sklearn-style model for MNIST digits.
"""

from flask import Flask, render_template, request, jsonify
import numpy as np
import pickle
import os
import io
from PIL import Image

app = Flask(__name__)

BASE       = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE, "ANNModel (1).pkl")

model = None

try:
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    print("ANNModel (1).pkl loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")


def preprocess_image(pil_image):
    """
    Convert uploaded image to 28x28 grayscale, normalised.
    Inverts if white-background (black-on-white) so digit is
    white-on-black, matching MNIST training format.
    Tries both flat (784,) and 2D (28,28) shapes.
    """
    img = pil_image.convert("L").resize((28, 28))
    arr = np.array(img) / 255.0

    # Invert if mostly bright (white background)
    if arr.mean() > 0.5:
        arr = 1.0 - arr

    return arr


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    if model is None:
        return jsonify({"error": "Model not loaded"}), 500

    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    try:
        img = Image.open(io.BytesIO(file.read()))
        arr = preprocess_image(img)

        # Try flat input (1, 784) first — typical for sklearn / Keras Dense ANN
        try:
            inp = arr.reshape(1, 784)
            preds = model.predict(inp)
        except Exception:
            # Fall back to (1, 28, 28) for Keras models
            inp = arr.reshape(1, 28, 28)
            preds = model.predict(inp)

        # Handle both probability arrays and direct class output
        preds = np.array(preds)
        if preds.ndim == 2 and preds.shape[1] == 10:
            digit      = int(np.argmax(preds))
            confidence = float(np.max(preds))
        elif preds.ndim == 1 and len(preds) == 10:
            digit      = int(np.argmax(preds))
            confidence = float(np.max(preds))
        else:
            # Direct class prediction (e.g. sklearn predict)
            digit      = int(preds.flatten()[0])
            confidence = 1.0

        return jsonify({
            "prediction": digit,
            "confidence": round(confidence * 100, 2)
        })

    except Exception as e:
        import traceback; traceback.print_exc()
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    print("MNIST Digit Classifier → http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
