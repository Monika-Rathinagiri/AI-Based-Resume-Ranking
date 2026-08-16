import pickle
import re
from sklearn.metrics.pairwise import cosine_similarity

# Load ML model
model = pickle.load(open("model.pkl", "rb"))
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))


# -------------------------------
# Clean Text
# -------------------------------
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'[^a-z\s]', ' ', text)
    return text


# -------------------------------
# ML Score
# -------------------------------
def get_ml_score(text):
    vector = vectorizer.transform([clean_text(text)])
    return int(model.predict_proba(vector)[0][1] * 100)


# -------------------------------
# Job Match Score
# -------------------------------
def match_score(resume, job_desc):

    # Cosine Similarity
    r = vectorizer.transform([clean_text(resume)])
    j = vectorizer.transform([clean_text(job_desc)])

    cosine_score = int(
        cosine_similarity(r, j)[0][0] * 100
    )

    # Section-based scores
    skills_score = score_skills(
        resume,
        job_desc
    )

    exp_score = score_experience(
        resume,
        job_desc
    )

    edu_score = score_education(
        resume,
        job_desc
    )

    proj_score = score_projects(
        resume,
        job_desc
    )

    # Final Job Match
    job_match = int(
        (cosine_score * 0.20) +
        (skills_score * 0.45) +
        (exp_score * 0.15) +
        (edu_score * 0.10) +
        (proj_score * 0.10)
    )

    return min(job_match, 100)


# -------------------------------
# Extract Resume Sections
# -------------------------------
def extract_sections(text):

    text = text.lower()

    sections = {
        "skills": "",
        "experience": "",
        "education": "",
        "projects": ""
    }

    if "skills" in text:
        sections["skills"] = text

    if "experience" in text:
        sections["experience"] = text

    if "education" in text:
        sections["education"] = text

    if "project" in text:
        sections["projects"] = text

    return sections


# -------------------------------
# Skills Score
# -------------------------------
def score_skills(resume, job_desc):

    skill_bank = [
        "python","java","c","c++","c#","sql","mysql",
        "postgresql","mongodb",
        "html","css","javascript","typescript",
        "react","angular","vue","node.js",
        "flask","django","spring","spring boot",
        "machine learning","deep learning","nlp",
        "data science","data analysis",
        "tensorflow","keras","pytorch",
        "scikit-learn","pandas","numpy",
        "aws","azure","gcp",
        "docker","kubernetes",
        "git","github",
        "power bi","tableau","excel",
        "linux","unix",
        "rest api","microservices"
    ]

    resume = resume.lower()
    job_desc = job_desc.lower()

    required_skills = [
        skill for skill in skill_bank
        if skill in job_desc
    ]

    if len(required_skills) == 0:
        return 70

    matched = sum(
        1 for skill in required_skills
        if skill in resume
    )

    return int((matched / len(required_skills)) * 100)


# -------------------------------
# Experience Score
# -------------------------------
def score_experience(resume, job_desc):

    resume = resume.lower()
    job_desc = job_desc.lower()

    # Handle 0-2 years, 1-3 years etc.
    range_match = re.search(
        r'(\d+)\s*(?:-|to)\s*(\d+)\s*years?',
        job_desc
    )

    if range_match:

        min_exp = int(range_match.group(1))
        max_exp = int(range_match.group(2))

        # Freshers / Entry level jobs
        if max_exp <= 2:

            if "internship" in resume:
                return 90

            elif "project" in resume:
                return 80

            return 50

        required_years = min_exp

    else:

        single_match = re.search(
            r'(\d+)\+?\s*years?',
            job_desc
        )

        required_years = int(single_match.group(1)) if single_match else 0

    resume_matches = re.findall(
        r'(\d+)\+?\s*years?',
        resume
    )

    candidate_years = 0

    if resume_matches:
        candidate_years = max(map(int, resume_matches))

    if candidate_years >= required_years:
        return 95

    elif candidate_years > 0:
        return int((candidate_years / required_years) * 100)

    return 30


# -------------------------------
# Education Score
# -------------------------------
def score_education(resume_text, job_desc):

    resume = resume_text.lower()
    job = job_desc.lower()

    has_bachelor = any(x in resume for x in [
        "btech", "b.e", "bachelor", "degree"
    ])

    has_master = any(x in resume for x in [
        "mtech", "master", "mba", "ms"
    ])

    if any(x in job for x in [
        "master", "mtech", "mba", "ms"
    ]):

        if has_master:
            return 95

        elif has_bachelor:
            return 60

        return 30

    elif any(x in job for x in [
        "btech", "b.e", "bachelor", "degree"
    ]):

        if has_bachelor or has_master:
            return 95

        return 40

    else:

        if has_master:
            return 90

        elif has_bachelor:
            return 80

        return 50


# -------------------------------
# Projects Score
# -------------------------------
def score_projects(resume, job_desc):

    resume = resume.lower()

    project_count = resume.count("project")

    missing_skills = get_missing_skills(
        resume,
        job_desc
    )

    if project_count >= 3 and len(missing_skills) <= 2:
        return 95

    elif project_count >= 2:
        return 80

    elif project_count >= 1:
        return 65

    return 40


# -------------------------------
# Missing Skills From Job Description
# -------------------------------
def get_missing_skills(resume, job_desc):

    skill_bank = [
        "python",
        "java",
        "sql",
        "machine learning",
        "data science",
        "deep learning",
        "nlp",
        "flask",
        "django",
        "html",
        "css",
        "javascript",
        "react",
        "mysql",
        "aws",
        "docker",
        "git",
        "power bi",
        "excel",
        "tensorflow",
        "keras",
        "pandas",
        "numpy"
    ]

    resume = resume.lower()
    job_desc = job_desc.lower()

    missing = []

    for skill in skill_bank:

        if skill in job_desc and skill not in resume:
            missing.append(skill.title())

    return missing


# -------------------------------
# Generate Smart Suggestions
# -------------------------------
def generate_suggestions(result, resume, job_desc):

    suggestions = []

    resume = resume.lower()
    job_desc = job_desc.lower()

    # Missing Skills
   # Missing Skills
    if result["skills"] < 70:

     if result["missing_skills"]:

        suggestions.append(
            "Add these job-relevant skills: " +
            ", ".join(result["missing_skills"][:5])
        )

     else:

        suggestions.append(
            "Improve technical skills relevant to this role."
        )

    # Education Requirement

# Bachelor's requirement
    if any(x in job_desc for x in [
    "btech",
    "b.e",
    "be",
    "bachelor",
    "bachelor's",
    "degree"
     ]):

       if not any(x in resume for x in [
        "btech",
        "b.e",
        "be",
        "bachelor",
        "bachelor's",
        "degree"
    ]):

        suggestions.append(
            "This job requires a Bachelor's degree. Include your degree details clearly."
        )

# Master's requirement
    if any(x in job_desc for x in [
    "master",
    "master's",
    "mtech",
    "mba",
    "ms"
   ]):

     if not any(x in resume for x in [
        "master",
        "master's",
        "mtech",
        "mba",
        "ms"
    ]):

        suggestions.append(
            "This role prefers a Master's degree qualification."
        )

# Experience Suggestions

    range_match = re.search(
    r'(\d+)\s*[-to]+\s*(\d+)\s*years?',
    job_desc
    )

    single_match = re.search(
    r'(\d+)\+?\s*years?',
    job_desc
    )

    candidate_match = re.findall(
    r'(\d+)\+?\s*years?',
    resume
    )

    candidate_years = 0

    if candidate_match:
     candidate_years = max(map(int, candidate_match))

# Job says 0-2 years, 1-3 years etc.
    if range_match:

     min_exp = int(range_match.group(1))
     max_exp = int(range_match.group(2))

     if max_exp <= 2:

        if "internship" not in resume.lower() and "experience" not in resume.lower():

            suggestions.append(
                "Add internships, training, or academic projects relevant to this role."
            )

     elif candidate_years < min_exp:

        suggestions.append(
            f"Job requires {min_exp}-{max_exp} years of experience."
        )

# Job says 3+ years, 5 years etc.
    elif single_match:

     required_years = int(single_match.group(1))

     if required_years > 2 and candidate_years < required_years:

        suggestions.append(
            f"Job requires {required_years}+ years of experience. Highlight your relevant work experience."
        )
    if result["experience"] < 60:

      suggestions.append(
        "Add internships, training, freelance work, or relevant experience to strengthen your profile."
      )

    # Projects
    if result["projects"] < 70:

        if result["missing_skills"]:

            suggestions.append(
                "Build projects using " +
                ", ".join(result["missing_skills"][:3])
            )

        else:

            suggestions.append(
                "Add more practical projects relevant to this role."
            )

    # Low Job Match
    if result["job_match"] < 60:

        suggestions.append(
            "Tailor your resume keywords and achievements according to the job description."
        )

    # Strong Match
    if len(suggestions) == 0:

        suggestions.append(
            "Excellent match for this job role."
        )

        suggestions.append(
            "Your skills and qualifications align well with the requirements."
        )

    return suggestions

# -------------------------------
# Main ATS Function
# -------------------------------
def analyze_resume(resume, job_desc):

    sections = extract_sections(resume)

    ml = get_ml_score(resume)

    job = match_score(
        resume,
        job_desc
    )

    skills = score_skills(
        resume,job_desc
    )

    exp = score_experience(
        resume,job_desc
    )

    edu = score_education(
       resume,job_desc
    )

    proj = score_projects(
        resume,job_desc
    )

    final = int(
        (ml * 0.4) +
        (job * 0.3) +
        (skills * 0.1) +
        (exp * 0.1) +
        (edu * 0.05) +
        (proj * 0.05)
    )

    result = {
        "overall": final,
        "ml_score": ml,
        "job_match": job,
        "skills": skills,
        "experience": exp,
        "education": edu,
        "projects": proj
    }

    result["missing_skills"] = get_missing_skills(
        resume,
        job_desc
    )

    result["suggestions"] = generate_suggestions(
    result,
    resume,
    job_desc
    )

    return result