import re
import json


# ─── Noise Blocklist ──────────────────────────────────────────────────────────
# These canonical names are too generic/ambiguous to be meaningful as top-level
# output skills. They may still exist in aliases.json for routing purposes, but
# they must NEVER appear in the final extracted or matched/missing skill lists.
# Add a canonical here if it produces noisy output without clear signal value.
NOISY_SKILL_BLOCKLIST = {
    "web", "logic", "api", "ui", "ux", "server",
    "database", "databases", "optimization", "deployment", "automation",
    "testing", "security", "networking", "operating systems",
    # These were renamed in aliases.json but old forms may still appear:
    "frontend", "backend", "fullstack",
    "frontend development", "backend development", "full stack development",
}


def load_skills(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return [line.strip().lower() for line in f if line.strip()]


def load_aliases(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def load_skill_metadata(file_path):
    """Load skill_metadata.json which defines broad vs specific skills
    and context requirements for broad skill validation."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Strip comments keys (keys starting with "_")
        return {k: v for k, v in data.items() if not k.startswith("_")}
    except FileNotFoundError:
        return {}


# ─── Internal Helpers ─────────────────────────────────────────────────────────

def _make_pattern(term):
    """Word-boundary-aware regex for a term. Handles multi-word phrases."""
    return r'(?<![a-zA-Z0-9])' + re.escape(term.lower()) + r'(?![a-zA-Z0-9])'


def _context_window(text, match_start, window=150):
    """Return the text surrounding a match position."""
    return text[max(0, match_start - window): match_start + window]


def _passes_context_check(text, skill_canonical, matched_term, skill_meta):
    """
    For a broad/context-required skill, verify that at least one of its
    required context terms appears within a 150-char window of the match.

    Returns (passes: bool, matched_context: str | None)
    """
    meta = skill_meta.get(skill_canonical)
    if not meta or not meta.get("requires_context", False):
        return True, None  # Specific skill — always passes

    context_terms = meta.get("context_terms", [])
    if not context_terms:
        return True, None

    pattern = _make_pattern(matched_term)
    for m in re.finditer(pattern, text):
        window = _context_window(text, m.start())
        for ctx in context_terms:
            if re.search(_make_pattern(ctx), window):
                return True, ctx  # Found context evidence near the skill match
    return False, None


# ─── Core Extraction ──────────────────────────────────────────────────────────

def extract_skills(text, skills_list, aliases=None, skill_metadata=None):
    """
    Extract canonical skills from text with:
    1. Word-boundary-safe regex matching
    2. Alias normalization (e.g., 'aws' → 'amazon web services')
    3. Context-window validation for broad/ambiguous skills
    4. Deduplication via inverse alias mapping

    Returns a sorted list of canonical skill strings.
    """
    return list(
        extract_skills_with_debug(text, skills_list, aliases, skill_metadata).keys()
    )


def extract_skills_with_debug(text, skills_list, aliases=None, skill_metadata=None):
    """
    Same as extract_skills() but returns a dict with internal metadata:
    { canonical_skill: { match_type, confidence, context_matched } }

    Used for debug output in /analyze response.
    """
    text_lower = text.lower()
    # Normalize whitespace to fix fragmented PDF multi-word regex failures (e.g. "Machine\nLearning")
    text_lower = re.sub(r'\s+', ' ', text_lower)
    
    skill_metadata = skill_metadata or {}
    aliases = aliases or {}

    # Build inverse alias map: alias → canonical
    alias_to_canonical = {}
    for canonical, alias_list in aliases.items():
        for alias in alias_list:
            alias_to_canonical[alias.lower()] = canonical.lower()

    found = {}  # { canonical: { match_type, confidence, context_matched } }

    # ── Step 1: Alias-based extraction ────────────────────────────────────────
    # Iterate alias lists; if any alias matches, add the canonical form.
    # This handles abbreviations (ml, nlp, aws, sklearn) and synonyms.
    for canonical, alias_list in aliases.items():
        canonical_lower = canonical.lower()
        if canonical_lower in found:
            continue  # already found via earlier alias

        for alias in alias_list:
            pattern = _make_pattern(alias.lower())
            if re.search(pattern, text_lower):
                # Skip noisy/generic canonical names
                if canonical_lower in NOISY_SKILL_BLOCKLIST:
                    break

                # Validate broad skills against context
                passes, ctx = _passes_context_check(text_lower, canonical_lower, alias.lower(), skill_metadata)
                if not passes:
                    continue  # Broad skill found via alias but no context → skip

                found[canonical_lower] = {
                    "match_type": "alias",
                    "confidence": "high",
                    "context_matched": ctx
                }
                break  # Only add the canonical once per alias group

    # ── Step 2: Direct skills list extraction ─────────────────────────────────
    # Check raw skills list. Skip if skill is already found or is an alias
    # for a canonical that's already in found (deduplication).
    for skill in skills_list:
        skill_lower = skill.lower()

        # Skip if already in results
        if skill_lower in found:
            continue

        # Skip noisy/generic canonical names
        if skill_lower in NOISY_SKILL_BLOCKLIST:
            continue

        # Skip if this skill is an alias for a canonical we already found
        canonical_parent = alias_to_canonical.get(skill_lower)
        if canonical_parent and canonical_parent in found:
            continue

        # Check if the skill appears in text (word-boundary safe)
        pattern = _make_pattern(skill_lower)
        if not re.search(pattern, text_lower):
            continue

        # For broad/context-required skills, validate context window
        passes, ctx = _passes_context_check(text_lower, skill_lower, skill_lower, skill_metadata)
        if not passes:
            continue  # Broad skill without supporting context → skip (false positive prevention)

        found[skill_lower] = {
            "match_type": "exact",
            "confidence": "high" if skill_metadata.get(skill_lower, {}).get("type") == "specific" else "medium",
            "context_matched": ctx
        }

    # Return alphabetically sorted
    return dict(sorted(found.items()))


# ─── Weighted Skill Extraction (for JD) ───────────────────────────────────────

def extract_weighted_skills(text, skills_list, aliases=None, skill_metadata=None):
    """
    Extracts skills from a JD and assigns importance weights based on surrounding
    context markers (e.g., 'required', 'nice to have').

    Returns: { canonical_skill: weight }   (weight: 1=optional, 2=normal, 3=required)
    """
    text_lower = text.lower()

    HIGH_MARKERS = [
        "must have", "required", "strong knowledge of", "strong understanding of",
        "hands-on experience with", "proficient in", "expertise in", "essential",
        "mandatory", "minimum requirement", "core skill"
    ]
    MEDIUM_MARKERS = [
        "experience with", "knowledge of", "familiarity with", "working knowledge of",
        "understanding of", "ability to", "comfortable with", "skilled in"
    ]
    LOW_MARKERS = [
        "nice to have", "preferred", "good to have", "plus", "optional",
        "desired", "bonus", "advantageous"
    ]

    detected_skills = extract_skills(text, skills_list, aliases, skill_metadata)

    high_regex = "|".join(re.escape(m) for m in HIGH_MARKERS)
    medium_regex = "|".join(re.escape(m) for m in MEDIUM_MARKERS)
    low_regex = "|".join(re.escape(m) for m in LOW_MARKERS)

    weighted_skills = {}

    for skill in detected_skills:
        skill_pattern = _make_pattern(skill)
        best_weight = 2   # default: medium
        marker_found = False

        for match in re.finditer(skill_pattern, text_lower):
            # Look at up to 60 chars before the skill, bounded by the last sentence end
            start = max(0, match.start() - 60)
            context = text_lower[start:match.start()]
            if "." in context:
                context = context.split(".")[-1]

            high_hits  = [(m.end(), 3) for m in re.finditer(high_regex,   context)]
            med_hits   = [(m.end(), 2) for m in re.finditer(medium_regex, context)]
            low_hits   = [(m.end(), 1) for m in re.finditer(low_regex,    context)]
            all_hits   = sorted(high_hits + med_hits + low_hits, key=lambda x: x[0], reverse=True)

            if all_hits:
                marker_found = True
                w = all_hits[0][1]
                if w > best_weight:
                    best_weight = w

        weighted_skills[skill] = best_weight if marker_found else 2

    return weighted_skills


# ─── Skill Comparison ─────────────────────────────────────────────────────────

def compare_skills(resume_skills, job_skills):
    """Returns (matching, missing) lists comparing resume vs JD skills."""
    resume_set = set(resume_skills)
    job_set    = set(job_skills)
    missing    = sorted(list(job_set - resume_set))
    matching   = sorted(list(job_set & resume_set))
    return matching, missing


# ─── Gap Severity Classification ──────────────────────────────────────────────

def classify_skill_gaps(missing_skills, job_skill_weights):
    """
    Classifies missing skills into severity buckets using JD skill weights.

    - critical:  weight >= 3  (explicitly required / must-have)
    - important: weight == 2  (standard expectation)
    - optional:  weight == 1  (nice-to-have)
    - unweighted: skills missing from JD but not weighted (treat as important)

    Returns:
        { "critical": [...], "important": [...], "optional": [...] }
    """
    critical  = []
    important = []
    optional  = []

    for skill in missing_skills:
        w = job_skill_weights.get(skill, 2)  # default to important if not weighted
        if w >= 3:
            critical.append(skill)
        elif w == 2:
            important.append(skill)
        else:
            optional.append(skill)

    return {
        "critical":  sorted(critical),
        "important": sorted(important),
        "optional":  sorted(optional)
    }
