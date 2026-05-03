"""
Test improved translation with temperature sampling
"""
import os
import sys
import pickle
import numpy as np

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
        print("✓ Translation model loaded")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def _do_translate(text):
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
    seen_words = set()
    consecutive_repeats = 0
    last_word = ''
    
    for _ in range(MAX_HIN):
        out, h, c = dec_m.predict([target] + states, verbose=0)
        
        # Apply temperature sampling to reduce repetition
        logits = out[0, -1, :]
        logits = np.log(logits + 1e-10) / 0.7  # temperature = 0.7
        exp_logits = np.exp(logits - np.max(logits))
        probs = exp_logits / np.sum(exp_logits)
        
        # Penalize recently seen words
        for seen_idx in seen_words:
            if seen_idx < len(probs):
                probs[seen_idx] *= 0.5
        
        # Renormalize after penalization
        probs = probs / np.sum(probs)
        
        # Sample from distribution
        idx = np.random.choice(len(probs), p=probs)
        word = tok_h.index_word.get(idx, '')
        
        if word == END_TOK or word == '':
            break
            
        # Stop if too many consecutive repeats
        if word == last_word:
            consecutive_repeats += 1
            if consecutive_repeats >= 2:
                break
        else:
            consecutive_repeats = 0
            
        result += word
        seen_words.add(idx)
        last_word = word
        target[0, 0] = idx
        states = [h, c]
        
    return result.strip() or None

print("Loading models...")
load_translation()

print("\n=== Testing Improved Translation ===")
test_phrases = ["hello", "thank you", "good morning", "goodbye", "how are you"]

for phrase in test_phrases:
    translation = _do_translate(phrase)
    print(f"{phrase:20s} → {translation}")
