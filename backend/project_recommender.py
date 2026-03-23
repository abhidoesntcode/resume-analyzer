import json
import re


def load_projects(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_domains(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def detect_domains(job_description, domain_keywords):
    """
    Detect relevant domains using weighted, normalized scoring.

    Each domain has keywords with individual weights (high = specific, low = generic).
    Score formula:
        raw_score  = sum(weight of matched keywords)
        max_score  = sum(weight of ALL keywords in domain)
        normalized = raw_score / max_score   (range 0.0 to 1.0)

    Secondary domains are only returned when:
        - their normalized score >= 70% of the primary domain score  (relative threshold)
        - their normalized score >= 0.08 (minimum absolute confidence)

    No hardcoded domain boosts are applied. Specificity is encoded in the weights.
    """
    jd_lower = job_description.lower()
    raw_scores = {}
    normalized_scores = {}

    for domain, kw_weights in domain_keywords.items():
        max_score = sum(kw_weights.values())
        if max_score == 0:
            continue

        # Sum weights for every keyword that appears in the JD
        matched_score = sum(
            weight for kw, weight in kw_weights.items()
            if kw.lower() in jd_lower
        )

        if matched_score > 0:
            raw_scores[domain] = matched_score
            normalized_scores[domain] = round(matched_score / max_score, 4)

    if not normalized_scores:
        return None, [], {}, {}

    # Sort domains by normalized score descending
    sorted_domains = sorted(normalized_scores.items(), key=lambda x: x[1], reverse=True)

    primary_domain, primary_score = sorted_domains[0]

    # Minimum confidence: domain must score at least 8% of its max possible weight
    MIN_CONFIDENCE = 0.08
    # Relative threshold: secondary must be at least 40% as strong as primary.
    # A 70% threshold was too strict — mixed JDs naturally have one dominant signal,
    # with secondary domains scoring 25-55% of primary. 40% catches real mixed cases
    # while still blocking noise (which typically scores <15% of primary).
    SECONDARY_RATIO = 0.40

    if primary_score < MIN_CONFIDENCE:
        # Even the best domain has too little evidence — return None
        return None, [], raw_scores, normalized_scores

    secondary_domains = [
        domain for domain, score in sorted_domains[1:]
        if score >= primary_score * SECONDARY_RATIO
        and score >= MIN_CONFIDENCE
    ]

    return primary_domain, secondary_domains, raw_scores, normalized_scores


def _text_word_set(text):
    """Return a set of lowercase words from text."""
    return set(re.findall(r'\b\w+\b', text.lower()))


def rank_projects(projects, job_description, missing_skills, resume_skills):
    """
    Rank a list of rich project objects using a three-component scoring formula:

    project_score = 0.45 * jd_score + 0.35 * missing_skill_score + 0.20 * candidate_fit_score

    Components:
    - jd_score:            overlap between JD keywords and project title + skills + description
    - missing_skill_score: fraction of project skills that cover the candidate's missing skills
    - candidate_fit_score: fraction of project skills already in the candidate's resume
    """
    jd_words = _text_word_set(job_description)
    missing_set = set(s.lower() for s in missing_skills)
    resume_set = set(s.lower() for s in resume_skills)

    ranked = []

    for project in projects:
        title = project.get("title", "")
        p_skills = [s.lower() for s in project.get("skills", [])]
        description = project.get("description", "")

        # --- Component A: JD Relevance ---
        # Words in title, skills, and description vs JD words
        project_words = (
            _text_word_set(title)
            | set(p_skills)
            | _text_word_set(description)
        )
        jd_overlap = jd_words & project_words
        # Normalize against the project content size (avoid favouring long descriptions)
        jd_score = len(jd_overlap) / max(len(project_words), 1)

        # --- Component B: Missing Skill Coverage ---
        # How many of the candidate's missing skills are in this project's skills?
        missing_covered = missing_set & set(p_skills)
        missing_score = len(missing_covered) / max(len(missing_set), 1)

        # --- Component C: Candidate Fit ---
        # How many project skills align with the candidate's existing resume skills?
        resume_matched = resume_set & set(p_skills)
        fit_score = len(resume_matched) / max(len(p_skills), 1)

        # --- Composite Score ---
        composite = (0.45 * jd_score) + (0.35 * missing_score) + (0.20 * fit_score)

        # Build ranking explanation (why_recommended)
        why = []
        if jd_overlap:
            why.append(f"Matches JD terms: {', '.join(sorted(jd_overlap)[:5])}")
        if missing_covered:
            why.append(f"Covers missing skills: {', '.join(sorted(missing_covered))}")
        if resume_matched:
            why.append(f"Fits your background: {', '.join(sorted(resume_matched)[:4])}")

        ranked.append({
            "title": title,
            "score": round(composite, 4),
            "skills": p_skills,
            "description": description,
            "matched_jd_terms": sorted(jd_overlap),
            "covered_missing_skills": sorted(missing_covered),
            "matched_resume_strengths": sorted(resume_matched),
            "why_recommended": why if why else ["General relevance to your role"]
        })

    # Sort by composite score descending, then title for stability
    ranked.sort(key=lambda x: (-x["score"], x["title"]))
    return ranked


def recommend_projects(job_description, domain_keywords, project_data, missing_skills=None, resume_skills=None):
    """
    Recommend personalized, ranked projects based on:
    - Weighted normalized domain detection
    - JD relevance
    - Missing skill gap coverage
    - Candidate skill profile fit

    Returns:
        primary_domain: str or None
        secondary_domains: list of str
        ranked_projects: list of rich project dicts
        domain_scores_raw: dict of raw domain scores
        domain_scores_normalized: dict of normalized 0-1 scores
    """
    missing_skills = missing_skills or []
    resume_skills = resume_skills or []

    primary_domain, secondary_domains, raw_scores, norm_scores = detect_domains(
        job_description, domain_keywords
    )

    if not primary_domain:
        return None, [], [], raw_scores, norm_scores

    # Pool projects: primary domain first, then secondary
    all_potential_projects = []
    seen_titles = set()

    for domain in [primary_domain] + secondary_domains:
        if domain in project_data:
            for proj in project_data[domain]:
                t = proj.get("title", "")
                if t not in seen_titles:
                    seen_titles.add(t)
                    all_potential_projects.append(proj)

    # Rank the combined pool using the personalized scoring formula
    ranked_projects = rank_projects(
        all_potential_projects, job_description, missing_skills, resume_skills
    )

    return primary_domain, secondary_domains, ranked_projects, raw_scores, norm_scores
