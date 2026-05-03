# Quick Start: Resume Analyzer

## Option 1: Use Unified DL Portal (Recommended)

### Start the Portal
```bash
cd DL_Portal
python app.py
```

### Access Experiment 11
Open browser: `http://localhost:5000/exp/11`

### Upload Resume
1. Click "UPLOAD RESUME" or drag & drop PDF/DOCX
2. OR paste resume text in the text area
3. Click "ANALYZE RESUME"
4. View AI-powered insights!

## Option 2: Standalone API

### Start Standalone Server
```bash
cd EXP11
python app.py
```

Server runs at: `http://localhost:5011`

### Test with cURL

**Upload PDF:**
```bash
curl -X POST http://localhost:5011/api/resume/analyze \
  -F "file=@my_resume.pdf"
```

**Send Text:**
```bash
curl -X POST http://localhost:5011/api/resume/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Experienced Data Scientist with 5 years in Python, Machine Learning, TensorFlow, and SQL. Built predictive models..."
  }'
```

## Sample Resume Text

Try this sample:

```
John Doe
Data Scientist

EXPERIENCE
Senior Data Scientist at Tech Corp (2020-Present)
- Built machine learning models using Python, TensorFlow, and PyTorch
- Analyzed large datasets with Pandas and NumPy
- Deployed models to production using Docker and AWS
- Improved model accuracy by 25% using deep learning techniques

EDUCATION
Master's in Computer Science - Stanford University (2018)

SKILLS
Python, Machine Learning, Deep Learning, TensorFlow, PyTorch, 
Pandas, NumPy, Scikit-learn, SQL, Statistics, Data Visualization, 
Jupyter, Git, Docker, AWS
```

## Expected Output

```json
{
  "predicted_role": "Data Scientist",
  "confidence": 95.2,
  "top_3_roles": [
    {"role": "Data Scientist", "confidence": 95.2},
    {"role": "Python Developer", "confidence": 82.1},
    {"role": "DevOps Engineer", "confidence": 68.5}
  ],
  "found_skills": [
    "Python", "Machine Learning", "Deep Learning", 
    "TensorFlow", "PyTorch", "Pandas", "NumPy", 
    "Scikit-learn", "SQL", "Statistics"
  ],
  "missing_skills": [],
  "resume_score": 92.0,
  "ats_score": 95.0,
  "summary": "Resume shows strong alignment with Data Scientist role with 10 relevant skills identified.",
  "recommendations": [
    "Add more Data Scientist-specific projects to your resume",
    "Quantify your achievements with metrics and numbers",
    "Ensure your resume is ATS-friendly with clear section headers"
  ]
}
```

## Troubleshooting

### Model Not Loading
- Ensure model files exist in `EXP11/bert_resume_classifier/`
- Check `label_encoder.pkl` is present
- Verify transformers and torch are installed

### File Upload Fails
- Check file format (PDF or DOCX only)
- Ensure file size < 10MB
- Try pasting text instead

### Low Confidence Score
- Add more role-specific keywords
- Include technical skills section
- Ensure resume is at least 200 words

### Wrong Job Category
- Add more relevant skills for your target role
- Include specific project descriptions
- Use industry-standard terminology

## Tips for Better Results

1. **Be Specific**: Use exact skill names (e.g., "TensorFlow" not "ML framework")
2. **Include Projects**: Describe technical projects in detail
3. **Quantify**: Add numbers and metrics to achievements
4. **Structure**: Use clear sections (Experience, Education, Skills)
5. **Keywords**: Include role-specific technical terms

## Next Steps

- Try different resume formats
- Compare results across job categories
- Use recommendations to improve your resume
- Export analysis for future reference

## Need Help?

Check the main README.md for detailed documentation.
