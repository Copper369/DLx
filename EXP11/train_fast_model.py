"""
Fast Resume Classifier — TF-IDF + Logistic Regression
Run this ONCE to train and save the fast model.
Loads in <1 second vs 10+ seconds for BERT.

Usage:
    python train_fast_model.py

Output:
    fast_model.pkl  (TF-IDF vectorizer + classifier, ~2MB)
"""

import pickle
import os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# ── Training data: representative resume snippets per category ──
# Each entry is (text, label). More samples = better accuracy.
# Add your own resume texts here for even better results.

TRAINING_DATA = [
    # Data Scientist
    ("python machine learning deep learning tensorflow pytorch pandas numpy scikit-learn sql statistics data visualization jupyter notebook regression classification clustering neural networks", "Data Scientist"),
    ("data scientist experience building ml models python tensorflow keras pandas numpy matplotlib seaborn sql database analysis predictive modeling feature engineering", "Data Scientist"),
    ("machine learning engineer pytorch deep learning computer vision nlp transformers bert gpt model deployment aws sagemaker mlflow experiment tracking", "Data Scientist"),
    ("data analysis python r statistics hypothesis testing a/b testing tableau power bi sql data pipeline etl spark hadoop big data", "Data Scientist"),
    ("research scientist phd machine learning reinforcement learning generative models gans variational autoencoders publications arxiv", "Data Scientist"),
    ("senior data scientist python scikit-learn xgboost lightgbm random forest gradient boosting feature selection cross validation hyperparameter tuning", "Data Scientist"),
    ("nlp engineer natural language processing text classification sentiment analysis named entity recognition spacy nltk huggingface transformers", "Data Scientist"),

    # Web Developer
    ("html css javascript react angular vue nodejs express mongodb rest api git responsive design frontend backend fullstack", "Web Developer"),
    ("frontend developer react hooks redux typescript webpack babel sass css3 html5 responsive mobile-first design figma", "Web Developer"),
    ("backend developer nodejs express postgresql mysql rest api graphql authentication jwt docker microservices", "Web Developer"),
    ("fullstack developer react nodejs mongodb express javascript typescript git ci/cd aws deployment heroku", "Web Developer"),
    ("web developer php laravel mysql html css javascript jquery bootstrap wordpress cms", "Web Developer"),
    ("react developer jsx components state management redux context api hooks testing jest enzyme", "Web Developer"),
    ("nextjs developer server side rendering static generation typescript tailwind css vercel deployment", "Web Developer"),

    # Android Developer
    ("android developer java kotlin android studio xml sqlite firebase rest api material design gradle jetpack", "Android Developer"),
    ("mobile developer android kotlin coroutines mvvm architecture room database retrofit okhttp glide", "Android Developer"),
    ("android engineer java android sdk fragments activities intents broadcast receivers services notifications", "Android Developer"),
    ("kotlin android developer compose ui viewmodel livedata flow hilt dependency injection unit testing", "Android Developer"),
    ("android app development google play store publishing firebase analytics crashlytics push notifications", "Android Developer"),

    # HR
    ("human resources recruitment talent acquisition employee relations performance management hris payroll training onboarding", "HR"),
    ("hr manager hiring interviewing job descriptions compensation benefits compliance labor law employee engagement", "HR"),
    ("talent acquisition specialist sourcing linkedin recruiting screening candidates offer letters background checks", "HR"),
    ("hr business partner organizational development succession planning workforce planning employee retention culture", "HR"),
    ("payroll specialist adp workday hris benefits administration leave management compliance reporting", "HR"),

    # DevOps Engineer
    ("devops engineer docker kubernetes jenkins ci/cd aws azure linux terraform ansible shell scripting monitoring", "DevOps Engineer"),
    ("site reliability engineer sre kubernetes helm prometheus grafana alerting incident management on-call", "DevOps Engineer"),
    ("cloud engineer aws ec2 s3 rds lambda cloudformation terraform infrastructure as code iam vpc", "DevOps Engineer"),
    ("devops ci/cd pipeline gitlab github actions jenkins docker containerization kubernetes orchestration", "DevOps Engineer"),
    ("infrastructure engineer linux bash scripting ansible puppet chef configuration management nagios zabbix", "DevOps Engineer"),

    # UI/UX Designer
    ("ui ux designer figma adobe xd sketch wireframing prototyping user research usability testing design systems", "UI/UX Designer"),
    ("product designer user experience interaction design information architecture user flows personas journey mapping", "UI/UX Designer"),
    ("visual designer typography color theory branding illustration adobe photoshop illustrator after effects", "UI/UX Designer"),
    ("ux researcher user interviews surveys a/b testing heatmaps analytics qualitative quantitative research", "UI/UX Designer"),
    ("ui designer responsive design mobile design accessibility wcag design tokens component library storybook", "UI/UX Designer"),

    # Java Developer
    ("java developer spring boot hibernate maven junit rest api microservices sql design patterns oop", "Java Developer"),
    ("java engineer spring framework spring mvc spring security jpa hibernate postgresql mysql redis", "Java Developer"),
    ("backend java developer kafka rabbitmq message queues distributed systems docker kubernetes", "Java Developer"),
    ("java software engineer multithreading concurrency jvm performance tuning garbage collection profiling", "Java Developer"),
    ("java fullstack developer spring boot react angular javascript html css rest api swagger", "Java Developer"),

    # Python Developer
    ("python developer django flask fastapi rest api postgresql mongodb git docker celery redis", "Python Developer"),
    ("python engineer django orm migrations authentication drf serializers viewsets api endpoints", "Python Developer"),
    ("backend python developer fastapi async sqlalchemy alembic pydantic pytest unit testing", "Python Developer"),
    ("python software developer scripting automation web scraping beautifulsoup selenium requests", "Python Developer"),
    ("python developer flask blueprints jinja2 sqlalchemy postgresql deployment gunicorn nginx", "Python Developer"),

    # Business Analyst
    ("business analyst requirements analysis sql excel power bi tableau jira agile stakeholder management documentation", "Business Analyst"),
    ("ba business requirements gathering user stories process modeling bpmn uml use cases functional specs", "Business Analyst"),
    ("data analyst sql excel pivot tables vlookup power bi tableau reporting dashboards kpi metrics", "Business Analyst"),
    ("product analyst agile scrum sprint planning backlog grooming acceptance criteria wireframes", "Business Analyst"),
    ("business intelligence analyst sql server ssrs ssis etl data warehouse reporting analytics", "Business Analyst"),

    # Network Engineer
    ("network engineer cisco routing switching tcp/ip firewall vpn network security troubleshooting ccna lan wan", "Network Engineer"),
    ("network administrator cisco routers switches vlans spanning tree ospf bgp eigrp network monitoring", "Network Engineer"),
    ("security engineer firewall palo alto fortinet checkpoint ips ids siem splunk vulnerability assessment", "Network Engineer"),
    ("network architect sd-wan mpls bgp ospf network design capacity planning redundancy failover", "Network Engineer"),
    ("systems network engineer windows server active directory dns dhcp group policy virtualization vmware", "Network Engineer"),
]

print("=" * 50)
print("Training Fast Resume Classifier")
print("=" * 50)

# Prepare data
texts = [t for t, _ in TRAINING_DATA]
labels = [l for _, l in TRAINING_DATA]

# Encode labels
le = LabelEncoder()
y = le.fit_transform(labels)

print(f"Classes: {list(le.classes_)}")
print(f"Training samples: {len(texts)}")

# Build pipeline: TF-IDF + Logistic Regression
pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(
        ngram_range=(1, 2),   # unigrams + bigrams
        max_features=10000,
        sublinear_tf=True,    # log normalization
        min_df=1,
    )),
    ('clf', LogisticRegression(
        max_iter=1000,
        C=5.0,
        solver='lbfgs',
        multi_class='multinomial',
    ))
])

# Train/test split for evaluation
X_train, X_test, y_train, y_test = train_test_split(
    texts, y, test_size=0.2, random_state=42, stratify=y
)

pipeline.fit(X_train, y_train)

# Evaluate
y_pred = pipeline.predict(X_test)
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=le.classes_))

# Train on full data for production
pipeline.fit(texts, y)
print("Retrained on full dataset.")

# Save
out_path = os.path.join(os.path.dirname(__file__), 'fast_model.pkl')
with open(out_path, 'wb') as f:
    pickle.dump({'pipeline': pipeline, 'label_encoder': le}, f)

print(f"\nSaved to: {out_path}")
print(f"File size: {os.path.getsize(out_path) / 1024:.1f} KB")
print("\nDone! The portal will now use this fast model.")
print("Load time: <0.1 seconds vs 10+ seconds for BERT")
