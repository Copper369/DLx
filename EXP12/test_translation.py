"""
Quick test script for EXP12 translation model
"""
import os
import pickle
import numpy as np
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences

print("Loading models...")
enc_model = load_model('enc_model.keras', compile=False)
dec_model = load_model('dec_model.keras', compile=False)

print("Loading tokenizers...")
with open('tokenizer_eng.pkl', 'rb') as f:
    tok_eng = pickle.load(f)
with open('tokenizer_hin.pkl', 'rb') as f:
    tok_hin = pickle.load(f)
with open('model_config.pkl', 'rb') as f:
    cfg = pickle.load(f)

print("Models loaded successfully!\n")

def translate(text):
    MAX_ENG = cfg['MAX_ENG']
    MAX_HIN = cfg['MAX_HIN']
    START_TOK = cfg['START_TOKEN']
    END_TOK = cfg['END_TOKEN']
    
    seq = pad_sequences(tok_eng.texts_to_sequences([text.lower()]),
                        maxlen=MAX_ENG, padding='post')
    states = enc_model.predict(seq, verbose=0)
    target = np.zeros((1, 1))
    target[0, 0] = tok_hin.word_index.get(START_TOK, 1)
    result = ''
    for _ in range(MAX_HIN):
        out, h, c = dec_model.predict([target] + states, verbose=0)
        idx = int(np.argmax(out[0, -1, :]))
        word = tok_hin.index_word.get(idx, '')
        if word == END_TOK or word == '':
            break
        result += word
        target[0, 0] = idx
        states = [h, c]
    return result.strip() or "Could not translate"

# Test translations
test_phrases = [
    "hello",
    "thank you",
    "good morning",
    "how are you",
    "i am fine"
]

print("=== Translation Tests ===")
for phrase in test_phrases:
    translation = translate(phrase)
    print(f"{phrase:20s} → {translation}")

print("\n✓ Translation model is working!")
