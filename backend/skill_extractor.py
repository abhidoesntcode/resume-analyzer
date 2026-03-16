import re

def load_skills(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        skills = [line.strip().lower() for line in f.readlines() if line.strip()]
    return skills

def extract_skills(text, skills_list):
    text = text.lower()
    found = []
    for skill in skills_list:
        skill_lower = skill.lower()
        # Use lookbehind/lookahead for non-alphanumeric characters instead of \b
        # to correctly handle symbols like C#, .NET, Node.js
        pattern = r'(?<![a-zA-Z0-9])' + re.escape(skill_lower) + r'(?![a-zA-Z0-9])'
        if re.search(pattern, text):
            found.append(skill)
    return list(set(found))

def compare_skills(resume_skills, job_skills):
    resume_set = set(resume_skills)
    job_set = set(job_skills)
    missing = list(job_set - resume_set)
    matching = list(job_set & resume_set)
    return matching, missing
