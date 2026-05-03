# EXP 12: English → Hindi Neural Machine Translation

## Overview
Seq2Seq LSTM model with attention for translating English phrases to Hindi.

## Files
- `enc_model.keras` - Encoder model (native Keras format)
- `dec_model.keras` - Decoder model (native Keras format)
- `translation_model.keras` - Full training model
- `tokenizer_eng.pkl` - English tokenizer
- `tokenizer_hin.pkl` - Hindi tokenizer
- `model_config.pkl` - Model configuration (vocab sizes, max lengths)
- `train_model.py` - Training script
- `test_translation.py` - Standalone test script

## Setup

### 1. Train the Model (if needed)
```bash
cd EXP12
python train_model.py
```

This will:
- Train on 95 English-Hindi sentence pairs
- Save models in `.keras` format (recommended)
- Save tokenizers and config
- Run quick translation tests

### 2. Test Standalone
```bash
python test_translation.py
```

### 3. Use in Portal
The model is automatically loaded by `DL_Portal/app.py` when accessed via:
```
POST /api/translate
{
  "text": "hello"
}
```

## Model Architecture
- **Encoder**: Embedding (128) → LSTM (256 units)
- **Decoder**: Embedding (128) → LSTM (256 units) → Dense (softmax)
- **Training**: 200 epochs, batch size 16
- **Vocab**: ~10K words each (English & Hindi)

## API Usage
```python
import requests

response = requests.post('http://localhost:5000/api/translate', 
                        json={'text': 'hello'})
print(response.json())
# {'input': 'hello', 'translation': 'नमस्ते', 'direction': 'English → Hindi'}
```

## Notes
- Models use native `.keras` format (TensorFlow 2.21+)
- Old `.h5` files may have compatibility issues
- Translation quality depends on training data size
- Current model trained on 95 phrase pairs
- For better results, increase training data and epochs

## Troubleshooting

### "Model not loaded" Error
1. Ensure `.keras` files exist (not just `.h5`)
2. Run `python train_model.py` to regenerate
3. Check TensorFlow version: `python -c "import tensorflow as tf; print(tf.__version__)"`
4. Verify files: `ls *.keras *.pkl`

### Poor Translation Quality
- Model needs more training data
- Increase epochs in `train_model.py`
- Add more sentence pairs to `PAIRS` list
- Consider using pre-trained embeddings

## Requirements
```
tensorflow>=2.21.0
keras
numpy
```
