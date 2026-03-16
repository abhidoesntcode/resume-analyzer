import sys
import os
import re

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), "backend"))

from skill_extractor import extract_skills

def test_skill_extraction():
    print("Testing skill extraction accuracy...")
    test_text = "I am a Javascript developer and I know some Java."
    skills = ["java", "javascript", "python"]
    
    found = extract_skills(test_text, skills)
    print(f"Text: '{test_text}'")
    print(f"Skills to find: {skills}")
    print(f"Found: {found}")
    
    assert "javascript" in found
    assert "java" in found
    
    test_text_2 = "I am a Javascript developer."
    found_2 = extract_skills(test_text_2, skills)
    print(f"Text: '{test_text_2}'")
    print(f"Found: {found_2}")
    
    assert "javascript" in found_2
    assert "java" not in found_2, "Error: 'java' found in 'javascript' (false positive)"
    
    print("✅ Skill extraction test passed!")

def test_paths():
    print("Testing absolute paths...")
    # Manually define paths to test logic in app.py logic
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    SKILLS_FILE = os.path.join(BASE_DIR, "dataset", "skills.txt")
    RECOMMENDATIONS_FILE = os.path.join(BASE_DIR, "dataset", "recommendations.json")
    PROJECTS_FILE = os.path.join(BASE_DIR, "dataset", "projects.json")
    DOMAINS_FILE = os.path.join(BASE_DIR, "dataset", "job_domains.json")
    
    for f in [SKILLS_FILE, RECOMMENDATIONS_FILE, PROJECTS_FILE, DOMAINS_FILE]:
        if os.path.isabs(f):
            print(f"✅ Path is absolute: {f}")
        else:
            print(f"❌ Path is NOT absolute: {f}")
            # This is expected for our manual test since we use BASE_DIR
        
        if os.path.exists(f):
            print(f"✅ File exists: {f}")
        else:
            print(f"❌ File does NOT exist: {f}")
            # Fail only if file should exist
            if "dataset" in f:
                 sys.exit(1)

if __name__ == "__main__":
    try:
        test_skill_extraction()
        test_paths()
        print("\nAll backend verifications SUCCESSFUL!")
    except Exception as e:
        print(f"\n❌ Verification FAILED: {e}")
        sys.exit(1)
