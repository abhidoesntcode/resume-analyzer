from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import uuid

from resume_parser import parse_resume
from text_preprocessing import clean_text
from skill_extractor import (
    load_skills, load_aliases, load_skill_metadata,
    extract_skills, extract_skills_with_debug, extract_weighted_skills,
    compare_skills, classify_skill_gaps
)
from similarity_engine import calculate_similarity
from recommendation_engine import load_recommendations, recommend_for_skills
from project_recommender import load_projects, load_domains, recommend_projects
from ats_engine import calculate_ats_report

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR          = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_FILE       = os.path.join(BASE_DIR, "dataset", "skills.txt")
ALIASES_FILE      = os.path.join(BASE_DIR, "dataset", "skill_aliases.json")
METADATA_FILE     = os.path.join(BASE_DIR, "dataset", "skill_metadata.json")
RECOMMENDATIONS_FILE = os.path.join(BASE_DIR, "dataset", "recommendations.json")
PROJECTS_FILE     = os.path.join(BASE_DIR, "dataset", "projects.json")
DOMAINS_FILE      = os.path.join(BASE_DIR, "dataset", "job_domains.json")

UPLOAD_FOLDER = os.path.join(BASE_DIR, "backend", "uploads")
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# ─── Pre-load datasets ────────────────────────────────────────────────────────
skills_list       = load_skills(SKILLS_FILE)
skill_aliases     = load_aliases(ALIASES_FILE)
skill_metadata    = load_skill_metadata(METADATA_FILE)
recommendation_data = load_recommendations(RECOMMENDATIONS_FILE)
project_data      = load_projects(PROJECTS_FILE)
domain_data       = load_domains(DOMAINS_FILE)


@app.route("/analyze", methods=["POST"])
def analyze():
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400

    resume_file     = request.files["resume"]
    job_description = request.form.get("job_description", "")

    # Save with unique name to avoid collisions
    unique_filename = f"{uuid.uuid4()}_{resume_file.filename}"
    upload_path     = os.path.join(UPLOAD_FOLDER, unique_filename)
    resume_file.save(upload_path)

    try:
        resume_text = parse_resume(upload_path)
        with open(os.path.join(BASE_DIR, "resume_dump.txt"), "w", encoding="utf-8") as f:
            f.write(resume_text)
    except Exception as e:
        if os.path.exists(upload_path):
            os.remove(upload_path)
        return jsonify({"error": f"Failed to parse resume: {str(e)}"}), 500

    resume_text_clean = clean_text(resume_text)
    job_text_clean    = clean_text(job_description)

    # ── 1. Extract skills ─────────────────────────────────────────────────────
    # Resume: extract with context-validation and debug info
    resume_skill_debug = extract_skills_with_debug(
        resume_text, skills_list, skill_aliases, skill_metadata
    )
    resume_skills = sorted(list(resume_skill_debug.keys()))

    # JD: weighted extraction (used to drive gap severity and ATS penalty)
    job_skill_weights = extract_weighted_skills(
        job_description, skills_list, skill_aliases, skill_metadata
    )
    job_skills = sorted(list(job_skill_weights.keys()))

    # ── 2. Compare and classify gaps ─────────────────────────────────────────
    matching, missing = compare_skills(resume_skills, job_skills)

    # Weighted skill score: sum(matched weights) / sum(all JD weights) * 100
    total_job_weight  = sum(job_skill_weights.values())
    matched_weight    = sum(job_skill_weights[s] for s in matching)
    weighted_score    = (matched_weight / total_job_weight * 100) if total_job_weight > 0 else 0

    # Classify missing skills by severity
    gap_groups = classify_skill_gaps(missing, job_skill_weights)
    critical_gaps  = gap_groups["critical"]
    important_gaps = gap_groups["important"]
    optional_gaps  = gap_groups["optional"]

    # ── 3. TF-IDF similarity ──────────────────────────────────────────────────
    similarity_score = calculate_similarity(resume_text_clean, job_text_clean)

    # ── 4. Recommendations and personalized projects ──────────────────────────
    recommendations = recommend_for_skills(missing, recommendation_data)

    primary_domain, secondary_domains, projects, domain_scores_raw, domain_scores_normalized = recommend_projects(
        job_description,
        domain_data,
        project_data,
        missing_skills=missing,
        resume_skills=resume_skills
    )

    # ── 5. ATS Report (with gap severity passed in) ───────────────────────────
    ats_report = calculate_ats_report(
        resume_text,
        job_description,
        similarity_score,
        matching,
        job_skills,
        critical_gaps=critical_gaps,
        important_gaps=important_gaps,
        job_skill_weights=job_skill_weights
    )

    # ── 6. Assemble response ──────────────────────────────────────────────────
    result = {
        # Core analysis
        "match_score":          similarity_score,
        "weighted_skill_score": round(weighted_score, 2),
        "resume_skills":        resume_skills,
        "job_skills":           job_skills,
        "job_skill_weights":    job_skill_weights,
        "matching_skills":      matching,
        "missing_skills":       missing,

        # Gap severity groups
        "critical_skill_gaps":  critical_gaps,
        "important_skill_gaps": important_gaps,
        "optional_skill_gaps":  optional_gaps,

        # Recommendations
        "recommendations":      recommendations,

        # Project recommendations (rich objects: title, score, why_recommended, ...)
        "suggested_projects":   projects,
        "detected_domain":      primary_domain,
        "secondary_domains":    secondary_domains,

        # Domain scoring debug
        "domain_scores_raw":        domain_scores_raw,
        "domain_scores_normalized": domain_scores_normalized,

        # ATS fields (from ats_engine)
        **ats_report,

        # Skill extraction debug
        "skill_match_debug": {
            skill: info for skill, info in resume_skill_debug.items()
            if info.get("match_type") != "exact" or info.get("confidence") != "high"
        },
    }

    os.remove(upload_path)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
