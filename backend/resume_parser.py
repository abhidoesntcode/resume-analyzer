
import pdfplumber
import docx2txt

def parse_resume(file_path):
    text = ""
    try:
        if file_path.lower().endswith(".pdf"):
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + " "
        elif file_path.lower().endswith(".docx"):
            text = docx2txt.process(file_path)
        else:
            raise ValueError("Unsupported file format. Please upload PDF or DOCX.")
    except Exception as e:
        raise Exception(f"Error parsing file {file_path}: {str(e)}")
    
    if not text.strip():
        print(f"Warning: No text extracted from {file_path}")
        
    return text
