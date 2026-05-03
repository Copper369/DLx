"""
EXP 11: AI Resume Analyzer with BERT
Predicts job category from resume text
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import pickle
import torch
from transformers import BertTokenizer, BertForSequenceClassification
import PyMuPDF  # fitz
import docx
import re
import traceback

app = Flask(__name__)
CORS(app)

# Global variables for lazy loading
model = None
tokenizer = None
label_encoder = None

# Job categories
JOB_CATEGORIES = [
    'Data Scientist',
    'Web Developer', 
    'Android Developer',
    'HR',
    'DevOps Engineer',
    'UI/UX Designer',
    'Java Developer',
    'Python Developer',
    'Business Analyst',
    'Network Engineer'
]

# Skills database for each category
CATEGORY_SKILLS = {
    'Data Scientist': ['Python', 'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch', 'Pandas', 'NumPy', 'Scikit-learn', 'SQL', 'Statistics', 'Data Visualization', 'Jupyter'],
    'Web Developer': ['HTML', 'CSS', 'JavaScript', 'React', 'Angular', 'Vue.js', 'Node.js', 'Express', 'MongoDB', 'REST API', 'Git', 'Responsive Design'],
    'Android Developer': ['Java', 'Kotlin', 'Android Studio', 'XML', 'SQLite', 'Firebase', 'REST API', 'Material Design', 'Git', 'Gradle'],
    'HR': ['Recruitment', 'Talent Acquisition', 'Employee Relations', 'Performance Management', 'HRIS', 'Payroll', 'Training', 'Compliance', 'Communication'],
    'DevOps Engineer': ['Docker', 'Kubernetes', 'Jenkins', 'CI/CD', 'AWS', 'Azure', 'Linux', 'Terraform', 'Ansible', 'Git', 'Monitoring', 'Shell Scripting'],
    'UI/UX Designer': ['Figma', 'Adobe XD', 'Sketch', 'Wireframing', 'Prototyping', 'User Research', 'Usability Testing', 'Design Systems', 'Typography', 'Color Theory'],
    'Java Developer': ['Java', 'Spring Boot', 'Hibernate', 'Maven', 'JUnit', 'REST API', 'Microservices', 'SQL', 'Git', 'Design Patterns'],
    'Python Developer': ['Python', 'Django', 'Flask', 'FastAPI', 'REST API', 'PostgreSQL', 'MongoDB', 'Git', 'Testing', 'Docker'],
    'Business Analyst': ['Requirements Analysis', 'SQL', 'Excel', 'Power BI', 'Tableau', 'JIRA', 'Agile', 'Stakeholder Management', 'Documentation', 'Process Modeling'],
    'Network Engineer': ['Cisco', 'Routing', 'Switching', 'TCP/IP', 'Firewall', 'VPN', 'Network Security', 'Troubleshooting', 'CCNA', 'LAN/WAN']
}

def load_models():
    """Lazy load models on first request"""
    global model, tokenizer, label_encoder
    
    if model is None:
        print("Loading BERT model and tokenizer...")
        try:
            # Load tokenizer
            tokenizer = BertTokenizer.from_pretrained('./bert_resume_tokenizer')
            
            # Load model
            model = BertForSequenceClassification.from_pretrained('./bert_resume_classifier')
            model.eval()
            
            # Load label encoder
            with open('label_encoder.pkl', 'rb') as f:
                label_encoder = pickle.load(f)
            
            print("✓ Models loaded successfully!")
        except Exception as e:
            print(f"Error loading models: {e}")
            traceback.print_exc()
            raise

def extract_text_from_pdf(file_path):
    """Extract text from PDF using PyMuPDF"""
    try:
        doc = PyMuPDF.open(file_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text.strip()
    except Exception as e:
        print(f"PDF extraction error: {e}")
        return None

def extract_text_from_docx(file_path):
    """Extract text from DOCX"""
    try:
        doc = docx.Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text.strip()
    except Exception as e:
        print(f"DOCX extraction error: {e}")
        return None

def clean_text(text):
    """Clean and preprocess resume text"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters but keep important ones
    text = re.sub(r'[^\w\s\+\#\.\,\-]', '', text)
    return text.strip()

def extract_skills(text, predicted_category):
    """Extract skills mentioned in resume"""
    text_lower = text.lower()
    found_skills = []
    
    # Check all categories for skills
    all_skills = set()
    for skills_list in CATEGORY_SKILLS.values():
        all_skills.update(skills_list)
    
    for skill in all_skills:
        if skill.lower() in text_lower:
            found_skills.append(skill)
    
    return found_skills

def get_missing_skills(found_skills, predicted_category):
    """Get missing skills for predicted category"""
    required_skills = set(CATEGORY_SKILLS.get(predicted_category, []))
    found_skills_set = set(found_skills)
    missing = list(required_skills - found_skills_set)
    return missing[:5]  # Top 5 missing skills

def calculate_resume_score(text, found_skills, predicted_category):
    """Calculate resume score out of 100"""
    score = 50  # Base score
    
    # Length score (10 points)
    word_count = len(text.split())
    if word_count > 200:
        score += 10
    elif word_count > 100:
        score += 5
    
    # Skills score (30 points)
    required_skills = CATEGORY_SKILLS.get(predicted_category, [])
    if required_skills:
        skill_percentage = len(found_skills) / len(required_skills)
        score += int(skill_percentage * 30)
    
    # Structure score (10 points) - check for common sections
    sections = ['experience', 'education', 'skills', 'projects']
    text_lower = text.lower()
    found_sections = sum(1 for section in sections if section in text_lower)
    score += (found_sections / len(sections)) * 10
    
    return min(score, 100)

def predict_resume_category(text):
    """Predict job category from resume text"""
    load_models()
    
    # Clean text
    text = clean_text(text)
    
    # Tokenize
    inputs = tokenizer(
        text,
        padding=True,
        truncation=True,
        max_length=512,
        return_tensors='pt'
    )
    
    # Predict
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        probabilities = torch.nn.functional.softmax(logits, dim=1)
        
    # Get predictions
    probs = probabilities[0].numpy()
    predicted_idx = probs.argmax()
    confidence = float(probs[predicted_idx]) * 100
    
    # Get top 3 predictions
    top_3_indices = probs.argsort()[-3:][::-1]
    top_3_predictions = [
        {
            'role': label_encoder.inverse_transform([idx])[0],
            'confidence': float(probs[idx]) * 100
        }
        for idx in top_3_indices
    ]
    
    # Predicted category
    predicted_category = label_encoder.inverse_transform([predicted_idx])[0]
    
    # Extract skills
    found_skills = extract_skills(text, predicted_category)
    missing_skills = get_missing_skills(found_skills, predicted_category)
    
    # Calculate scores
    resume_score = calculate_resume_score(text, found_skills, predicted_category)
    ats_score = min(resume_score + 5, 100)  # ATS score slightly higher
    
    # Generate summary
    summary = f"Resume shows strong alignment with {predicted_category} role with {len(found_skills)} relevant skills identified."
    
    return {
        'predicted_role': predicted_category,
        'confidence': round(confidence, 2),
        'top_3_roles': top_3_predictions,
        'found_skills': found_skills,
        'missing_skills': missing_skills,
        'resume_score': round(resume_score, 1),
        'ats_score': round(ats_score, 1),
        'summary': summary,
        'recommendations': [
            f"Add more {predicted_category}-specific projects to your resume",
            f"Highlight experience with: {', '.join(missing_skills[:3])}",
            "Quantify your achievements with metrics and numbers",
            "Ensure your resume is ATS-friendly with clear section headers"
        ]
    }

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'model_loaded': model is not None})

@app.route('/api/resume/analyze', methods=['POST'])
def analyze_resume():
    """Analyze resume from file upload or text"""
    try:
        # Check if file upload
        if 'file' in request.files:
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            # Save temporarily
            filename = file.filename
            temp_path = f'./temp_{filename}'
            file.save(temp_path)
            
            # Extract text based on file type
            if filename.lower().endswith('.pdf'):
                text = extract_text_from_pdf(temp_path)
            elif filename.lower().endswith('.docx'):
                text = extract_text_from_docx(temp_path)
            else:
                os.remove(temp_path)
                return jsonify({'error': 'Unsupported file format. Use PDF or DOCX'}), 400
            
            # Clean up
            os.remove(temp_path)
            
            if not text:
                return jsonify({'error': 'Could not extract text from file'}), 400
        
        # Check if text input
        elif request.json and 'text' in request.json:
            text = request.json['text']
        else:
            return jsonify({'error': 'No file or text provided'}), 400
        
        # Validate text
        if len(text.strip()) < 50:
            return jsonify({'error': 'Resume text too short. Please provide more content.'}), 400
        
        # Predict
        result = predict_resume_category(text)
        
        return jsonify(result)
    
    except Exception as e:
        print(f"Error in analyze_resume: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/resume/extract', methods=['POST'])
def extract_text():
    """Extract text from uploaded file"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save temporarily
        filename = file.filename
        temp_path = f'./temp_{filename}'
        file.save(temp_path)
        
        # Extract text
        if filename.lower().endswith('.pdf'):
            text = extract_text_from_pdf(temp_path)
        elif filename.lower().endswith('.docx'):
            text = extract_text_from_docx(temp_path)
        else:
            os.remove(temp_path)
            return jsonify({'error': 'Unsupported file format'}), 400
        
        # Clean up
        os.remove(temp_path)
        
        if not text:
            return jsonify({'error': 'Could not extract text'}), 400
        
        return jsonify({'text': text, 'word_count': len(text.split())})
    
    except Exception as e:
        print(f"Error in extract_text: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Resume Analyzer API...")
    print("Available at: http://localhost:5011")
    app.run(debug=True, port=5011, host='0.0.0.0')
