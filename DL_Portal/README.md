# 🧠 Deep Learning Lab - 3D Interactive Portal

A stunning, modern web portal that unifies 9 deep learning experiments with 3D animations, particle effects, and an immersive UI experience.

## ✨ Features

### 🎨 Visual Experience
- **3D Particle System**: Dynamic particle network with mouse interaction
- **Smooth Animations**: Scroll-triggered reveals, card hover effects, and transitions
- **Gradient Animations**: Animated gradients and holographic text effects
- **Glassmorphism UI**: Modern frosted glass design with backdrop blur
- **Responsive Design**: Works beautifully on desktop, tablet, and mobile

### 🤖 Experiments Included

1. **EXP 2 - MNIST Digit Classifier** (ANN)
   - Upload handwritten digits for real-time classification
   - 98% accuracy on test set

2. **EXP 3 - Cat vs Dog CNN** (MobileNet)
   - Binary image classification with transfer learning
   - 95% accuracy

3. **EXP 4 & 5 - Emotion Detection** (CNN)
   - Facial emotion recognition (7 emotions)
   - Trained on FER-2013 dataset

4. **EXP 6 - Sentiment Analysis** (RNN)
   - Text sentiment classification (Positive/Negative)
   - Trained on 50k IMDB reviews

5. **EXP 7 - Image Captioning** (VGG16 + LSTM)
   - Encoder-decoder architecture
   - Generates natural language captions for images

6. **EXP 8 - POS Tagging** (Bi-LSTM)
   - Part-of-speech tagging for sentences
   - 36 POS tags supported

7. **EXP 9 - LSTM Next Word Prediction** (LSTM)
   - Language model for text completion
   - Predicts next N words from seed text

8. **EXP 10 - SMS Spam Detection** (GRU)
   - Binary classification for spam detection
   - 97% accuracy

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. **Clone or navigate to the project directory**
   ```bash
   cd DL_Portal
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server**
   ```bash
   python app.py
   ```

4. **Open your browser**
   ```
   http://localhost:5000
   ```

## 📁 Project Structure

```
DL_Portal/
├── app.py                      # Main Flask application with all API endpoints
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── templates/
│   ├── index.html             # Homepage with 3D effects
│   └── experiment.html        # Individual experiment workspace
└── static/
    ├── css/
    │   └── styles.css         # Additional 3D effects and animations
    └── js/
        ├── animations.js      # UI animations and interactions
        └── particles3d.js     # 3D particle system
```

## 🎯 Usage

### Homepage
- Browse all 9 experiments in a beautiful grid layout
- Hover over cards to see 3D tilt effects
- Click any experiment to open its dedicated workspace

### Experiment Workspace
Each experiment has:
- **Input Panel**: Upload images or enter text
- **Results Panel**: Real-time predictions with confidence scores
- **Info Cards**: Architecture details, dataset info, and performance metrics
- **3D Background**: Animated particle system

### API Endpoints

All experiments expose REST APIs:

- `POST /api/mnist` - MNIST digit classification
- `POST /api/catdog` - Cat/Dog classification
- `POST /api/emotion` - Emotion detection
- `POST /api/sentiment` - Sentiment analysis
- `POST /api/caption` - Image captioning
- `POST /api/pos` - POS tagging
- `POST /api/lstm` - Next word prediction
- `POST /api/sms` - SMS spam detection

## 🎨 Customization

### Colors
Edit CSS variables in `templates/index.html` and `templates/experiment.html`:
```css
:root {
  --c1: #00ffff;  /* Cyan */
  --c2: #ff00ff;  /* Magenta */
  --c3: #ffff00;  /* Yellow */
  --c4: #00ff88;  /* Green-cyan */
}
```

### Particle Count
Adjust in `static/js/particles3d.js`:
```javascript
new ParticleSystem3D('bg', 120); // Change 120 to desired count
```

### Animation Speed
Modify transition durations in CSS:
```css
.exp-card {
  transition: all .4s; /* Change .4s to desired speed */
}
```

## 🔧 Technologies Used

### Backend
- **Flask**: Web framework
- **TensorFlow/Keras**: Deep learning models
- **NumPy**: Numerical computations
- **Pillow**: Image processing
- **OpenCV**: Computer vision (emotion detection)

### Frontend
- **HTML5 Canvas**: 3D particle system
- **CSS3**: Animations, gradients, glassmorphism
- **Vanilla JavaScript**: No framework dependencies
- **Modern CSS**: Grid, Flexbox, Custom Properties

## 📊 Model Information

All models are pre-trained and loaded on server startup:
- Models are cached in memory for fast inference
- Lazy loading ensures quick startup time
- Error handling for missing models

## 🐛 Troubleshooting

### Models not loading
- Ensure all model files (.h5, .pkl, .keras) are in their respective experiment folders
- Check console output for specific model loading errors

### Port already in use
```bash
# Change port in app.py
app.run(debug=False, host='0.0.0.0', port=5001)  # Use different port
```

### Slow performance
- Reduce particle count in `particles3d.js`
- Disable mouse trail effect in `animations.js`
- Use smaller images for upload

## 🌟 Features Highlights

### 3D Effects
- Particle network with depth perception
- Mouse-interactive connections
- Parallax scrolling
- Card tilt on hover

### Animations
- Scroll-triggered reveals
- Gradient animations
- Confidence bar animations
- Loading spinners
- Ripple effects on click

### UI/UX
- Glassmorphism design
- Smooth transitions
- Responsive layout
- Accessible color contrast
- Clear visual hierarchy

## 📝 License

This project is for educational purposes. Model architectures and datasets have their own licenses.

## 🤝 Contributing

Feel free to:
- Add new experiments
- Improve UI/UX
- Optimize model performance
- Add new animations

## 📧 Support

For issues or questions, please check:
1. Console logs in browser (F12)
2. Terminal output from Flask server
3. Model file paths and existence

## 🎉 Enjoy!

Explore the fascinating world of deep learning with this interactive 3D portal!

---

**Built with ❤️ using TensorFlow, Flask, and modern web technologies**
