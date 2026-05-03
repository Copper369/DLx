"""
Verification script to test EXP12 translation model loading
Simulates what DL_Portal does
"""
import os
import sys
import pickle

# Simulate portal environment
ROOT = os.path.dirname(os.path.abspath(__file__))
_models = {}

def get(key):
    return _models.get(key)

def load_translation():
    try:
        from tensorflow.keras.models import load_model as km
        t12 = os.path.join(ROOT, 'EXP12')
        _models['enc12'] = km(os.path.join(t12, 'enc_model.keras'), compile=False)
        _models['dec12'] = km(os.path.join(t12, 'dec_model.keras'), compile=False)
        with open(os.path.join(t12, 'tokenizer_eng.pkl'), 'rb') as f:
            _models['tok_eng'] = pickle.load(f)
        with open(os.path.join(t12, 'tokenizer_hin.pkl'), 'rb') as f:
            _models['tok_hin'] = pickle.load(f)
        with open(os.path.join(t12, 'model_config.pkl'), 'rb') as f:
            _models['cfg12'] = pickle.load(f)
        print("✓ Translation model loaded successfully")
        return True
    except Exception as e:
        import traceback
        print(f"✗ Translation error: {e}")
        traceback.print_exc()
        return False

def _do_translate(text):
    import numpy as np
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    
    enc_m  = get('enc12')
    dec_m  = get('dec12')
    tok_e  = get('tok_eng')
    tok_h  = get('tok_hin')
    cfg    = get('cfg12')
    
    if enc_m is None:
        return None

    MAX_ENG    = cfg['MAX_ENG']
    MAX_HIN    = cfg['MAX_HIN']
    START_TOK  = cfg['START_TOKEN']
    END_TOK    = cfg['END_TOKEN']

    seq    = pad_sequences(tok_e.texts_to_sequences([text.lower()]),
                           maxlen=MAX_ENG, padding='post')
    states = enc_m.predict(seq, verbose=0)
    target = np.zeros((1, 1))
    target[0, 0] = tok_h.word_index.get(START_TOK, 1)
    result = ''
    for _ in range(MAX_HIN):
        out, h, c = dec_m.predict([target] + states, verbose=0)
        idx  = int(np.argmax(out[0, -1, :]))
        word = tok_h.index_word.get(idx, '')
        if word == END_TOK or word == '':
            break
        result += word
        target[0, 0] = idx
        states = [h, c]
    return result.strip() or None

print("=" * 60)
print("EXP12 Translation Model Verification")
print("=" * 60)

# Test loading
print("\n1. Testing model loading...")
if not load_translation():
    print("\n✗ FAILED: Could not load translation model")
    sys.exit(1)

# Test translation
print("\n2. Testing translation function...")
test_text = "hello"
result = _do_translate(test_text)

if result:
    print(f"✓ Translation successful: '{test_text}' → '{result}'")
else:
    print("✗ FAILED: Translation returned None")
    sys.exit(1)

# Check model availability
print("\n3. Checking model availability...")
if get('enc12') is None:
    print("✗ FAILED: enc12 model not available")
    sys.exit(1)
else:
    print("✓ enc12 model available")

if get('dec12') is None:
    print("✗ FAILED: dec12 model not available")
    sys.exit(1)
else:
    print("✓ dec12 model available")

print("\n" + "=" * 60)
print("✓ ALL TESTS PASSED - EXP12 is ready!")
print("=" * 60)
print("\nThe 'Model not loaded' error should now be fixed.")
print("You can start the portal with: python DL_Portal/app.py")
