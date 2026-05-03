# 🏗️ Deep Learning Lab - Architecture Diagram

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                             │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                     Frontend Layer                          │ │
│  │                                                             │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │ │
│  │  │   index.html │  │experiment.html│  │   404.html   │    │ │
│  │  │   (Homepage) │  │  (Workspace)  │  │ (Error Page) │    │ │
│  │  └──────┬───────┘  └──────┬────────┘  └──────────────┘    │ │
│  │         │                  │                                │ │
│  │         └──────────┬───────┘                                │ │
│  │                    │                                        │ │
│  │         ┌──────────▼──────────┐                            │ │
│  │         │   JavaScript Layer   │                            │ │
│  │         │                      │                            │ │
│  │         │  • particles3d.js    │  ← 3D Particle System     │ │
│  │         │  • animations.js     │  ← UI Interactions        │ │
│  │         │  • Fetch API         │  ← HTTP Requests          │ │
│  │         └──────────┬───────────┘                            │ │
│  │                    │                                        │ │
│  │         ┌──────────▼──────────┐                            │ │
│  │         │     CSS Layer        │                            │ │
│  │         │                      │                            │ │
│  │         │  • styles.css        │  ← Animations             │ │
│  │         │  • Inline styles     │  ← 3D Effects             │ │
│  │         │  • Gradients         │  ← Visual Effects         │ │
│  │         └──────────────────────┘                            │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                  │
└────────────────────────┬─────────────────────────────────────────┘
                         │
                         │ HTTP/HTTPS
                         │ (REST API)
                         │
┌────────────────────────▼─────────────────────────────────────────┐
│                      FLASK SERVER                                 │
│                     (app.py - Port 5000)                          │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                    Route Layer                               │ │
│  │                                                              │ │
│  │  GET  /              → Homepage                             │ │
│  │  GET  /exp/<num>     → Experiment Workspace                 │ │
│  │  POST /api/mnist     → MNIST Classification                 │ │
│  │  POST /api/catdog    → Cat/Dog Classification               │ │
│  │  POST /api/emotion   → Emotion Detection                    │ │
│  │  POST /api/sentiment → Sentiment Analysis                   │ │
│  │  POST /api/caption   → Image Captioning                     │ │
│  │  POST /api/pos       → POS Tagging                          │ │
│  │  POST /api/lstm      → Next Word Prediction                 │ │
│  │  POST /api/sms       → Spam Detection                       │ │
│  │                                                              │ │
│  └──────────────────────────┬───────────────────────────────────┘ │
│                             │                                     │
│  ┌──────────────────────────▼───────────────────────────────────┐ │
│  │                  Processing Layer                            │ │
│  │                                                              │ │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐           │ │
│  │  │   Image    │  │    Text    │  │  Sequence  │           │ │
│  │  │ Processing │  │ Processing │  │ Processing │           │ │
│  │  │            │  │            │  │            │           │ │
│  │  │ • Pillow   │  │ • Regex    │  │ • Padding  │           │ │
│  │  │ • OpenCV   │  │ • Tokenize │  │ • Encoding │           │ │
│  │  │ • Resize   │  │ • Clean    │  │ • Sequence │           │ │
│  │  └────────────┘  └────────────┘  └────────────┘           │ │
│  │                                                              │ │
│  └──────────────────────────┬───────────────────────────────────┘ │
│                             │                                     │
│  ┌──────────────────────────▼───────────────────────────────────┐ │
│  │                    Model Layer                               │ │
│  │                  (Lazy Loading)                              │ │
│  │                                                              │ │
│  │  ┌─────────────────────────────────────────────────────────┐│ │
│  │  │              Model Registry (_models)                   ││ │
│  │  │                                                          ││ │
│  │  │  mnist        → ANNModel (1).pkl                        ││ │
│  │  │  catdog       → cat_dog_MobileNet.h5                    ││ │
│  │  │  emotion      → emotion_model.h5                        ││ │
│  │  │  sentiment    → imdb_rnn_model (1).h5                   ││ │
│  │  │  vgg16        → VGG16 (ImageNet)                        ││ │
│  │  │  mobilenet    → MobileNetV2 (ImageNet)                  ││ │
│  │  │  pos          → pos_model.h5                            ││ │
│  │  │  lstm         → LSTM_model.h5                           ││ │
│  │  │  gru          → gru_model.keras                         ││ │
│  │  │                                                          ││ │
│  │  │  + Tokenizers, Word Indices, Tag Indices               ││ │
│  │  └─────────────────────────────────────────────────────────┘│ │
│  │                                                              │ │
│  └──────────────────────────┬───────────────────────────────────┘ │
│                             │                                     │
│  ┌──────────────────────────▼───────────────────────────────────┐ │
│  │                 Inference Layer                              │ │
│  │                                                              │ │
│  │  model.predict(input_data)                                  │ │
│  │         │                                                    │ │
│  │         ├─→ Preprocessing                                   │ │
│  │         ├─→ Forward Pass                                    │ │
│  │         ├─→ Postprocessing                                  │ │
│  │         └─→ Return Results                                  │ │
│  │                                                              │ │
│  └──────────────────────────────────────────────────────────────┘ │
│                                                                   │
└───────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagram

### Image Classification Flow (EXP 2, 3, 4/5)

```
User Upload Image
      │
      ▼
┌─────────────┐
│   Browser   │
│  FormData   │
└──────┬──────┘
       │ POST /api/[endpoint]
       │ multipart/form-data
       ▼
┌─────────────┐
│    Flask    │
│   Server    │
└──────┬──────┘
       │
       ├─→ Read file bytes
       │
       ├─→ PIL.Image.open()
       │
       ├─→ Convert & Resize
       │   • RGB/Grayscale
       │   • Target size
       │
       ├─→ Normalize
       │   • /255.0
       │   • Preprocess
       │
       ├─→ Reshape
       │   • Add batch dim
       │   • (1, H, W, C)
       │
       ├─→ model.predict()
       │
       ├─→ Get prediction
       │   • argmax for class
       │   • max for confidence
       │
       └─→ Return JSON
           {
             "label": "Cat",
             "confidence": 92.3
           }
```

### Text Processing Flow (EXP 6, 8, 9, 10)

```
User Input Text
      │
      ▼
┌─────────────┐
│   Browser   │
│    JSON     │
└──────┬──────┘
       │ POST /api/[endpoint]
       │ application/json
       ▼
┌─────────────┐
│    Flask    │
│   Server    │
└──────┬──────┘
       │
       ├─→ Parse JSON
       │
       ├─→ Clean text
       │   • Lowercase
       │   • Remove special chars
       │   • Tokenize
       │
       ├─→ Convert to sequences
       │   • Word → Index
       │   • Using tokenizer
       │
       ├─→ Pad sequences
       │   • Fixed length
       │   • Pre/post padding
       │
       ├─→ model.predict()
       │
       ├─→ Decode output
       │   • Index → Word/Tag
       │   • Format results
       │
       └─→ Return JSON
           {
             "sentiment": "POSITIVE",
             "confidence": 94.2
           }
```

### Image Captioning Flow (EXP 7)

```
User Upload Image
      │
      ▼
┌─────────────────┐
│     Browser     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Flask Server   │
└────────┬────────┘
         │
         ├─→ Load image
         │
         ├─→ Resize to 224×224
         │
         ├─→ VGG16 Encoder
         │   │
         │   ├─→ Extract features
         │   │   • Conv layers
         │   │   • Pooling
         │   │   • Feature vector
         │   │
         │   └─→ Feature map
         │
         ├─→ MobileNetV2
         │   │
         │   └─→ Object detection
         │       • Top 5 objects
         │       • Confidence scores
         │
         ├─→ Color Analysis
         │   │
         │   └─→ Dominant colors
         │       • RGB values
         │       • Skin detection
         │
         ├─→ Caption Generation
         │   │
         │   ├─→ Combine features
         │   ├─→ Apply rules
         │   └─→ Format caption
         │
         └─→ Return JSON
             {
               "caption": "A detailed portrait...",
               "image": "data:image/jpeg;base64,..."
             }
```

## Component Interaction Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                        Frontend                               │
│                                                               │
│  ┌────────────┐      ┌────────────┐      ┌────────────┐    │
│  │            │      │            │      │            │    │
│  │  Canvas    │◄────►│ JavaScript │◄────►│    DOM     │    │
│  │ Particles  │      │  Events    │      │  Elements  │    │
│  │            │      │            │      │            │    │
│  └────────────┘      └──────┬─────┘      └────────────┘    │
│                             │                                │
└─────────────────────────────┼────────────────────────────────┘
                              │
                              │ Fetch API
                              │
┌─────────────────────────────▼────────────────────────────────┐
│                        Backend                                │
│                                                               │
│  ┌────────────┐      ┌────────────┐      ┌────────────┐    │
│  │            │      │            │      │            │    │
│  │   Flask    │◄────►│   Models   │◄────►│   Utils    │    │
│  │   Routes   │      │  Registry  │      │ Processors │    │
│  │            │      │            │      │            │    │
│  └────────────┘      └────────────┘      └────────────┘    │
│                                                               │
└───────────────────────────────────────────────────────────────┘
```

## Model Loading Sequence

```
Server Start
     │
     ▼
┌─────────────────┐
│  Import Flask   │
│  Import TF/Keras│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Initialize      │
│ _models = {}    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  load_all()     │
│                 │
│  Try loading:   │
│  ├─ MNIST       │
│  ├─ Cat/Dog     │
│  ├─ Emotion     │
│  ├─ Sentiment   │
│  ├─ VGG16       │
│  ├─ MobileNet   │
│  ├─ POS         │
│  ├─ LSTM        │
│  └─ GRU         │
│                 │
│  (Catch errors) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Models cached   │
│ in memory       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Server ready    │
│ Port 5000       │
└─────────────────┘
```

## Request/Response Cycle

```
┌─────────┐                                    ┌─────────┐
│         │  1. User Action (Upload/Type)     │         │
│ Browser │───────────────────────────────────►│  Flask  │
│         │                                    │         │
│         │  2. HTTP POST Request              │         │
│         │     • Endpoint: /api/[exp]         │         │
│         │     • Data: FormData/JSON          │         │
│         │                                    │         │
│         │                                    │  3. Process
│         │                                    │     • Parse
│         │                                    │     • Validate
│         │                                    │     • Preprocess
│         │                                    │         │
│         │                                    │  4. Inference
│         │                                    │     • Load model
│         │                                    │     • Predict
│         │                                    │     • Postprocess
│         │                                    │         │
│         │  5. HTTP Response (JSON)           │         │
│         │◄───────────────────────────────────│         │
│         │     {                              │         │
│         │       "result": "...",             │         │
│         │       "confidence": 95.2           │         │
│         │     }                              │         │
│         │                                    │         │
│  6. Update UI                                │         │
│     • Show results                           │         │
│     • Animate                                │         │
│     • Display confidence                     │         │
│         │                                    │         │
└─────────┘                                    └─────────┘
```

## File Dependencies

```
app.py
  │
  ├─► Flask
  ├─► flask_cors
  ├─► tensorflow
  ├─► numpy
  ├─► PIL (Pillow)
  ├─► opencv-python
  ├─► pickle
  ├─► re
  ├─► io
  └─► base64

index.html
  │
  ├─► Canvas API
  ├─► Fetch API
  ├─► Intersection Observer
  └─► CSS3 (inline)

experiment.html
  │
  ├─► Canvas API
  ├─► Fetch API
  ├─► FormData API
  └─► CSS3 (inline)

animations.js
  │
  ├─► DOM API
  ├─► Event Listeners
  └─► Intersection Observer

particles3d.js
  │
  ├─► Canvas 2D Context
  ├─► requestAnimationFrame
  └─► Math functions
```

## Deployment Architecture

```
Development:
┌──────────────┐
│   Localhost  │
│  Port 5000   │
│              │
│  • Debug ON  │
│  • Hot reload│
└──────────────┘

Production (Recommended):
┌──────────────────────────────────────┐
│           Reverse Proxy              │
│         (Nginx/Apache)               │
│                                      │
│  • SSL/TLS                           │
│  • Load balancing                    │
│  • Static file serving               │
└────────────┬─────────────────────────┘
             │
             ▼
┌──────────────────────────────────────┐
│         WSGI Server                  │
│      (Gunicorn/uWSGI)                │
│                                      │
│  • Multiple workers                  │
│  • Process management                │
└────────────┬─────────────────────────┘
             │
             ▼
┌──────────────────────────────────────┐
│         Flask Application            │
│                                      │
│  • Model serving                     │
│  • API endpoints                     │
└──────────────────────────────────────┘
```

## Memory Architecture

```
Server Memory Layout:

┌─────────────────────────────────────┐
│         Python Process              │
│                                     │
│  ┌───────────────────────────────┐ │
│  │      Flask Application        │ │
│  │         (~50 MB)              │ │
│  └───────────────────────────────┘ │
│                                     │
│  ┌───────────────────────────────┐ │
│  │      Model Registry           │ │
│  │                               │ │
│  │  • MNIST      (~5 MB)         │ │
│  │  • Cat/Dog    (~15 MB)        │ │
│  │  • Emotion    (~10 MB)        │ │
│  │  • Sentiment  (~20 MB)        │ │
│  │  • VGG16      (~60 MB)        │ │
│  │  • MobileNet  (~15 MB)        │ │
│  │  • POS        (~10 MB)        │ │
│  │  • LSTM       (~8 MB)         │ │
│  │  • GRU        (~5 MB)         │ │
│  │                               │ │
│  │  Total: ~150 MB               │ │
│  └───────────────────────────────┘ │
│                                     │
│  ┌───────────────────────────────┐ │
│  │    TensorFlow Runtime         │ │
│  │         (~200 MB)             │ │
│  └───────────────────────────────┘ │
│                                     │
│  ┌───────────────────────────────┐ │
│  │    Request Buffers            │ │
│  │         (~50 MB)              │ │
│  └───────────────────────────────┘ │
│                                     │
│  Total Memory: ~450 MB             │
└─────────────────────────────────────┘
```

## Technology Stack Layers

```
┌─────────────────────────────────────────┐
│         Presentation Layer              │
│                                         │
│  HTML5 │ CSS3 │ JavaScript ES6+        │
│  Canvas API │ Fetch API                │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│         Application Layer               │
│                                         │
│  Flask 3.0 │ Python 3.8+                │
│  REST API │ JSON                        │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│         Business Logic Layer            │
│                                         │
│  Image Processing │ Text Processing    │
│  Preprocessing │ Postprocessing         │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│         Model Layer                     │
│                                         │
│  TensorFlow 2.15 │ Keras               │
│  Neural Networks │ Inference           │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│         Data Layer                      │
│                                         │
│  NumPy │ Pillow │ OpenCV               │
│  Pickle │ File I/O                     │
└─────────────────────────────────────────┘
```

---

**This architecture provides:**
- ✅ Separation of concerns
- ✅ Scalability
- ✅ Maintainability
- ✅ Performance
- ✅ User experience

