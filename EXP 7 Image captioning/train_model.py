"""
EXP 7 — Train Image Captioning Model from Scratch
Architecture: VGG16 (encoder) + LSTM (decoder)
Dataset: Flickr8k (downloaded automatically via Kaggle API or direct URL)

Run this ONCE to train and save:
    python train_model.py

Outputs:
    image_captioning_model.h5
    tokenizer.pkl
"""

import os, re, pickle, string, zipfile, urllib.request
import numpy as np
from PIL import Image
from tqdm import tqdm

import tensorflow as tf
from tensorflow.keras.applications import VGG16
from tensorflow.keras.applications.vgg16 import preprocess_input
from tensorflow.keras.preprocessing.image import img_to_array
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.models import Model
from tensorflow.keras.layers import (
    Input, Dense, LSTM, Embedding, Dropout, Add
)
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping

BASE = os.path.dirname(os.path.abspath(__file__))

# ── Paths ──
DATA_DIR      = os.path.join(BASE, 'flickr8k_data')
IMAGES_DIR    = os.path.join(DATA_DIR, 'Images')
CAPTIONS_FILE = os.path.join(DATA_DIR, 'captions.txt')
FEATURES_FILE = os.path.join(BASE, 'features.pkl')
TOKENIZER_OUT = os.path.join(BASE, 'caption_tokenizer.pkl')
MODEL_OUT     = os.path.join(BASE, 'caption_model_trained.h5')

EMBED_DIM  = 256
LSTM_UNITS = 256
MAX_LEN    = 34
VOCAB_SIZE = 5000   # top-N words
EPOCHS     = 20
BATCH_SIZE = 64


# ════════════════════════════════════════════
# 1. Download Flickr8k
# ════════════════════════════════════════════
def download_flickr8k():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(IMAGES_DIR, exist_ok=True)

    # Try Kaggle API first
    if not os.path.exists(CAPTIONS_FILE):
        try:
            import kaggle
            print("Downloading Flickr8k via Kaggle API...")
            kaggle.api.dataset_download_files(
                'adityajn105/flickr8k', path=DATA_DIR, unzip=True)
            print("Flickr8k downloaded.")
            return
        except Exception as e:
            print(f"Kaggle API not available ({e}).")

    # Manual fallback instructions
    if not os.path.exists(CAPTIONS_FILE):
        print("\n" + "="*60)
        print("MANUAL DOWNLOAD REQUIRED")
        print("="*60)
        print("1. Go to: https://www.kaggle.com/datasets/adityajn105/flickr8k")
        print("2. Download and extract to:")
        print(f"   {DATA_DIR}")
        print("Expected structure:")
        print(f"   {IMAGES_DIR}/  (8091 .jpg files)")
        print(f"   {CAPTIONS_FILE}")
        print("="*60)
        print("\nOR set up Kaggle API:")
        print("  pip install kaggle")
        print("  Place kaggle.json in ~/.kaggle/")
        print("  Then re-run this script.")
        raise FileNotFoundError("Flickr8k dataset not found. See instructions above.")


# ════════════════════════════════════════════
# 2. Load & clean captions
# ════════════════════════════════════════════
def load_captions(filepath):
    """Returns dict: {image_id: [caption1, caption2, ...]}"""
    captions = {}
    with open(filepath, 'r', encoding='utf-8') as f:
        next(f)   # skip header
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(',', 1)
            if len(parts) != 2:
                continue
            img_id, caption = parts
            img_id = img_id.strip()
            caption = caption.strip()
            if img_id not in captions:
                captions[img_id] = []
            captions[img_id].append(caption)
    return captions


def clean_caption(caption):
    caption = caption.lower()
    caption = caption.translate(str.maketrans('', '', string.punctuation))
    caption = re.sub(r'\s+', ' ', caption).strip()
    caption = 'startseq ' + caption + ' endseq'
    return caption


def clean_all_captions(captions):
    cleaned = {}
    for img_id, caps in captions.items():
        cleaned[img_id] = [clean_caption(c) for c in caps]
    return cleaned


# ════════════════════════════════════════════
# 3. Extract VGG16 features
# ════════════════════════════════════════════
def extract_all_features(images_dir, captions):
    if os.path.exists(FEATURES_FILE):
        print("Loading cached features...")
        with open(FEATURES_FILE, 'rb') as f:
            return pickle.load(f)

    print("Extracting VGG16 features (this takes a few minutes)...")
    vgg = VGG16(weights='imagenet', include_top=False, pooling='avg')

    features = {}
    img_ids  = list(captions.keys())

    for img_id in tqdm(img_ids, desc="Extracting"):
        img_path = os.path.join(images_dir, img_id)
        if not os.path.exists(img_path):
            continue
        try:
            img = Image.open(img_path).convert('RGB').resize((224, 224))
            arr = img_to_array(img)
            arr = np.expand_dims(arr, axis=0)
            arr = preprocess_input(arr)
            feat = vgg.predict(arr, verbose=0)
            features[img_id] = feat[0]   # (512,)
        except Exception:
            pass

    with open(FEATURES_FILE, 'wb') as f:
        pickle.dump(features, f)
    print(f"Features saved: {len(features)} images")
    return features


# ════════════════════════════════════════════
# 4. Build tokenizer
# ════════════════════════════════════════════
def build_tokenizer(captions):
    all_captions = [cap for caps in captions.values() for cap in caps]
    tok = Tokenizer(num_words=VOCAB_SIZE, oov_token='<unk>')
    tok.fit_on_texts(all_captions)
    with open(TOKENIZER_OUT, 'wb') as f:
        pickle.dump(tok, f)
    print(f"Tokenizer saved — vocab: {len(tok.word_index)}")
    return tok


# ════════════════════════════════════════════
# 5. Data generator
# ════════════════════════════════════════════
def data_generator(captions, features, tokenizer, max_len, vocab_size, batch_size):
    img_ids = list(captions.keys())
    while True:
        np.random.shuffle(img_ids)
        X1, X2, y = [], [], []
        for img_id in img_ids:
            if img_id not in features:
                continue
            feat = features[img_id]
            for cap in captions[img_id]:
                seq = tokenizer.texts_to_sequences([cap])[0]
                for i in range(1, len(seq)):
                    in_seq  = pad_sequences([seq[:i]], maxlen=max_len)[0]
                    out_seq = to_categorical([seq[i]], num_classes=vocab_size)[0]
                    X1.append(feat)
                    X2.append(in_seq)
                    y.append(out_seq)
                    if len(X1) == batch_size:
                        yield ([np.array(X1), np.array(X2)], np.array(y))
                        X1, X2, y = [], [], []


# ════════════════════════════════════════════
# 6. Build model
# ════════════════════════════════════════════
def build_model(vocab_size, max_len, embed_dim=256, lstm_units=256):
    # Image feature branch
    img_input  = Input(shape=(512,), name='image_features')
    img_dense  = Dense(embed_dim, activation='relu')(img_input)
    img_drop   = Dropout(0.4)(img_dense)

    # Caption sequence branch
    cap_input  = Input(shape=(max_len,), name='caption_sequence')
    cap_embed  = Embedding(vocab_size, embed_dim, mask_zero=True)(cap_input)
    cap_lstm   = LSTM(lstm_units)(cap_embed)
    cap_drop   = Dropout(0.4)(cap_lstm)

    # Merge
    merged     = Add()([img_drop, cap_drop])
    merged     = Dense(embed_dim, activation='relu')(merged)
    output     = Dense(vocab_size, activation='softmax')(merged)

    model = Model(inputs=[img_input, cap_input], outputs=output)
    model.compile(loss='categorical_crossentropy', optimizer='adam')
    model.summary()
    return model


# ════════════════════════════════════════════
# 7. Train
# ════════════════════════════════════════════
def train():
    download_flickr8k()

    print("\nLoading captions...")
    raw_captions     = load_captions(CAPTIONS_FILE)
    cleaned_captions = clean_all_captions(raw_captions)
    print(f"Loaded captions for {len(cleaned_captions)} images")

    features  = extract_all_features(IMAGES_DIR, cleaned_captions)
    tokenizer = build_tokenizer(cleaned_captions)

    # Only keep images that have features
    available = {k: v for k, v in cleaned_captions.items() if k in features}
    print(f"Training on {len(available)} images")

    # Count steps per epoch
    total_samples = sum(
        sum(len(tokenizer.texts_to_sequences([cap])[0]) - 1
            for cap in caps)
        for caps in available.values()
    )
    steps = max(1, total_samples // BATCH_SIZE)
    print(f"Steps per epoch: {steps}")

    model = build_model(VOCAB_SIZE, MAX_LEN, EMBED_DIM, LSTM_UNITS)

    callbacks = [
        ModelCheckpoint(MODEL_OUT, monitor='loss', save_best_only=True, verbose=1),
        EarlyStopping(monitor='loss', patience=3, verbose=1)
    ]

    gen = data_generator(available, features, tokenizer, MAX_LEN, VOCAB_SIZE, BATCH_SIZE)

    print(f"\nTraining for up to {EPOCHS} epochs...")
    model.fit(gen, steps_per_epoch=steps, epochs=EPOCHS, callbacks=callbacks, verbose=1)

    print(f"\nModel saved to: {MODEL_OUT}")
    print(f"Tokenizer saved to: {TOKENIZER_OUT}")
    print("\nDone! Now run: python app.py")


if __name__ == '__main__':
    train()
