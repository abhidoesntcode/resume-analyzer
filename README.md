# 🧠 SmartMatch — AI-Powered Resume Analyzer

SmartMatch is a locally-hosted, privacy-first resume analyzer that compares your resume against a job description, extracts skills, calculates an ATS score, and recommends projects and learning resources to close skill gaps.

No sign-up. No external APIs. 100% runs on your machine.

---

## ✨ Features

- **Skill Extraction** — Canonical skill normalization with 500+ aliases (e.g. `ML` → `machine learning`, `HTML5` → `html`)
- **Keyword Gap Analysis** — Categorized by Critical / Important / Optional with priority weights
- **ATS Score** — Composite score across 5 dimensions with honest grading
- **Brevity & Parseability** — Detects multi-column PDFs, layout fragmentation, missing sections
- **Project Recommendations** — Domain-aware suggestions based on your skill gaps
- **Learning Resources** — Curated course/resource recommendations per missing skill
- **PDF Export** — Export the full analysis report as a PDF

---

## 🏗️ Project Structure

```
resume-analyzer/
├── backend/
│   ├── app.py                    # Flask API entry point
│   ├── skill_extractor.py        # Alias-aware skill extraction engine
│   ├── ats_engine.py             # ATS composite scoring & reports
│   ├── project_recommender.py    # Domain-aware project recommendations
│   ├── recommendation_engine.py  # Learning resource suggestions
│   ├── resume_parser.py          # PDF/DOCX text extraction
│   ├── similarity_engine.py      # TF-IDF based similarity scoring
│   └── text_preprocessing.py     # Text cleaning utilities
├── dataset/
│   ├── skills.txt                # 500+ canonical skill names
│   ├── skill_aliases.json        # Alias → canonical mappings
│   ├── skill_metadata.json       # Extraction precision controls (broad vs specific)
│   ├── job_domains.json          # Domain detection keyword sets
│   ├── projects.json             # Project recommendation database
│   └── recommendations.json      # Learning path database
├── frontend/
│   ├── index.html                # Upload page
│   ├── dashboard.html            # Analysis results dashboard
│   ├── processing.html           # Loading/processing page
│   └── theme.js                  # Light/dark theme toggle
├── uploads/                      # Temporary resume storage (auto-cleared)
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/abhidoesntcode/resume-analyzer.git
cd resume-analyzer
```

### 2. Create a virtual environment & install dependencies
```bash
python -m venv .venv
.venv\Scripts\activate       # Windows
# or: source .venv/bin/activate  # macOS/Linux

pip install -r requirements.txt
```

### 3. Start the backend
```bash
python backend/app.py
# Runs on http://127.0.0.1:5001
```

### 4. Start the frontend
```bash
cd frontend
python -m http.server 8080
# Open http://localhost:8080
```

---

## 🧮 ATS Scoring Breakdown

| Component | Weight | What It Measures |
|---|---|---|
| Skill Match | 45% | JD skill coverage from canonical extraction |
| Keyword Relevance | 15% | Non-skill JD phrases & high-value terms |
| Content Strength | 20% | Action verbs, quantifiable results, length |
| Section Score | 10% | Education, Skills, Experience, Contact present |
| Parseability | 10% | Layout quality, noise, multi-column detection |

**Labels:** Excellent ≥78 · Good ≥60 · Moderate ≥38 · Poor <38

---

## 📦 Requirements

```
flask
flask-cors
pdfplumber
python-docx
nltk
scikit-learn
numpy
scipy
```

---

## 🔒 Privacy

All processing is done **100% locally**. No resume data is sent to any external server. The `uploads/` folder stores files only during active processing.

---

*Built with Flask · pdfplumber · scikit-learn · Vanilla JS*
