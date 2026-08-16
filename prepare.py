import pandas as pd
import re

# =========================
# Load Dataset
# =========================

df = pd.read_csv("dataset/Resume/Resume.csv")

print("Dataset loaded")

# Keep required columns
df = df[['Resume_str', 'Category']]
df.columns = ['resume_text', 'category']

print("Columns selected")

# =========================
# Label Generation
# =========================

def assign_label(row):

    category = str(row['category']).lower()
    text = str(row['resume_text']).lower()

    score = 0

    # Technical categories
    technical_categories = [
        'engineering',
        'software',
        'developer',
        'information',
        'data',
        'analyst',
        'science',
        'network',
        'it'
    ]

    if any(word in category for word in technical_categories):
        score += 2

    # Skills
    skills = [
        'c',
        'c++',
        'java',
        'python',
        'sql',
        'mysql',
        'html',
        'css',
        'javascript',
        'react',
        'node',
        'flask',
        'django',
        'spring',
        'mongodb',
        'machine learning',
        'deep learning',
        'nlp',
        'tensorflow',
        'keras',
        'scikit',
        'pandas',
        'numpy',
        'power bi',
        'tableau'
    ]

    skill_count = 0

    for skill in skills:
        if skill in text:
            skill_count += 1

    if skill_count >= 3:
        score += 2

    if skill_count >= 6:
        score += 2

    # Projects
    if "project" in text:
        score += 1

    # Experience
    if any(word in text for word in [
        "experience",
        "internship",
        "intern",
        "worked"
    ]):
        score += 1

    # Education
    if any(word in text for word in [
        "btech",
        "b.e",
        "bachelor",
        "master",
        "mtech",
        "degree"
    ]):
        score += 1

    # Certifications
    if any(word in text for word in [
        "certification",
        "certificate",
        "certified"
    ]):
        score += 1

    # Achievements
    if any(word in text for word in [
        "achievement",
        "award",
        "winner",
        "rank"
    ]):
        score += 1

    # GitHub / LinkedIn
    if "github" in text:
        score += 1

    if "linkedin" in text:
        score += 1

    # Resume Length
    if len(text) > 1000:
        score += 1

    if len(text) > 2000:
        score += 1

    # Strong action words
    if any(word in text for word in [
        "developed",
        "implemented",
        "designed",
        "created",
        "built",
        "optimized",
        "engineered"
    ]):
        score += 1

    # Final Label
    return 1 if score >= 8 else 0


df['label'] = df.apply(assign_label, axis=1)

print("Labels generated")

# =========================
# Clean Text
# =========================

def clean_text(text):

    text = str(text).lower()

    text = re.sub(r'[^a-zA-Z\s]', ' ', text)

    text = re.sub(r'\s+', ' ', text)

    return text.strip()

df['cleaned'] = df['resume_text'].apply(clean_text)

print("Text cleaned")

# =========================
# Save Dataset
# =========================

df.to_csv("dataset/final_resumes.csv", index=False)

print("\nFinal dataset saved")

# =========================
# Check Distribution
# =========================

print("\nLabel Distribution")

print(df['label'].value_counts())

print("\nTotal Records:", len(df))