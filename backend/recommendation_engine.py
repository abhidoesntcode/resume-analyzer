
import json

def load_recommendations(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def recommend_for_skills(missing_skills, recommendation_data):
    results = {}
    for skill in missing_skills:
        if skill in recommendation_data:
            results[skill] = recommendation_data[skill]
    return results
