# EXP 11: AI Resume Analyzer 🧠

## Overview
Intelligent resume analysis system powered by fine-tuned BERT transformer model. Predicts job categories, extracts skills, and provides career recommendations.

## Features
- **Job Category Prediction**: Classifies resumes into 10 job roles
- **Skills Extraction**: Identifies technical and professional skills
- **Resume Scoring**: Provides score out of 100
- **ATS Compatibility**: Checks ATS-friendliness
- **Missing Skills Analysis**: Suggests skills to add
- **Career Recommendations**: AI-powered career advice

## Job Categories
1. Data Scientist
2. Web Developer
3. Android Developer
4. HR
5. DevOps Engineer
6. UI/UX Designer
7. Java Developer
8. Python Developer
9. Business Analyst
10. Network Engineer

## Model Architecture
- **Base Model**: BERT (Bidirectional Encoder Representations from Transformers)
- **Task**: Sequence Classification
- **Fine-tuning**: Trained on resume dataset with 10 job categories
- **Tokenizer**: BERT WordPiece tokenizer
- **Max Sequence Length**: 512 tokens

## Files Structure
```
EXP11/
├── bert_resume_classifier/     # Fine-tuned BERT model
│   ├── config.json
│   └── model.safetensors
├── bert_resume_tokenizer/      # BERT tokenizer
│   ├── tokenizer_config.json
│   └── tokenizer.json
├── label_encoder.pkl           # Job category encoder
├── app.py                      # Standalone Flask API
└── README.md
```

## API Endpoints

### Analyze Resume
**POST** `/api/resume`

**Request (File Upload)**:
```bash
curl -X POST http://localhost:5000/api/resume \
  -F "file=@resume.pdf"
```

**Request (Text)**:
```bash
curl -X POST http://localhost:5000/api/resume \
  -H "Content-Type: application/json" \
  -d '{"text": "Your resume text here..."}'
```

**Response**:
```json
{
  "predicted_role": "Data Scientist",
  "confidence": 92.5,
  "top_3_roles": [
    {"role": "Data Scientist", "confidence": 92.5},
    {"role": "Python Developer", "confidence": 78.3},
    {"role": "Business Analyst", "confidence": 65.1}
  ],
  "found_skills": ["Python", "Machine Learning", "TensorFlow", "SQL"],
  "missing_skills": ["PyTorch", "Deep Learning", "Statistics"],
  "resume_score": 78.5,
  "ats_score": 83.5,
  "summary": "Resume shows strong alignment with Data Scientist role...",
  "recommendations": [
    "Add more Data Scientist-specific projects",
    "Highlight experience with: PyTorch, Deep Learning",
    "Quantify achievements with metrics",
    "Ensure ATS-friendly formatting"
  ]
}
```

## Supported File Formats
- **PDF** (.pdf)
- **DOCX** (.docx)
- **Plain Text** (paste directly)

## How It Works

### 1. Text Extraction
- PDF files: Extracted using PyMuPDF
- DOCX files: Extracted using python-docx
- Text input: Direct processing

### 2. Preprocessing
- Remove extra whitespace
- Clean special characters
- Normalize text format

### 3. BERT Tokenization
- Convert text to tokens
- Add special tokens ([CLS], [SEP])
- Pad/truncate to 512 tokens
- Create attention masks

### 4. Model Prediction
- Pass tokens through BERT encoder
- Classification head predicts job category
- Softmax for probability distribution
- Extract top 3 predictions

### 5. Skills Analysis
- Pattern matching against skill database
- Extract found skills from resume
- Identify missing skills for predicted role
- Calculate skill coverage percentage

### 6. Scoring
- **Resume Score**: Based on length, skills, structure
- **ATS Score**: Compatibility with Applicant Tracking Systems
- Factors: Word count, sections, keywords, formatting

## Skills Database
Each job category has a curated list of relevant skills:

**Data Scientist**: Python, Machine Learning, Deep Learning, TensorFlow, PyTorch, Pandas, NumPy, Scikit-learn, SQL, Statistics

**Web Developer**: HTML, CSS, JavaScript, React, Angular, Vue.js, Node.js, Express, MongoDB, REST API

**DevOps Engineer**: Docker, Kubernetes, Jenkins, CI/CD, AWS, Azure, Linux, Terraform, Ansible

*(And 7 more categories...)*

## Integration with DL Portal
The Resume Analyzer is integrated as **Experiment 11** in the unified DL Portal:
- Access at: `http://localhost:5000/exp/11`
- Unified API endpoint: `/api/resume`
- Minecraft-themed UI with 3D effects
- Lazy model loading (loads on first request)

## Dependencies
```
transformers==4.36.0
torch==2.1.0
scikit-learn==1.3.2
PyMuPDF==1.23.8
python-docx==1.1.0
flask==3.0.0
flask-cors==4.0.0
```

## Usage Tips

### For Best Results:
1. **Include Key Sections**: Experience, Education, Skills, Projects
2. **Use Keywords**: Include relevant technical skills
3. **Quantify Achievements**: Use numbers and metrics
4. **Clear Formatting**: Use standard section headers
5. **Sufficient Length**: At least 200 words recommended

### Common Issues:
- **Low Confidence**: Resume may be too generic or short
- **Wrong Category**: Add more role-specific keywords
- **Low ATS Score**: Improve formatting and structure
- **Few Skills Found**: Explicitly list technical skills

## Model Performance
- **Training Accuracy**: ~95%
- **Validation Accuracy**: ~92%
- **Inference Time**: ~1-2 seconds per resume
- **Supported Languages**: English (primary)

## Future Enhancements
- [ ] Multi-language support
- [ ] Resume formatting suggestions
- [ ] Salary prediction
- [ ] Job matching recommendations
- [ ] Resume comparison tool
- [ ] Export analysis as PDF report
- [ ] Batch processing for multiple resumes

## Credits
- **Model**: Fine-tuned BERT from Hugging Face Transformers
- **Base Architecture**: Google's BERT
- **Framework**: PyTorch + Transformers
- **Integration**: Flask REST API

## License
Part of the Deep Learning Lab project.
