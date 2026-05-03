"""
EXP 12: English → Hindi Neural Machine Translation
Seq2Seq LSTM with Attention

Run this ONCE to train and save the model.
Uses the existing tokenizer_eng.pkl and tokenizer_hin.pkl

Usage:
    python train_model.py

Output:
    translation_model.h5   — trained seq2seq model
    model_config.pkl       — max_len and vocab sizes
"""

import pickle
import numpy as np
import os

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

print("Loading tokenizers...")
with open('tokenizer_eng.pkl', 'rb') as f:
    tok_eng = pickle.load(f)
with open('tokenizer_hin.pkl', 'rb') as f:
    tok_hin = pickle.load(f)

# ── Parallel English-Hindi sentence pairs (training corpus) ──
PAIRS = [
    ("hello", "नमस्ते"),
    ("how are you", "आप कैसे हैं"),
    ("good morning", "सुप्रभात"),
    ("good night", "शुभ रात्रि"),
    ("thank you", "धन्यवाद"),
    ("what is your name", "आपका नाम क्या है"),
    ("my name is", "मेरा नाम है"),
    ("i am fine", "मैं ठीक हूँ"),
    ("where are you going", "आप कहाँ जा रहे हैं"),
    ("i love india", "मुझे भारत से प्यार है"),
    ("please help me", "कृपया मेरी मदद करें"),
    ("i am hungry", "मुझे भूख लगी है"),
    ("water please", "पानी दीजिए"),
    ("how much does it cost", "इसकी कीमत कितनी है"),
    ("i do not understand", "मुझे समझ नहीं आया"),
    ("speak slowly please", "कृपया धीरे बोलें"),
    ("where is the hospital", "अस्पताल कहाँ है"),
    ("i need a doctor", "मुझे डॉक्टर की जरूरत है"),
    ("call the police", "पुलिस को बुलाओ"),
    ("i am lost", "मैं खो गया हूँ"),
    ("what time is it", "अभी क्या समय है"),
    ("today is monday", "आज सोमवार है"),
    ("the weather is nice", "मौसम अच्छा है"),
    ("i want to eat", "मुझे खाना खाना है"),
    ("this is delicious", "यह बहुत स्वादिष्ट है"),
    ("i am tired", "मैं थका हुआ हूँ"),
    ("let us go", "चलो चलते हैं"),
    ("come here", "यहाँ आओ"),
    ("sit down", "बैठ जाओ"),
    ("stand up", "खड़े हो जाओ"),
    ("open the door", "दरवाजा खोलो"),
    ("close the window", "खिड़की बंद करो"),
    ("turn on the light", "बत्ती जलाओ"),
    ("turn off the fan", "पंखा बंद करो"),
    ("i am going home", "मैं घर जा रहा हूँ"),
    ("she is beautiful", "वह सुंदर है"),
    ("he is tall", "वह लंबा है"),
    ("the book is on the table", "किताब मेज पर है"),
    ("i like cricket", "मुझे क्रिकेट पसंद है"),
    ("india is a great country", "भारत एक महान देश है"),
    ("i study every day", "मैं हर दिन पढ़ता हूँ"),
    ("she cooks food", "वह खाना बनाती है"),
    ("the train is late", "ट्रेन देर से आई है"),
    ("i want to sleep", "मुझे सोना है"),
    ("wake up early", "जल्दी उठो"),
    ("drink water", "पानी पियो"),
    ("eat your food", "अपना खाना खाओ"),
    ("do your homework", "अपना होमवर्क करो"),
    ("i am a student", "मैं एक छात्र हूँ"),
    ("he is a teacher", "वह एक शिक्षक हैं"),
    ("she is a doctor", "वह एक डॉक्टर हैं"),
    ("we are friends", "हम दोस्त हैं"),
    ("i miss you", "मुझे तुम्हारी याद आती है"),
    ("happy birthday", "जन्मदिन मुबारक"),
    ("congratulations", "बधाई हो"),
    ("sorry", "माफ करना"),
    ("excuse me", "माफ कीजिए"),
    ("yes", "हाँ"),
    ("no", "नहीं"),
    ("maybe", "शायद"),
    ("i do not know", "मुझे नहीं पता"),
    ("i know", "मुझे पता है"),
    ("this is my house", "यह मेरा घर है"),
    ("the sky is blue", "आसमान नीला है"),
    ("the sun is bright", "सूरज चमकीला है"),
    ("it is raining", "बारिश हो रही है"),
    ("it is very hot today", "आज बहुत गर्मी है"),
    ("winter is coming", "सर्दी आ रही है"),
    ("i love my family", "मुझे अपने परिवार से प्यार है"),
    ("my mother is kind", "मेरी माँ दयालु हैं"),
    ("my father works hard", "मेरे पिता कड़ी मेहनत करते हैं"),
    ("i have a sister", "मेरी एक बहन है"),
    ("i have a brother", "मेरा एक भाई है"),
    ("the dog is barking", "कुत्ता भौंक रहा है"),
    ("the cat is sleeping", "बिल्ली सो रही है"),
    ("i want to travel", "मैं यात्रा करना चाहता हूँ"),
    ("india is my country", "भारत मेरा देश है"),
    ("i speak hindi", "मैं हिंदी बोलता हूँ"),
    ("i speak english", "मैं अंग्रेजी बोलता हूँ"),
    ("please wait", "कृपया प्रतीक्षा करें"),
    ("i am coming", "मैं आ रहा हूँ"),
    ("see you tomorrow", "कल मिलते हैं"),
    ("good luck", "शुभकामनाएं"),
    ("take care", "अपना ख्याल रखना"),
    ("i am happy", "मैं खुश हूँ"),
    ("i am sad", "मैं उदास हूँ"),
    ("this is very good", "यह बहुत अच्छा है"),
    ("i want to learn", "मैं सीखना चाहता हूँ"),
    ("keep going", "आगे बढ़ते रहो"),
    ("never give up", "कभी हार मत मानो"),
    ("work hard", "कड़ी मेहनत करो"),
    ("be honest", "ईमानदार रहो"),
    ("respect everyone", "सबका सम्मान करो"),
    ("help others", "दूसरों की मदद करो"),
    ("be kind", "दयालु बनो"),
    ("stay positive", "सकारात्मक रहो"),
    ("dream big", "बड़े सपने देखो"),
    ("believe in yourself", "खुद पर विश्वास रखो"),
]

# ── Prepare sequences ──
START_TOKEN = '\t'
END_TOKEN   = '\n'

eng_texts = [p[0] for p in PAIRS]
hin_texts = [START_TOKEN + p[1] + END_TOKEN for p in PAIRS]
hin_target = [p[1] + END_TOKEN for p in PAIRS]

# Fit tokenizers on this data (extends existing vocab)
tok_eng.fit_on_texts(eng_texts)
tok_hin.fit_on_texts(hin_texts + hin_target)

# Save updated tokenizers
with open('tokenizer_eng.pkl', 'wb') as f:
    pickle.dump(tok_eng, f)
with open('tokenizer_hin.pkl', 'wb') as f:
    pickle.dump(tok_hin, f)

ENG_VOCAB = min(len(tok_eng.word_index) + 1, 10000)
HIN_VOCAB = min(len(tok_hin.word_index) + 1, 10000)
MAX_ENG   = max(len(s.split()) for s in eng_texts) + 2
MAX_HIN   = max(len(s) for s in hin_texts) + 2

print(f"Eng vocab: {ENG_VOCAB}, Hin vocab: {HIN_VOCAB}")
print(f"Max eng len: {MAX_ENG}, Max hin len: {MAX_HIN}")
print(f"Training pairs: {len(PAIRS)}")

# ── Encode ──
from tensorflow.keras.preprocessing.sequence import pad_sequences

enc_in  = pad_sequences(tok_eng.texts_to_sequences(eng_texts),
                        maxlen=MAX_ENG, padding='post')
dec_in  = pad_sequences(tok_hin.texts_to_sequences(hin_texts),
                        maxlen=MAX_HIN, padding='post')
dec_out_seqs = tok_hin.texts_to_sequences(hin_target)
dec_out_pad  = pad_sequences(dec_out_seqs, maxlen=MAX_HIN, padding='post')

# One-hot decoder output
dec_out = np.zeros((len(PAIRS), MAX_HIN, HIN_VOCAB), dtype='float32')
for i, seq in enumerate(dec_out_pad):
    for t, idx in enumerate(seq):
        if idx < HIN_VOCAB:
            dec_out[i, t, idx] = 1.0

# ── Build Seq2Seq model ──
from tensorflow.keras.models import Model
from tensorflow.keras.layers import (Input, Embedding, LSTM, Dense, Dropout)

EMBED_DIM  = 256
LSTM_UNITS = 512

# Encoder
enc_inputs  = Input(shape=(None,), name='enc_input')
enc_embed   = Embedding(ENG_VOCAB, EMBED_DIM, mask_zero=True, name='enc_embed')(enc_inputs)
enc_drop    = Dropout(0.3)(enc_embed)
_, state_h, state_c = LSTM(LSTM_UNITS, return_state=True, name='enc_lstm')(enc_drop)
enc_states  = [state_h, state_c]

# Decoder
dec_inputs  = Input(shape=(None,), name='dec_input')
dec_embed   = Embedding(HIN_VOCAB, EMBED_DIM, mask_zero=True, name='dec_embed')(dec_inputs)
dec_drop    = Dropout(0.3)(dec_embed)
dec_lstm    = LSTM(LSTM_UNITS, return_sequences=True, return_state=True, name='dec_lstm')
dec_out_seq, _, _ = dec_lstm(dec_drop, initial_state=enc_states)
dec_drop2   = Dropout(0.3)(dec_out_seq)
dec_dense   = Dense(HIN_VOCAB, activation='softmax', name='dec_dense')
dec_outputs = dec_dense(dec_drop2)

model = Model([enc_inputs, dec_inputs], dec_outputs)
model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
model.summary()

# ── Train ──
print("\nTraining...")
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

callbacks = [
    EarlyStopping(monitor='val_loss', patience=20, restore_best_weights=True),
    ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=10, min_lr=0.00001)
]

history = model.fit(
    [enc_in, dec_in], dec_out,
    batch_size=8,
    epochs=500,
    validation_split=0.1,
    callbacks=callbacks,
    verbose=1
)

final_acc = history.history['accuracy'][-1]
print(f"\nFinal training accuracy: {final_acc*100:.1f}%")

# ── Save full model ──
model.save('translation_model.keras')
print("Saved: translation_model.keras")

# ── Build inference models ──
# Encoder inference
enc_model = Model(enc_inputs, enc_states)

# Decoder inference
dec_state_h_in = Input(shape=(LSTM_UNITS,), name='dec_h_in')
dec_state_c_in = Input(shape=(LSTM_UNITS,), name='dec_c_in')
dec_states_in  = [dec_state_h_in, dec_state_c_in]

dec_emb2       = model.get_layer('dec_embed')(dec_inputs)
dec_out2, h2, c2 = model.get_layer('dec_lstm')(dec_emb2, initial_state=dec_states_in)
dec_out2       = model.get_layer('dec_dense')(dec_out2)
dec_model      = Model([dec_inputs] + dec_states_in, [dec_out2, h2, c2])

enc_model.save('enc_model.keras')
dec_model.save('dec_model.keras')
print("Saved: enc_model.keras, dec_model.keras")

# ── Save config ──
config = {
    'MAX_ENG':   MAX_ENG,
    'MAX_HIN':   MAX_HIN,
    'ENG_VOCAB': ENG_VOCAB,
    'HIN_VOCAB': HIN_VOCAB,
    'LSTM_UNITS': LSTM_UNITS,
    'START_TOKEN': START_TOKEN,
    'END_TOKEN':   END_TOKEN,
}
with open('model_config.pkl', 'wb') as f:
    pickle.dump(config, f)
print("Saved: model_config.pkl")

# ── Quick test ──
def translate(text):
    seq = pad_sequences(tok_eng.texts_to_sequences([text.lower()]),
                        maxlen=MAX_ENG, padding='post')
    states = enc_model.predict(seq, verbose=0)
    target = np.zeros((1, 1))
    target[0, 0] = tok_hin.word_index.get(START_TOKEN, 1)
    result = ''
    for _ in range(MAX_HIN):
        out, h, c = dec_model.predict([target] + states, verbose=0)
        idx = np.argmax(out[0, -1, :])
        word = tok_hin.index_word.get(idx, '')
        if word == END_TOKEN or word == '':
            break
        result += word
        target[0, 0] = idx
        states = [h, c]
    return result

print("\n=== Quick Translation Test ===")
tests = ["hello", "thank you", "good morning", "i am fine", "how are you"]
for t in tests:
    print(f"  {t:30s} → {translate(t)}")

print("\nDone! Model ready for the portal.")
