"""
Re-saves enc_model and dec_model in the native Keras format (.keras)
which avoids h5 compatibility issues.
Run once: python resave_models.py
"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

from tensorflow.keras.models import load_model

print("Loading enc_model.h5 ...")
enc = load_model('enc_model.h5', compile=False)
enc.save('enc_model.keras')
print("Saved enc_model.keras")

print("Loading dec_model.h5 ...")
dec = load_model('dec_model.h5', compile=False)
dec.save('dec_model.keras')
print("Saved dec_model.keras")

print("Done — portal will now use .keras files")
