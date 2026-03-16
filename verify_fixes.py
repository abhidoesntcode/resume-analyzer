import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), "backend"))

from skill_extractor import extract_skills

def test_symbol_extraction():
    print("Testing extraction with technical symbols...")
    test_text = "I have experience with Node.js, C#, and .NET development."
    skills = ["node.js", "c#", ".net", "java"]
    
    found = extract_skills(test_text, skills)
    print(f"Text: '{test_text}'")
    print(f"Skills to find: {skills}")
    print(f"Found: {found}")
    
    assert "node.js" in found
    assert "c#" in found
    assert ".net" in found
    assert "java" not in found
    
    print("✅ Symbol-based extraction test passed!")

if __name__ == "__main__":
    try:
        test_symbol_extraction()
        print("\nFix Verification SUCCESSFUL!")
    except Exception as e:
        print(f"\n❌ Fix Verification FAILED: {e}")
        sys.exit(1)
