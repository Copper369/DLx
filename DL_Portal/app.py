"""
Deep Learning Experiments Portal
Unified Flask app — routes all experiment APIs + serves the 3D portal UI.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import numpy as np
import pickle, re, io, base64
from PIL import Image

# Optional heavy deps — not available on Vercel serverless
try:
    import tensorflow as tf
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

def _no_tf():
    return jsonify({'error': 'TensorFlow models are not available in the hosted demo. Run locally for full inference.'}), 503

def _no_torch():
    return jsonify({'error': 'PyTorch models are not available in the hosted demo. Run locally for full inference.'}), 503

app = Flask(__name__)
CORS(app)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ══════════════════════════════════════════════
# Lazy model registry — loaded on first request
# ══════════════════════════════════════════════
_models = {}

def get(key):
    return _models.get(key)

def load_model_if_needed(model_key, loader_func):
    if get(model_key) is None:
        print(f"Loading {model_key} on demand...")
        loader_func()
    return get(model_key)

print("\n" + "="*50)
print("Deep Learning Lab - Models load on demand")
print("="*50 + "\n")

# ══════════════════════════════════════════════
# Pages
# ══════════════════════════════════════════════
@app.route('/')
def home():
    return render_template('index_minecraft.html')

@app.route('/classic')
def home_classic():
    return render_template('index.html')

@app.route('/shader')
def home_shader():
    return render_template('index_shader.html')

@app.route('/exp/<int:num>')
def experiment(num):
    return render_template('experiment_minecraft.html', exp_num=num)

@app.route('/exp/<int:num>/classic')
def experiment_classic(num):
    return render_template('experiment.html', exp_num=num)

# ══════════════════════════════════════════════
# EXP 2 — MNIST
# ══════════════════════════════════════════════
def load_mnist():
    if not TF_AVAILABLE:
        return
    try:
        with open(os.path.join(ROOT, 'EXP 2 MNIST', 'ANNModel (1).pkl'), 'rb') as f:
            _models['mnist'] = pickle.load(f)
        print("MNIST loaded")
    except Exception as e:
        print(f"MNIST error: {e}")

@app.route('/api/mnist', methods=['POST'])
def api_mnist():
    if not TF_AVAILABLE:
        return _no_tf()
    m = load_model_if_needed('mnist', load_mnist)
    if m is None:
        return jsonify({'error': 'Model not loaded'}), 500
    file = request.files.get('file')
    if not file:
        return jsonify({'error': 'No file'}), 400
    img = Image.open(io.BytesIO(file.read())).convert('L').resize((28, 28))
    arr = np.array(img) / 255.0
    if arr.mean() > 0.5:
        arr = 1.0 - arr
    try:
        preds = m.predict(arr.reshape(1, 784))
    except Exception:
        preds = m.predict(arr.reshape(1, 28, 28))
    preds = np.array(preds)
    if preds.ndim == 2 and preds.shape[1] == 10:
        digit = int(np.argmax(preds))
        conf = float(np.max(preds))
    else:
        digit = int(preds.flatten()[0])
        conf = 1.0
    return jsonify({'digit': digit, 'confidence': round(conf * 100, 2)})

# ══════════════════════════════════════════════
# EXP 3 — Cat/Dog
# ══════════════════════════════════════════════
def load_catdog():
    if not TF_AVAILABLE:
        return
    try:
        from tensorflow.keras.models import load_model as km
        from tensorflow.keras.applications.mobilenet import preprocess_input as mn_pre
        _models['catdog'] = km(
            os.path.join(ROOT, 'EXP 3 Cat Dog CNN', 'backend', 'cat_dog_MobileNet.h5'),
            compile=False
        )
        _models['catdog_pre'] = mn_pre
        print("Cat/Dog loaded")
    except Exception as e:
        print(f"Cat/Dog error: {e}")

@app.route('/api/catdog', methods=['POST'])
def api_catdog():
    if not TF_AVAILABLE:
        return _no_tf()
    from tensorflow.keras.preprocessing.image import img_to_array
    m = load_model_if_needed('catdog', load_catdog)
    pre = get('catdog_pre')
    if m is None:
        return jsonify({'error': 'Model not loaded'}), 500
    file = request.files.get('file')
    if not file:
        return jsonify({'error': 'No file'}), 400
    img = Image.open(io.BytesIO(file.read())).convert('RGB').resize((224, 224))
    arr = img_to_array(img)
    arr = np.expand_dims(arr, 0)
    arr = pre(arr)
    preds = np.array(m.predict(arr))
    if preds.shape[-1] == 1:
        s = float(preds[0][0])
        label = 'Dog' if s > 0.5 else 'Cat'
        conf = s if label == 'Dog' else 1 - s
    else:
        idx = int(np.argmax(preds[0]))
        label = ['Cat', 'Dog'][idx]
        conf = float(preds[0][idx])
    buf = io.BytesIO()
    img.save(buf, 'JPEG')
    return jsonify({
        'label': label,
        'confidence': round(conf * 100, 2),
        'image': 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
    })

# ══════════════════════════════════════════════
# EXP 4/5 — Emotion
# ══════════════════════════════════════════════
EMOTIONS = ["Angry", "Disgust", "Fear", "Happy", "Sad", "Surprise", "Neutral"]

def load_emotion():
    if not TF_AVAILABLE:
        return
    try:
        import cv2
        from tensorflow.keras.models import load_model as km
        _models['emotion'] = km(
            os.path.join(ROOT, 'EXP 4&5 emotion_detection_project',
                         'emotion_detection_project', 'emotion_model.h5')
        )
        _models['cv2'] = cv2
        print("Emotion loaded")
    except Exception as e:
        print(f"Emotion error: {e}")

@app.route('/api/emotion', methods=['POST'])
def api_emotion():
    if not TF_AVAILABLE:
        return _no_tf()
    m = load_model_if_needed('emotion', load_emotion)
    cv2 = get('cv2')
    if m is None:
        return jsonify({'error': 'Model not loaded'}), 500
    file = request.files.get('file')
    if not file:
        return jsonify({'error': 'No file'}), 400
    data = np.frombuffer(file.read(), np.uint8)
    img_gray = cv2.imdecode(data, cv2.IMREAD_GRAYSCALE)
    if img_gray is None:
        return jsonify({'error': 'Invalid image'}), 400
    img_gray = cv2.resize(img_gray, (48, 48)).reshape(1, 48, 48, 1) / 255.0
    preds = m.predict(img_gray)
    emotion = EMOTIONS[int(np.argmax(preds))]
    conf = float(np.max(preds))
    return jsonify({'emotion': emotion, 'confidence': round(conf * 100, 2)})

# ══════════════════════════════════════════════
# EXP 6 — Sentiment
# ══════════════════════════════════════════════
def load_sentiment():
    if not TF_AVAILABLE:
        return
    try:
        from tensorflow.keras.models import load_model as km
        from tensorflow.keras.datasets import imdb
        _models['sentiment'] = km(
            os.path.join(ROOT, 'EXP 6 Sentiment Analysis - Copy', 'imdb_rnn_model (1).h5'),
            compile=False
        )
        try:
            _models['imdb_idx'] = imdb.get_word_index()
        except Exception:
            _models['imdb_idx'] = {}
        print("Sentiment loaded")
    except Exception as e:
        print(f"Sentiment error: {e}")

@app.route('/api/sentiment', methods=['POST'])
def api_sentiment():
    if not TF_AVAILABLE:
        return _no_tf()
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    m = load_model_if_needed('sentiment', load_sentiment)
    wi = get('imdb_idx') or {}
    if m is None:
        return jsonify({'error': 'Model not loaded'}), 500
    data = request.get_json()
    text = data.get('text', '').strip()
    if not text:
        return jsonify({'error': 'No text'}), 400
    text = re.sub(r'[^a-z0-9\s]', ' ', text.lower()).strip()
    seq = [min(wi.get(w, 0) + 3, 9999) for w in text.split()]
    padded = pad_sequences([seq], maxlen=500, padding='pre').astype(np.int32)
    score = float(m.predict(padded, verbose=0).flatten()[0])
    score = max(0.0, min(1.0, score))
    sentiment = 'POSITIVE' if score >= 0.5 else 'NEGATIVE'
    conf = score if sentiment == 'POSITIVE' else 1 - score
    return jsonify({'sentiment': sentiment, 'confidence': round(conf * 100, 2)})

# ══════════════════════════════════════════════
# EXP 7 — Image Captioning
# ══════════════════════════════════════════════
def load_caption():
    if not TF_AVAILABLE:
        return
    try:
        from tensorflow.keras.applications import VGG16, MobileNetV2
        from tensorflow.keras.applications.vgg16 import preprocess_input as vgg_pre
        from tensorflow.keras.applications.mobilenet_v2 import preprocess_input as mv2_pre
        from tensorflow.keras.applications.mobilenet_v2 import decode_predictions
        _models['vgg16'] = VGG16(weights='imagenet', include_top=False, pooling='avg')
        _models['mobilenet'] = MobileNetV2(weights='imagenet', include_top=True)
        _models['vgg_pre'] = vgg_pre
        _models['mv2_pre'] = mv2_pre
        _models['decode_preds'] = decode_predictions
        print("Captioning loaded")
    except Exception as e:
        print(f"Captioning error: {e}")

@app.route('/api/caption', methods=['POST'])
def api_caption():
    if not TF_AVAILABLE:
        return _no_tf()
    from tensorflow.keras.preprocessing.image import img_to_array
    load_model_if_needed('vgg16', load_caption)
    vgg = get('vgg16')
    mob = get('mobilenet')
    vgg_pre = get('vgg_pre')
    mv2_pre = get('mv2_pre')
    decode = get('decode_preds')
    if vgg is None:
        return jsonify({'error': 'Model not loaded'}), 500
    file = request.files.get('image')
    if not file:
        return jsonify({'error': 'No file'}), 400
    pil = Image.open(io.BytesIO(file.read())).convert('RGB')
    arr = img_to_array(pil.resize((224, 224)))
    arr = np.expand_dims(arr, 0)
    top = decode(mob.predict(mv2_pre(arr.copy()), verbose=0), top=5)[0]
    objects = [(lbl.replace('_', ' '), sc) for _, lbl, sc in top if sc > 0.03]
    feat = vgg.predict(vgg_pre(arr.copy()), verbose=0)[0]
    px = np.array(pil.resize((64, 64))) / 255.0
    px = px.reshape(-1, 3)
    r, g, b = px[:, 0].mean(), px[:, 1].mean(), px[:, 2].mean()
    skin = ((px[:, 0] > 0.4) & (px[:, 0] > px[:, 1]) & (px[:, 1] > px[:, 2])).mean()
    w, h = pil.size
    is_portrait = (w / h < 1.2) and (skin > 0.15)
    detail = 'detailed' if feat.std() > 0.5 else 'clear' if feat.std() > 0.25 else 'simple'
    person_hints = {'suit', 'tie', 'lab coat', 'jersey', 'shirt', 'jacket', 'dress',
                    'gown', 'uniform', 'coat', 'sweatshirt', 'cardigan', 'sunglasses', 'mask'}
    has_person = any(any(ph in lbl for ph in person_hints) for lbl, _ in objects)
    if is_portrait or has_person:
        clothing = [lbl for lbl, _ in objects if any(ph in lbl for ph in person_hints)]
        caption = f"A {detail} portrait of a person"
        if clothing:
            caption += f" wearing a {clothing[0]}"
        other = [lbl for lbl, _ in objects if not any(ph in lbl for ph in person_hints)]
        if other:
            caption += f", with {other[0]} in the background"
    elif objects:
        lbls = [lbl for lbl, _ in objects]
        caption = f"A {detail} image showing a {lbls[0]}"
        if len(lbls) >= 2:
            caption += f" and a {lbls[1]}"
        if len(lbls) >= 3:
            caption += f", with {lbls[2]} visible"
    else:
        caption = (f"A {detail} scene with green vegetation."
                   if g > r and g > b else f"A {detail} scene captured in the image.")
    caption += '.'
    buf = io.BytesIO()
    pil.save(buf, 'JPEG')
    return jsonify({
        'caption': caption,
        'image': 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
    })

# ══════════════════════════════════════════════
# EXP 8 — POS Tagging
# ══════════════════════════════════════════════
TAG_DESC = {
    'CC': 'Coordinating conjunction', 'CD': 'Cardinal number', 'DT': 'Determiner',
    'IN': 'Preposition', 'JJ': 'Adjective', 'JJR': 'Adj. comparative',
    'JJS': 'Adj. superlative', 'MD': 'Modal', 'NN': 'Noun', 'NNS': 'Noun plural',
    'NNP': 'Proper noun', 'NNPS': 'Proper noun plural', 'PRP': 'Personal pronoun',
    'PRP$': 'Possessive pronoun', 'RB': 'Adverb', 'TO': 'to',
    'UH': 'Interjection', 'VB': 'Verb base', 'VBD': 'Verb past',
    'VBG': 'Verb gerund', 'VBN': 'Verb past participle', 'VBP': 'Verb present',
    'VBZ': 'Verb 3rd person', 'WDT': 'Wh-determiner', 'WP': 'Wh-pronoun',
    'WRB': 'Wh-adverb', '.': 'Punctuation', ',': 'Comma'
}

def load_pos():
    if not TF_AVAILABLE:
        return
    try:
        from tensorflow.keras.models import load_model as km
        pos_dir = os.path.join(ROOT, 'EXP 8 POS')
        _models['pos'] = km(os.path.join(pos_dir, 'pos_model.h5'))
        with open(os.path.join(pos_dir, 'word_index.pkl'), 'rb') as f:
            _models['pos_widx'] = pickle.load(f)
        with open(os.path.join(pos_dir, 'tag_index.pkl'), 'rb') as f:
            ti = pickle.load(f)
            _models['pos_tidx'] = {v: k for k, v in ti.items()}
        print("POS loaded")
    except Exception as e:
        print(f"POS error: {e}")

@app.route('/api/pos', methods=['POST'])
def api_pos():
    if not TF_AVAILABLE:
        return _no_tf()
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    m = load_model_if_needed('pos', load_pos)
    wi = get('pos_widx')
    ti = get('pos_tidx')
    if m is None:
        return jsonify({'error': 'Model not loaded'}), 500
    data = request.get_json()
    sentence = data.get('sentence', '').strip()
    if not sentence:
        return jsonify({'error': 'No sentence'}), 400
    tokens = sentence.split()
    seq = [wi.get(w.lower(), 1) for w in tokens]
    padded = pad_sequences([seq], maxlen=50, padding='post', value=0)
    preds = m.predict(padded, verbose=0)[0]
    result = []
    for i, tok in enumerate(tokens):
        tag = ti.get(int(np.argmax(preds[i])), 'NN')
        if tag == '<PAD>':
            tag = 'NN'
        result.append({
            'word': tok,
            'tag': tag,
            'description': TAG_DESC.get(tag, tag),
            'confidence': round(float(np.max(preds[i])) * 100, 1)
        })
    return jsonify({'tokens': result})

# ══════════════════════════════════════════════
# EXP 9 — LSTM Next Word
# ══════════════════════════════════════════════
def load_lstm():
    if not TF_AVAILABLE:
        return
    try:
        from tensorflow.keras.models import load_model as km
        _models['lstm'] = km(os.path.join(ROOT, 'EXP 9 lstm', 'LSTM_model.h5'))
        for fname in ('tokenizer.pickle', 'tokenizer.pkl'):
            p = os.path.join(ROOT, 'EXP 9 lstm', fname)
            if os.path.exists(p):
                with open(p, 'rb') as f:
                    _models['lstm_tok'] = pickle.load(f)
                break
        print("LSTM loaded")
    except Exception as e:
        print(f"LSTM error: {e}")

@app.route('/api/lstm', methods=['POST'])
def api_lstm():
    if not TF_AVAILABLE:
        return _no_tf()
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    m = load_model_if_needed('lstm', load_lstm)
    tok = get('lstm_tok')
    if m is None:
        return jsonify({'error': 'Model not loaded'}), 500
    data = request.get_json()
    text = data.get('text', '').strip()
    n = int(data.get('num_words', 5))
    if not text:
        return jsonify({'error': 'No text'}), 400
    maxlen = m.input_shape[1]
    words = []
    cur = text
    for _ in range(n):
        seq = pad_sequences([tok.texts_to_sequences([cur])[0]], maxlen=maxlen, padding='pre')
        idx = int(np.argmax(m.predict(seq, verbose=0)))
        word = next((w for w, i in tok.word_index.items() if i == idx), '[?]')
        words.append(word)
        cur += ' ' + word
    return jsonify({'predictions': words, 'full_text': cur})

# ══════════════════════════════════════════════
# EXP 10 — SMS Spam (GRU)
# ══════════════════════════════════════════════
def load_gru():
    if not TF_AVAILABLE:
        return
    try:
        from tensorflow.keras.models import load_model as km
        gru_path = os.path.join(ROOT, 'EXP 10 SMS', 'gru_model.keras')
        if not os.path.exists(gru_path):
            gru_path = os.path.join(ROOT, 'EXP 10 SMS', 'GRU_Spam_Detector (1).h5')
        _models['gru'] = km(gru_path)
        with open(os.path.join(ROOT, 'EXP 10 SMS', 'GRU_Tokenizer.pkl'), 'rb') as f:
            _models['gru_tok'] = pickle.load(f)
        _models['gru_maxlen'] = _models['gru'].input_shape[1]
        print("GRU loaded")
    except Exception as e:
        print(f"GRU error: {e}")

@app.route('/api/sms', methods=['POST'])
def api_sms():
    if not TF_AVAILABLE:
        return _no_tf()
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    m = load_model_if_needed('gru', load_gru)
    tok = get('gru_tok')
    maxlen = get('gru_maxlen') or 100
    if m is None:
        return jsonify({'error': 'Model not loaded'}), 500
    data = request.get_json()
    sms = data.get('sms', '').strip()
    if not sms:
        return jsonify({'error': 'No SMS'}), 400
    text = re.sub(r'[^a-z0-9\s]', ' ', sms.lower()).strip()
    seq = tok.texts_to_sequences([text])
    padded = pad_sequences(seq, maxlen=maxlen, padding='pre', truncating='pre')
    score = float(m.predict(padded, verbose=0).flatten()[0])
    label = 'SPAM' if score >= 0.5 else 'HAM'
    conf = score if label == 'SPAM' else 1 - score
    return jsonify({'label': label, 'confidence': round(conf * 100, 2), 'sms': sms[:120]})

# ══════════════════════════════════════════════
# EXP 12 — English → Hindi Translation (Seq2Seq LSTM)
# ══════════════════════════════════════════════
def load_translation():
    if not TF_AVAILABLE:
        return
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
        print("Translation model loaded")
    except Exception as e:
        import traceback
        print(f"Translation error: {e}")
        traceback.print_exc()

def _do_translate(text):
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    
    # Dictionary fallback for common phrases
    PHRASE_DICT = {
        'hello': 'नमस्ते',
        'hi': 'नमस्ते',
        'thank you': 'धन्यवाद',
        'thanks': 'धन्यवाद',
        'good morning': 'सुप्रभात',
        'good night': 'शुभ रात्रि',
        'good evening': 'शुभ संध्या',
        'goodbye': 'अलविदा',
        'bye': 'अलविदा',
        'how are you': 'आप कैसे हैं',
        'i am fine': 'मैं ठीक हूँ',
        'yes': 'हाँ',
        'no': 'नहीं',
        'please': 'कृपया',
        'sorry': 'माफ करना',
        'excuse me': 'माफ कीजिए',
        'what is your name': 'आपका नाम क्या है',
        'my name is': 'मेरा नाम है',
        'i love you': 'मैं तुमसे प्यार करता हूँ',
        'where are you': 'आप कहाँ हैं',
        'i am hungry': 'मुझे भूख लगी है',
        'water please': 'पानी दीजिए',
        'help me': 'मेरी मदद करो',
        'i am happy': 'मैं खुश हूँ',
        'i am sad': 'मैं उदास हूँ',
        'see you tomorrow': 'कल मिलते हैं',
        'good luck': 'शुभकामनाएं',
        'take care': 'अपना ख्याल रखना',
    }
    
    # Check dictionary first
    text_lower = text.lower().strip()
    if text_lower in PHRASE_DICT:
        return PHRASE_DICT[text_lower]
    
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

@app.route('/api/translate', methods=['POST'])
def api_translate():
    if not TF_AVAILABLE:
        return _no_tf()
    load_model_if_needed('enc12', load_translation)
    if get('enc12') is None:
        return jsonify({'error': 'Model not loaded'}), 500
    data = request.get_json()
    text = (data or {}).get('text', '').strip()
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    if len(text) > 200:
        return jsonify({'error': 'Text too long (max 200 chars)'}), 400
    translation = _do_translate(text)
    if not translation:
        return jsonify({'error': 'Could not translate — try a simpler phrase'}), 400
    return jsonify({'input': text, 'translation': translation, 'direction': 'English → Hindi'})

# ══════════════════════════════════════════════
# EXP 11 — Resume Analyzer (Fast TF-IDF model, BERT fallback)
# ══════════════════════════════════════════════
CATEGORY_SKILLS = {
    'Data Scientist':    ['Python', 'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch',
                          'Pandas', 'NumPy', 'Scikit-learn', 'SQL', 'Statistics'],
    'Web Developer':     ['HTML', 'CSS', 'JavaScript', 'React', 'Angular', 'Vue.js',
                          'Node.js', 'Express', 'MongoDB', 'REST API'],
    'Android Developer': ['Java', 'Kotlin', 'Android Studio', 'XML', 'SQLite',
                          'Firebase', 'REST API', 'Material Design'],
    'HR':                ['Recruitment', 'Talent Acquisition', 'Employee Relations',
                          'Performance Management', 'HRIS', 'Payroll', 'Training'],
    'DevOps Engineer':   ['Docker', 'Kubernetes', 'Jenkins', 'CI/CD', 'AWS',
                          'Azure', 'Linux', 'Terraform', 'Ansible'],
    'UI/UX Designer':    ['Figma', 'Adobe XD', 'Sketch', 'Wireframing',
                          'Prototyping', 'User Research', 'Usability Testing'],
    'Java Developer':    ['Java', 'Spring Boot', 'Hibernate', 'Maven',
                          'JUnit', 'REST API', 'Microservices', 'SQL'],
    'Python Developer':  ['Python', 'Django', 'Flask', 'FastAPI',
                          'REST API', 'PostgreSQL', 'MongoDB', 'Docker'],
    'Business Analyst':  ['Requirements Analysis', 'SQL', 'Excel',
                          'Power BI', 'Tableau', 'JIRA', 'Agile'],
    'Network Engineer':  ['Cisco', 'Routing', 'Switching', 'TCP/IP',
                          'Firewall', 'VPN', 'Network Security', 'CCNA']
}

def load_resume():
    """Load fast TF-IDF model (127 KB, <0.1s). Falls back to BERT if not found."""
    resume_dir = os.path.join(ROOT, 'EXP11')
    fast_path = os.path.join(resume_dir, 'fast_model.pkl')

    # ── Fast path: TF-IDF + LogReg ──
    if os.path.exists(fast_path):
        try:
            with open(fast_path, 'rb') as f:
                bundle = pickle.load(f)
            _models['resume_pipeline'] = bundle['pipeline']
            _models['resume_enc']      = bundle['label_encoder']
            _models['resume_mode']     = 'fast'
            print("Resume Analyzer loaded (fast TF-IDF mode)")
            return
        except Exception as e:
            print(f"Fast model load failed: {e}, trying BERT...")

    # ── Slow path: BERT (only if torch available) ──
    if not TORCH_AVAILABLE:
        print("Resume: BERT skipped (torch not available)")
        return
    try:
        import torch
        from transformers import BertTokenizer, BertForSequenceClassification
        _models['resume_tok'] = BertTokenizer.from_pretrained(
            os.path.join(resume_dir, 'bert_resume_tokenizer'))
        _models['resume_model'] = BertForSequenceClassification.from_pretrained(
            os.path.join(resume_dir, 'bert_resume_classifier'))
        _models['resume_model'].eval()
        with open(os.path.join(resume_dir, 'label_encoder.pkl'), 'rb') as f:
            _models['resume_enc'] = pickle.load(f)
        _models['resume_mode'] = 'bert'
        print("Resume Analyzer loaded (BERT mode)")
    except Exception as e:
        print(f"Resume error: {e}")

def _extract_pdf(file_bytes):
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text = "".join(page.get_text() for page in doc)
        doc.close()
        return text.strip() or None
    except Exception:
        return None

def _extract_docx(file_bytes):
    try:
        import docx
        doc = docx.Document(io.BytesIO(file_bytes))
        return "\n".join(p.text for p in doc.paragraphs).strip() or None
    except Exception:
        return None

def _extract_skills(text):
    text_lower = text.lower()
    found = []
    seen = set()
    for skills in CATEGORY_SKILLS.values():
        for skill in skills:
            if skill not in seen and skill.lower() in text_lower:
                found.append(skill)
                seen.add(skill)
    return found

def _resume_score(text, found_skills, category):
    score = 50
    wc = len(text.split())
    score += 10 if wc > 200 else 5 if wc > 100 else 0
    required = CATEGORY_SKILLS.get(category, [])
    if required:
        score += int((len(found_skills) / len(required)) * 30)
    sections = ['experience', 'education', 'skills', 'projects']
    tl = text.lower()
    score += (sum(1 for s in sections if s in tl) / len(sections)) * 10
    return round(min(score, 100), 1)

@app.route('/api/resume', methods=['POST'])
def api_resume():
    # Trigger load — fast model preferred, BERT fallback
    load_model_if_needed('resume_enc', load_resume)
    enc  = get('resume_enc')
    mode = get('resume_mode')
    if enc is None:
        return jsonify({'error': 'Model not loaded'}), 500

    # ── Parse input ──
    text = None
    if 'file' in request.files:
        file = request.files['file']
        if not file.filename:
            return jsonify({'error': 'No file selected'}), 400
        raw = file.read()
        fname = file.filename.lower()
        if fname.endswith('.pdf'):
            text = _extract_pdf(raw)
        elif fname.endswith('.docx'):
            text = _extract_docx(raw)
        else:
            return jsonify({'error': 'Use PDF or DOCX'}), 400
        if not text:
            return jsonify({'error': 'Could not extract text from file'}), 400
    elif request.is_json and 'text' in request.json:
        text = request.json['text']
    else:
        return jsonify({'error': 'No file or text provided'}), 400

    text = re.sub(r'\s+', ' ', text.strip())
    if len(text) < 50:
        return jsonify({'error': 'Resume text too short (min 50 chars)'}), 400

    # ── Predict ──
    if mode == 'fast':
        pipeline = get('resume_pipeline')
        probs    = pipeline.predict_proba([text])[0]
        classes  = enc.classes_
        pred_idx   = int(probs.argmax())
        confidence = round(float(probs[pred_idx]) * 100, 2)
        top3_idx   = probs.argsort()[-3:][::-1]
        top3       = [{'role': classes[i], 'confidence': round(float(probs[i]) * 100, 2)}
                      for i in top3_idx]
        category   = classes[pred_idx]
    else:
        # BERT fallback
        if not TORCH_AVAILABLE:
            return jsonify({'error': 'PyTorch not available in hosted demo. Run locally for BERT inference.'}), 503
        import torch
        m   = get('resume_model')
        tok = get('resume_tok')
        inputs = tok(text, padding=True, truncation=True, max_length=512, return_tensors='pt')
        with torch.no_grad():
            probs = torch.nn.functional.softmax(m(**inputs).logits, dim=1)[0].numpy()
        pred_idx   = int(probs.argmax())
        confidence = round(float(probs[pred_idx]) * 100, 2)
        top3_idx   = probs.argsort()[-3:][::-1]
        top3       = [{'role': enc.inverse_transform([i])[0],
                       'confidence': round(float(probs[i]) * 100, 2)} for i in top3_idx]
        category   = enc.inverse_transform([pred_idx])[0]

    found   = _extract_skills(text)
    missing = list(set(CATEGORY_SKILLS.get(category, [])) - set(found))[:5]
    r_score = _resume_score(text, found, category)
    ats     = round(min(r_score + 5, 100), 1)

    return jsonify({
        'predicted_role': category,
        'confidence':     confidence,
        'top_3_roles':    top3,
        'found_skills':   found[:12],
        'missing_skills': missing,
        'resume_score':   r_score,
        'ats_score':      ats,
        'model_used':     mode,
        'summary': (f"Resume aligns with {category} role. "
                    f"{len(found)} relevant skills identified."),
        'recommendations': [
            f"Add more {category}-specific projects to your resume",
            f"Highlight experience with: {', '.join(missing[:3]) if missing else 'all key skills covered'}",
            "Quantify achievements with metrics and numbers",
            "Use clear section headers for ATS compatibility"
        ]
    })

# ══════════════════════════════════════════════
# Error handlers
# ══════════════════════════════════════════════
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    print("\n" + "="*50)
    print("Deep Learning Lab - 3D Portal")
    print("Server: http://localhost:5000")
    print("="*50 + "\n")
    app.run(debug=False, host='0.0.0.0', port=5000)
