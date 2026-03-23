import re

# ─── Constants ────────────────────────────────────────────────────────────────

# These generic words are downweighted in keyword relevance scoring.
# They appear in almost every resume and provide no signal.
GENERIC_FILLER = {
    "system", "systems", "application", "applications", "solution", "solutions",
    "platform", "platforms", "tool", "tools", "data", "model", "models",
    "process", "processing", "service", "services", "component", "components",
    "module", "modules", "project", "projects", "software", "hardware",
    "environment", "framework", "use", "using", "used", "work", "working",
    "worked", "implement", "implemented", "also", "various", "multiple",
    "large", "small", "new", "old", "good", "best", "high", "low",
    "management", "support", "general", "results", "result", "based",
    "related", "developed", "experience", "proficient", "knowledge", "understanding"
}

# English stopwords — ignored entirely during keyword relevance scoring
STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "as", "by", "from", "is", "are", "was", "were", "be",
    "been", "being", "have", "has", "had", "do", "does", "did", "will",
    "would", "could", "should", "may", "might", "shall", "can", "its",
    "it", "this", "that", "these", "those", "i", "we", "you", "he", "she",
    "they", "my", "our", "your", "their", "all", "any", "both", "each",
    "few", "more", "most", "other", "some", "such", "than", "then", "so",
    "not", "only", "same", "very", "just", "how", "what", "which", "who"
}

# Multi-word role-specific phrases get a bonus in keyword relevance.
# These are rare enough to be meaningful and hard to keyword-stuff.
HIGH_VALUE_PHRASES = [
    "object detection", "sentiment analysis", "exploratory data analysis",
    "continuous integration", "continuous deployment", "infrastructure as code",
    "natural language processing", "machine learning", "deep learning",
    "microservices architecture", "cloud deployment", "feature engineering",
    "data pipeline", "real-time processing", "distributed systems",
    "transfer learning", "reinforcement learning", "computer vision",
    "model deployment", "model training", "end-to-end", "zero-shot",
    "few-shot", "large language model", "retrieval augmented generation",
    "vector database", "event-driven architecture", "service mesh",
    "blue-green deployment", "chaos engineering", "site reliability",
    "test driven development", "behavior driven development",
    "agile methodology", "domain driven design", "api gateway",
    "full stack", "rest api", "graphql api", "microservice", "kubernetes cluster"
]


# ─── Section Detection ────────────────────────────────────────────────────────

def detect_sections(text):
    """Detects common resume sections in the text."""
    sections = {
        "education":   ["education", "academic", "qualification", "school", "university", "college", "scholastic"],
        "skills":      ["skills", "technical skills", "technologies", "core competencies", "tools", "expertise", "proficiencies"],
        "projects":    ["projects", "personal projects", "academic projects", "technical projects", "side projects"],
        "experience":  ["experience", "employment", "work history", "professional background", "internship", "professional experience"],
        "research":    ["research", "publications", "scholarly", "presentations"],
        "contact":     ["contact", "personal info", "address", "phone", "email", "linkedin", "github", "portfolio"],
        "summary":     ["summary", "profile", "objective", "about me", "professional summary"]
    }

    found_sections = {}
    text_lower = text.lower()

    for section, keywords in sections.items():
        found = False
        if section == "contact":
            if re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text):
                found = True
            elif re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text):
                found = True

        if not found:
            for kw in keywords:
                if re.search(r'\b' + re.escape(kw) + r'\b', text_lower):
                    found = True
                    break
        found_sections[section] = found

    return found_sections


# ─── Content Strength ─────────────────────────────────────────────────────────

def analyze_content_strength(text):
    """
    Analyzes resume quality via action verbs, quantitative language, and structure.

    Scoring:
    - Action verbs (up to 40 pts): 5pts each, max 8 verbs
    - Quantitative evidence (up to 30 pts): numbers with %, $, x multiplier (5pts each, max 6)
    - Length appropriateness (up to 30 pts): penalizes both too short and too long
    """
    action_verbs = [
        "built", "developed", "implemented", "designed", "created", "managed",
        "led", "optimized", "integrated", "automated", "architected", "deployed",
        "scaled", "debugged", "tested", "reduced", "improved", "increased",
        "delivered", "migrated", "refactored", "mentored", "launched", "streamlined",
        # Wider coverage for modern tech resumes
        "crafted", "engineered", "enhanced", "established", "revolutionized",
        "collaborated", "contributed", "executed", "maintained", "achieved",
        "enabled", "generated", "monitored", "configured", "secured", "analyzed",
        "extracted", "trained", "published", "shipped", "drove", "spearheaded"
    ]

    text_lower = text.lower()
    words = text.split()
    word_count = len(words)

    # Action verb score (5 pts each, up to 40) — uses word-boundary regex to prevent
    # substring false matches (e.g. 'led' inside 'delivered' or 'enabled')
    found_verbs = [v for v in action_verbs if re.search(r'\b' + v + r'\b', text_lower)]
    verb_score = min(len(found_verbs) * 5, 40)

    # Quantitative language: e.g., "20%", "$5k", "3x"
    # Use findall on each common form separately to avoid regex boundary issues with %
    quant_hits = (
        re.findall(r'\b\d+\s*%', text_lower) +
        re.findall(r'\$\d+', text_lower) +
        re.findall(r'\b\d+[xX]\b', text_lower) +
        re.findall(r'\b\d+\s*(percent|times|million|billion|thousand)\b', text_lower)
    )
    quant_score = min(len(quant_hits) * 5, 30)

    # Length score — calibrated to be fair to short but dense resumes.
    # Floor lowered from 100 to 60 so that 60-word resumes still get partial credit.
    if word_count < 60:
        length_score = 0
    elif word_count < 150:
        length_score = 10   # Short but present
    elif word_count < 200:
        length_score = 18
    elif word_count <= 500:
        length_score = 30   # Ideal range
    elif word_count <= 700:
        length_score = 20
    else:
        length_score = 10   # Too long

    total = min(verb_score + quant_score + length_score, 100)

    feedback = []
    if len(found_verbs) < 4:
        feedback.append("Use more strong action verbs (e.g. 'Implemented', 'Optimized', 'Architected') to describe your work.")
    else:
        feedback.append("Good use of action-oriented language in your descriptions.")

    if not quant_hits:
        feedback.append("Add quantitative impact metrics (e.g., 'Improved latency by 40%', 'Served 10k users') to strengthen credibility.")
    else:
        feedback.append("Quantitative achievements detected — these significantly strengthen your resume.")

    if word_count < 150:
        feedback.append("Resume content is quite short. Add more detail to projects or experience sections.")
    elif word_count > 700:
        feedback.append("Resume is quite long. Focus on your most impactful experiences.")
    else:
        feedback.append("Resume length is appropriate for ATS parsing.")

    return total, feedback


# ─── Brevity Label ────────────────────────────────────────────────────────────

def compute_brevity_label(text):
    """
    Returns a human-readable brevity label based on word count.
    Replaces the old static 'Check' / 'Fix Needed' label in the UI.

    Labels:
        Too Short  — < 150 words (likely missing detail)
        Good       — 150-500 words (ideal range)
        Moderate   — 500-700 words (slightly long)
        Dense      — > 700 words (too long for most ATS)
    """
    wc = len(text.split())
    if wc < 150:
        return "Too Short"
    elif wc <= 500:
        return "Good"
    elif wc <= 700:
        return "Moderate"
    else:
        return "Dense"


# ─── Parseability ─────────────────────────────────────────────────────────────

def analyze_parseability(text, sections_found):
    """Strict rule-based parseability analysis."""
    issues = []
    score = 100
    word_count = len(text.split())

    # 1. Length checks
    if word_count < 50:
        score -= 40
        issues.append("Resume text is extremely short — may indicate a failed extraction or empty file.")
    elif word_count < 150:
        score -= 15
        issues.append("Resume text appears relatively short for a detailed professional profile.")

    # 2. Contact info
    if not re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text):
        score -= 20
        issues.append("No email address detected. ATS systems require contactable candidates.")

    # 3. Essential sections
    essential_sections = ["education", "skills", "contact"]
    missing_essentials = [s for s in essential_sections if not sections_found.get(s)]
    if missing_essentials:
        score -= len(missing_essentials) * 15
        issues.append(f"Missing key section headings: {', '.join(missing_essentials)}.")

    # 4. Noise detection (non-alphanumeric ratio)
    if word_count > 0:
        noise_chars = len(re.findall(r'[^a-zA-Z0-9\s.,()\-]', text))
        noise_ratio = noise_chars / max(len(text), 1)
        if noise_ratio > 0.15:
            score -= 20
            issues.append("High non-alphanumeric noise — may interfere with parsing (check for special characters or tables).")

    # 5. Fragmentation check — key signal for multi-column PDF layouts.
    # Multi-column PDFs get parsed into many very short lines (1-2 words each).
    # Threshold raised from < 3 to < 4 to catch more multi-column cases.
    # Penalty raised from -20 to -25 to prevent "Excellent" on fragmented layouts.
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    if len(lines) > 0:
        avg_line_length = word_count / len(lines)
        if avg_line_length < 4:
            score -= 25
            issues.append("Possible multi-column layout detected (very short average line length). Multi-column PDFs often confuse ATS parsers — consider a single-column format.")
        elif avg_line_length < 7:  # raised from 6 to reduce false fragmentation warnings
            score -= 8
            issues.append("Layout may contain some fragmentation. Ensure your PDF exports cleanly as continuous text.")

    score = max(score, 0)

    if score >= 85:   label = "Excellent"
    elif score >= 70: label = "Good"
    elif score >= 50: label = "Moderate"
    else:             label = "Poor"

    return score, label, issues


# ─── Keyword Relevance ────────────────────────────────────────────────────────

def calculate_keyword_relevance(resume_text, job_description, already_matched_skills):
    """
    Computes a keyword relevance score that is complementary to skill_match_score.

    Key design principles:
    1. Strip stopwords and generic filler — they add noise, not signal.
    2. De-duplicate keywords so keyword stuffing doesn't inflate scores.
    3. Reward multi-word high-value phrases more than isolated single words.
    4. Do NOT count the same words already counted in skill_match_score.

    Returns (score: float 0-100, terms_used: list, penalized_terms: list)
    """
    resume_lower = resume_text.lower()
    jd_lower     = job_description.lower()

    # ── Phase 1: Find high-value phrases first ────────────────────────────────
    phrase_score = 0
    phrase_hits  = []
    for phrase in HIGH_VALUE_PHRASES:
        if phrase in jd_lower and phrase in resume_lower:
            phrase_score += 4   # Each matching role-specific phrase is worth 4 pts
            phrase_hits.append(phrase)
    phrase_score = min(phrase_score, 40)  # Cap phrase contribution at 40

    # ── Phase 1.5: Skill coherence bonus ─────────────────────────────────────
    # After stripping already-matched skills from keyword relevance, the remaining
    # signal becomes very thin — even strong resumes may score near 0 on this component.
    # A high skill match implicitly proves the candidate has the right domain vocabulary,
    # so we award a proportional bonus to prevent unfair score deflation.
    # Bonus = 25% of skill_match_score, capped at 25 pts.
    already_matched_lower = {s.lower() for s in already_matched_skills}
    skill_match_pct = len(already_matched_lower) / max(len(already_matched_lower) + 1, 1) * 100
    # We compute this from the actual passed-in set
    coherence_bonus = 0

    # ── Phase 2: Unique keyword matching ─────────────────────────────────────
    # Extract meaningful JD words (exclude stopwords, filler, and skill words already matched)

    def clean_words(text):
        tokens = re.findall(r'\b[a-z][a-z0-9+#\-\.]+\b', text.lower())
        return {
            t for t in tokens
            if t not in STOPWORDS
            and t not in GENERIC_FILLER
            and len(t) > 2
        }

    jd_words     = clean_words(jd_lower)
    resume_words = clean_words(resume_lower)

    # Subtract already-matched skill words from JD signal (no double-counting)
    meaningful_jd = jd_words - already_matched_lower
    keyword_hits  = meaningful_jd & resume_words

    # Unique keyword score: 3 pts each, cap at 40
    penalized = [w for w in clean_words(jd_lower) - meaningful_jd if w in resume_words]
    keyword_score = min(len(keyword_hits) * 3, 40)

    # Skill coherence bonus: proportional to fraction of JD skills already matched.
    # Prevents unfair deflation when all domain terms were already absorbed by skill_match.
    matched_count = len(already_matched_lower)
    jd_word_count_total = len(clean_words(jd_lower))
    if jd_word_count_total > 0:
        coherence_bonus = min(matched_count / max(jd_word_count_total, 1) * 100, 25)
    else:
        coherence_bonus = 0

    final = min(phrase_score + keyword_score + coherence_bonus, 100)
    return final, sorted(phrase_hits) + sorted(keyword_hits), sorted(penalized)


# ─── ATS Report ───────────────────────────────────────────────────────────────

def calculate_ats_report(
    resume_text,
    job_description,
    match_score,
    matching_skills,
    job_skills,
    critical_gaps=None,
    important_gaps=None,
    job_skill_weights=None
):
    """
    Compiles the full ATS report with de-inflated, realistic scoring.

    Scoring weights:
        skill_match_score       45%  — exact canonical skill coverage vs JD
        keyword_relevance_score 15%  — non-skill JD terms & high-value phrases
        content_strength_score  20%  — action verbs, quantitative impact, length
        section_score           10%  — structural completeness (education, skills, etc.)
        parseability_score      10%  — format health, contact info, noise ratio

    Penalties:
        - Missing critical skills (weight >=3) → -2.5 pts each (capped at -12)
        - Missing important skills (weight==2) → -0.5 pts each (capped at -5)
        - "Excellent" requires >=78 AND fewer than 2 critical gaps
    """
    critical_gaps  = critical_gaps  or []
    important_gaps = important_gaps or []
    job_skill_weights = job_skill_weights or {}

    sections_found  = detect_sections(resume_text)
    content_score, content_feedback = analyze_content_strength(resume_text)
    parse_score, parse_label, parse_issues = analyze_parseability(resume_text, sections_found)

    # Skill Match Score
    skill_match_score = (len(matching_skills) / len(job_skills) * 100) if job_skills else 0

    # Keyword Relevance Score (de-duplicated, no double-counting with skill_match)
    keyword_relevance_score, kw_terms_used, penalized_terms = calculate_keyword_relevance(
        resume_text, job_description, already_matched_skills=matching_skills
    )

    # Section Score
    section_score = (sum(1 for s in sections_found.values() if s) / len(sections_found)) * 100

    # ── Base composite score ──────────────────────────────────────────────────
    # Weights (calibrated for realism):
    #   skill_match      45%  — primary signal: canonical skills are the clearest evidence
    #   keyword_relevance 15%  — complementary; not penalized if skill_match already high
    #   content_strength  20%  — verbs, quantitative evidence, appropriate length
    #   section_score     10%  — structural completeness
    #   parseability      10%  — format correctness
    base_score = (
        0.45 * skill_match_score +
        0.15 * keyword_relevance_score +
        0.20 * content_score +
        0.10 * section_score +
        0.10 * parse_score
    )

    # ── Gap Penalties (calibrated to penalize without collapsing strong resumes) ──
    # Old: -4/critical (cap -20), -1/important (cap -10)
    # New: -2.5/critical (cap -12), -0.5/important (cap -5)
    # Rationale: penalties enforce realism but should not override a 75%+ skill match.
    critical_penalty  = min(len(critical_gaps) * 2.5, 12)
    important_penalty = min(len(important_gaps) * 0.5, 5)
    final_score = max(base_score - critical_penalty - important_penalty, 0)

    # ── ATS Label (calibrated thresholds) ────────────────────────────────────
    # Old: Excellent ≥82, Good ≥65, Moderate ≥45
    # New: Excellent ≥78 AND <2 critical, Good ≥60, Moderate ≥38
    # Rationale: real-world ATS labels should map to realistic score distributions.
    if final_score >= 78 and len(critical_gaps) < 2:
        ats_label = "Excellent"
    elif final_score >= 60:
        ats_label = "Good"
    elif final_score >= 38:
        ats_label = "Moderate"
    else:
        ats_label = "Poor"

    brevity_label = compute_brevity_label(resume_text)

    return {
        "ats_score": round(final_score, 1),
        "ats_breakdown": {
            "skill_match_score":       round(skill_match_score, 1),
            "keyword_relevance_score": round(keyword_relevance_score, 1),
            "resume_section_score":    round(section_score, 1),
            "content_strength_score":  round(content_score, 1),
            "parseability_score":      round(parse_score, 1),
            "critical_gap_penalty":    -round(critical_penalty, 1),
            "important_gap_penalty":   -round(important_penalty, 1),
        },
        "ats_label":               ats_label,
        "brevity_label":           brevity_label,
        "parseability_label":      parse_label,
        "parseability_issues":     parse_issues,
        "sections_found":          sections_found,
        "content_strength_feedback": content_feedback,
        # Debug transparency fields
        "keyword_relevance_terms_used": kw_terms_used[:20],
        "penalized_generic_terms":      penalized_terms[:20],
    }
