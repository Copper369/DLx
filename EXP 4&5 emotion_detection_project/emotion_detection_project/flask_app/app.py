from flask import Flask, render_template, request
import numpy as np
import cv2
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
import base64
import os

app = Flask(__name__)

# Load emotion detection model
emotion_model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "emotion_model.h5")
emotion_model = tf.keras.models.load_model(emotion_model_path)

# Load dog/cat classification model with custom objects
dog_cat_model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "cat_dog_MobileNet.h5")
dog_cat_model = tf.keras.models.load_model(dog_cat_model_path, custom_objects={'preprocess_input': preprocess_input}, compile=False)

EMOTION_CATEGORIES = ["Angry", "Disgust", "Fear", "Happy", "Sad", "Surprise", "Neutral"]
DOG_CAT_CATEGORIES = ["Dog", "Cat"]

@app.route("/", methods=["GET", "POST"])
def index():
    emotion_prediction = ""
    emotion_img_base64 = None
    dog_cat_prediction = ""
    dog_cat_img_base64 = None
    
    if request.method == "POST":
        # Handle emotion detection
        if "emotion_file" in request.files:
            file = request.files.get("emotion_file")
            if file and file.filename:
                file_content = file.read()
                file_bytes = np.frombuffer(file_content, np.uint8)
                emotion_img_base64 = base64.b64encode(file_content).decode('utf-8')
                img = cv2.imdecode(file_bytes, cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    img = cv2.resize(img, (48, 48))
                    img = img.reshape(1, 48, 48, 1) / 255.0
                    preds = emotion_model.predict(img)
                    emotion_prediction = EMOTION_CATEGORIES[int(np.argmax(preds))]
        
        # Handle dog/cat classification
        if "dog_cat_file" in request.files:
            file = request.files.get("dog_cat_file")
            if file and file.filename:
                file_content = file.read()
                file_bytes = np.frombuffer(file_content, np.uint8)
                dog_cat_img_base64 = base64.b64encode(file_content).decode('utf-8')
                img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
                if img is not None:
                    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                    img = cv2.resize(img, (224, 224))
                    img = np.expand_dims(img, axis=0)
                    img = preprocess_input(img)
                    preds = dog_cat_model.predict(img)
                    
                    # Debug output
                    print(f"Raw predictions: {preds}")
                    print(f"Prediction shape: {preds.shape}")
                    
                    # For binary classification, check if output is single value or two values
                    if preds.shape[-1] == 1:
                        # Single output (sigmoid) - threshold at 0.5
                        confidence = float(preds[0][0])
                        if confidence >= 0.5:
                            pred_class = 0  # Dog
                            dog_cat_prediction = f"Dog ({confidence:.2%})"
                        else:
                            pred_class = 1  # Cat
                            dog_cat_prediction = f"Cat ({(1-confidence):.2%})"
                    else:
                        # Two outputs (softmax)
                        pred_class = int(np.argmax(preds))
                        confidence = float(preds[0][pred_class])
                        dog_cat_prediction = f"{DOG_CAT_CATEGORIES[pred_class]} ({confidence:.2%})"
                    
                    print(f"Predicted class: {pred_class}, Final prediction: {dog_cat_prediction}")
    
    return render_template("index.html", 
                         emotion_prediction=emotion_prediction,
                         emotion_image_data=emotion_img_base64,
                         dog_cat_prediction=dog_cat_prediction,
                         dog_cat_image_data=dog_cat_img_base64)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

    
