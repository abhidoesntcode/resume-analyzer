from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import uuid

from resume_parser import parse_resume
from text_preprocessing import clean_text
from skill_extractor import load_skills, extract_skills, compare_skills
from similarity_engine import calculate_similarity
from recommendation_engine import load_recommendations, recommend_for_skills
from project_recommender import load_projects, load_domains, recommend_projects

app = Flask(__name__)
CORS(app) # Enable CORS for all routes

# Use absolute paths for dataset files
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_FILE = os.path.join(BASE_DIR, "dataset", "skills.txt")
RECOMMENDATIONS_FILE = os.path.join(BASE_DIR, "dataset", "recommendations.json")
PROJECTS_FILE = os.path.join(BASE_DIR, "dataset", "projects.json")
DOMAINS_FILE = os.path.join(BASE_DIR, "dataset", "job_domains.json")

# Ensure upload directory exists
UPLOAD_FOLDER = os.path.join(BASE_DIR, "backend", "uploads")
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

skills_list = load_skills(SKILLS_FILE)
recommendation_data = load_recommendations(RECOMMENDATIONS_FILE)
project_data = load_projects(PROJECTS_FILE)
domain_data = load_domains(DOMAINS_FILE)

@app.route("/analyze", methods=["POST"])
def analyze():
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400
    
    resume_file = request.files["resume"]
    job_description = request.form.get("job_description", "")

    # Create a unique filename to avoid collisions
    unique_filename = f"{uuid.uuid4()}_{resume_file.filename}"
    upload_path = os.path.join(UPLOAD_FOLDER, unique_filename)
    resume_file.save(upload_path)

    try:
        resume_text = parse_resume(upload_path)
    except Exception as e:
        if os.path.exists(upload_path):
            os.remove(upload_path)
        return jsonify({"error": f"Failed to parse resume: {str(e)}"}), 500

    resume_text_clean = clean_text(resume_text)
    job_text_clean = clean_text(job_description)

    # Use semi-raw text for extraction to better handle symbols like Node.js, C#, etc.
    resume_text_lower = resume_text.lower()
    job_text_lower = job_description.lower()

    resume_skills = extract_skills(resume_text_lower, skills_list)
    job_skills = extract_skills(job_text_lower, skills_list)

    matching, missing = compare_skills(resume_skills, job_skills)

    score = calculate_similarity(resume_text_clean, job_text_clean)

    recommendations = recommend_for_skills(missing, recommendation_data)

    domain, projects = recommend_projects(job_description, domain_data, project_data)

    result = {
        "match_score": score,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matching_skills": matching,
        "missing_skills": missing,
        "recommendations": recommendations,
        "suggested_projects": projects,
        "detected_domain": domain
    }

    os.remove(upload_path)

    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
