
import json

def load_projects(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_domains(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def detect_domain(job_description, domain_keywords):
    job_description = job_description.lower()
    scores = {}

    for domain, keywords in domain_keywords.items():
        scores[domain] = sum(1 for k in keywords if k in job_description)

    if not scores:
        return None

    return max(scores, key=scores.get)

def recommend_projects(job_description, domain_keywords, project_data):
    domain = detect_domain(job_description, domain_keywords)
    if domain and domain in project_data:
        return domain, project_data[domain]
    return None, []
