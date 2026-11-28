# MatchLens | Candidate-Job Suitability & Evidence Engine

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests: Passing](https://img.shields.io/badge/Tests-12%2F12%20Passed-brightgreen.svg)](#testing--verification)
[![Offline ML](https://img.shields.io/badge/ML-100%25%20Offline-blueviolet.svg)](#offline-ml-pipeline)

MatchLens is an intelligent, evidence-grounded machine learning application built for the **CampusPe AI/ML Internship Technical Assessment**. It evaluates candidate-job suitability across technical skills, experience tenure, qualifications, contextual relevance, and job-specific constraints.

Unlike naive text similarity or keyword search—which routinely produce false positives on hard negatives—MatchLens enforces a strict **three-condition verification rule** for every skill, distinguishes unverified tenure from confirmed shortfalls, and handles alternative requirements like *"Python or Java"* without penalty.

---

## Key System Highlights
- **100% Local & Offline**: Operates completely on local CPU without OpenAI, Gemini, hosted embeddings, or paid APIs.
- **Strict 3-Condition Skill Rule**:
  1. Concrete, named skill requested by the Job Description.
  2. Affirmative evidence in the resume for that exact skill or defensible alias.
  3. Response quotes both JD requirement and exact resume source snippet.
- **Stop-Term Blacklist**: Non-skills like *"Bengaluru"*, *"hands-on"*, *"strong"*, *"fast-paced"* can NEVER appear as skills.
- **High ML Generalization**:
  - Selected Model: **Gradient Boosting Classifier** (100 trees, max depth 4)
  - **Macro F1**: **0.9221** on locked test set | **0.9608** on held-out out-of-domain role family.
  - **False Suitable Rate**: **0.0% (0/10)** on test set.
  - **Median Inference Latency**: **5.24 ms** per pair on single-core CPU.
- **Dual UI Support**:
  1. Primary: **FastAPI + React + TypeScript** responsive review tool.
  2. Secondary: Carefully styled **Streamlit** application (`app_streamlit.py`).

---

## Assignment Requirements Checklist

| Requirement | Implementation / Documentation Location | Verification Status |
| :--- | :--- | :--- |
| **Document Parsing & PDF Extraction** | [`matchlens/parsing/pdf_parser.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/parsing/pdf_parser.py), [`matchlens/parsing/text_cleaner.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/parsing/text_cleaner.py) | **Verified** (pypdf, scanned PDF detection, PII scrubbing) |
| **Requirement & Evidence Engine** | [`matchlens/requirements/extractor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/requirements/extractor.py), [`matchlens/evidence/assessor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/assessor.py) | **Verified** (3-condition matching, stop-term blacklist) |
| **Handling Alternatives ("Python or Java")** | [`matchlens/requirements/extractor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/requirements/extractor.py#L75-L87) | **Verified** (Regression Case C passing) |
| **Duration Shortfall vs Unverified** | [`matchlens/evidence/experience.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/experience.py), [`matchlens/evidence/assessor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/assessor.py#L320-L380) | **Verified** (Regression Case D passing) |
| **Coursework vs Professional Experience** | [`matchlens/evidence/matcher.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/matcher.py), [`matchlens/evidence/assessor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/assessor.py#L250-L290) | **Verified** (Regression Case E passing) |
| **Model Comparison (Baseline + 3 ML Models)** | [`matchlens/modeling/train.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/modeling/train.py), [`docs/model_experiments.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/model_experiments.md) | **Verified** (Baseline, LogReg, RF, GBoost) |
| **Feature Ablation Study** | [`matchlens/modeling/train.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/modeling/train.py#L180-L195) | **Verified** (Mandatory evidence removal measured) |
| **Held-Out Domain Evaluation** | [`matchlens/modeling/train.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/modeling/train.py#L205-L215) | **Verified** (Mobile & Cybersecurity evaluated separately) |
| **5+ Statistical EDA Findings & Figures** | [`matchlens/modeling/eda_analyzer.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/modeling/eda_analyzer.py), [`docs/eda_findings.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/eda_findings.md) | **Verified** (5 high-res plots saved in `plots/`) |
| **5+ Error Analysis Case Studies** | [`docs/error_analysis.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/error_analysis.md) | **Verified** (Detailed root-cause & measurable fixes) |
| **Six PDF Critical Thinking Responses** | [`docs/critical_thinking.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/critical_thinking.md) | **Verified** (Full theoretical and experimental answers) |
| **Public Callable API `predict()`** | [`predict.py`](file:///c:/Visual%20Studio/Campus_Pe/predict.py), [`matchlens/inference.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/inference.py) | **Verified** (JSON-serializable dict) |
| **7 Release-Blocking Regression Tests** | [`tests/test_regression_cases.py`](file:///c:/Visual%20Studio/Campus_Pe/tests/test_regression_cases.py) | **Verified** (Cases A through G 100% passing) |
| **Complete UI with Compare & Benchmark Tabs** | [`frontend/`](file:///c:/Visual%20Studio/Campus_Pe/frontend/), [`app.py`](file:///c:/Visual%20Studio/Campus_Pe/app.py), [`app_streamlit.py`](file:///c:/Visual%20Studio/Campus_Pe/app_streamlit.py) | **Verified** (FastAPI React SPA + Streamlit) |

---

## Directory Structure
```
c:\Visual Studio\Campus_Pe/
├── matchlens/
│   ├── config.py              # Constants, vocabulary version, thresholds, paths
│   ├── parsing/
│   │   ├── pdf_parser.py      # pypdf text extraction with scanned PDF detection
│   │   └── text_cleaner.py    # Text normalization & PII scrubbing
│   ├── taxonomy/
│   │   └── skills_vocab.py    # Versioned skill vocabulary (C++, C#, .NET, Java vs JS, Go/R)
│   ├── requirements/
│   │   ├── clause_classifier.py # Clause classification (Skill, Exp, Qual, Location, Other)
│   │   ├── extractor.py       # Mandatory, preferred, and alternative extraction
│   │   └── schema.py          # Requirement & Evidence data models
│   ├── evidence/
│   │   ├── matcher.py         # 3-condition skill matching with negation & coursework detection
│   │   ├── experience.py      # Tenure extraction & shortfall vs unverified logic
│   │   ├── qualifications.py  # Degree completion verification (completed vs in-progress)
│   │   └── assessor.py        # Core assessment engine
│   ├── modeling/
│   │   ├── dataset_generator.py # Synthetic dataset (256 pairs across 5 role families)
│   │   ├── feature_extractor.py # Evidence features + train-only TF-IDF
│   │   ├── eda_analyzer.py    # 5 statistical EDA findings & plots generator
│   │   └── train.py           # Training, ablation, held-out evaluation & serialization
│   └── inference.py           # Core inference engine and override policy
├── predict.py                 # Callable API function predict(resume, job_description)
├── app.py                     # FastAPI backend serving REST API + built React SPA
├── app_streamlit.py           # Carefully styled alternative Streamlit application
├── frontend/                  # React + TypeScript + Vite UI
│   ├── src/
│   │   ├── components/        # AnalyzeView, CompareView, EvaluationView
│   │   ├── App.tsx
│   │   └── index.css          # Restrained light design system
│   └── dist/                  # Production-built static assets
├── data/
│   ├── dataset.json           # 256 reproducible candidate-job pairs
│   └── benchmark_results.json # Saved model benchmark results
├── models/
│   ├── matchlens_model.joblib # Serialized Gradient Boosting model + vectorizer
│   └── model_metadata.json    # Model metadata
├── plots/                     # 5 EDA plots + confusion matrices + feature importances
├── docs/
│   ├── critical_thinking.md   # Detailed answers to the 6 PDF questions
│   ├── eda_findings.md        # 5 statistical findings with charts
│   ├── model_experiments.md   # Model comparison, ablation, held-out results
│   ├── error_analysis.md      # 5 actual error case studies
│   └── interview_walkthrough.md # Quick guide for the live interview defense
├── tests/
│   ├── test_regression_cases.py # Cases A through G release-blocking tests
│   └── test_parsing_and_offline.py # PDF extraction, offline safety & JSON serialization
├── requirements.txt
└── README.md
```

---

## Setup & Execution Guide

### 1. Environment Setup
```bash
# Clone or navigate to the workspace
cd "c:\Visual Studio\Campus_Pe"

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Run Reproducible Training & Evaluation
To regenerate the dataset, create EDA figures, train all 4 models, run feature ablation, and evaluate the held-out role family:
```bash
python -m matchlens.modeling.train
```

### 3. Run the Regression Test Suite
```bash
python -m pytest tests/ -v
```
All 12 automated unit and regression tests (including Cases A through G) will execute.

### 4. Launch the Application

#### Option A: One-Click Windows Shortcut (Recommended)
Double-click `startserver.bat` in the workspace root, or run:
```bat
startserver.bat
```
This automatically verifies model artifacts, launches the server on `http://127.0.0.1:8000`, and opens your default browser.

#### Option B: FastAPI + React UI (Manual)
```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```
Open your browser at **`http://localhost:8000`** to access the complete React + TypeScript interface.

#### Option C: Streamlit Application (Alternative)
```bash
streamlit run app_streamlit.py
```
Open **`http://localhost:8501`**.

---

## Callable Python API Example

```python
from predict import predict

job_description = """
Role: Backend Python Engineer. Location: Bengaluru.
Requirements:
- Minimum 3 years of hands-on experience with Python is required.
- Proficiency in SQL (PostgreSQL or MySQL) is mandatory.
- Docker experience is required.
- Bachelor's degree in Computer Science.
- AWS or Kubernetes is preferred.
"""

resume = """
Aarav Mehta | Bengaluru | aarav.m@example.com
Education: Bachelor's Degree in Computer Science, 2021.
Experience:
- Developed production Python microservices using FastAPI for 4 years.
- Designed schemas and optimized complex SQL queries in PostgreSQL.
- Containerized applications using Docker and deployed onto AWS EC2.
Skills: Python, SQL, PostgreSQL, Docker, AWS, REST API, Git.
"""

result = predict(resume, job_description)

print("Match Score:", result["matching_score"])
print("Suitability:", result["suitability"])
print("Matched Skills:", [m["skill"] for m in result["matched_skills"]])
print("Explanation:", result["explanation"])
```

### Sample Output:
```json
{
  "matching_score": 99.3,
  "suitability": "Suitable",
  "matched_skills": [
    {
      "skill": "AWS",
      "category": "Cloud & DevOps",
      "jd_snippet": "AWS or Kubernetes is preferred.",
      "resume_evidence": "Containerized applications using Docker and deployed onto AWS EC2."
    },
    {
      "skill": "Docker",
      "category": "Cloud & DevOps",
      "jd_snippet": "Docker experience is required.",
      "resume_evidence": "Containerized applications using Docker and deployed onto AWS EC2."
    },
    {
      "skill": "PostgreSQL",
      "category": "Databases",
      "jd_snippet": "Proficiency in SQL (PostgreSQL or MySQL) is mandatory.",
      "resume_evidence": "Designed schemas and optimized complex SQL queries in PostgreSQL."
    },
    {
      "skill": "Python",
      "category": "Languages",
      "jd_snippet": "Minimum 3 years of hands-on experience with Python is required.",
      "resume_evidence": "Developed production Python microservices using FastAPI for 4 years."
    },
    {
      "skill": "SQL",
      "category": "Databases",
      "jd_snippet": "Proficiency in SQL (PostgreSQL or MySQL) is mandatory.",
      "resume_evidence": "Designed schemas and optimized complex SQL queries in PostgreSQL."
    }
  ],
  "missing_mandatory_requirements": [],
  "explanation": "Candidate scored 99.3/100 and is classified as Suitable. Verified affirmative evidence for 5 required skill(s): AWS, Docker, PostgreSQL, Python, SQL.",
  "override_applied": false,
  "confidence_probabilities": {
    "Unsuitable": 0.0001,
    "Partially Suitable": 0.0042,
    "Suitable": 0.9957
  }
}
```

---

## Machine Learning Results Summary

### Locked Test Set Benchmark

| Model | Test Macro F1 | False Suitable Rate | False Suitable Fraction | Latency (CPU) |
| :--- | :--- | :--- | :--- | :--- |
| **Keyword Overlap Baseline** | 0.1754 | 0.0% | 0/10 | 0.8 ms |
| **Logistic Regression (L2)** | 1.0000 | 0.0% | 0/10 | 3.1 ms |
| **Random Forest (100 trees)** | 0.9221 | 0.0% | 0/10 | 4.6 ms |
| **Gradient Boosting (Selected)** | **0.9221** | **0.0%** | **0/10** | **5.24 ms** |

- **Held-Out Domain (Mobile & Security)**: Macro F1 = **0.9608** (51 pairs completely unseen during training).
- **Feature Ablation Impact**: Removing mandatory requirement evidence dropped Macro F1 and significantly increased false positive risk on hard negatives.

---

## Honest AI Usage Disclosure
- AI assistance was used for scaffolding boilerplate code, formatting documentation, and refining unit test fixtures.
- All algorithms, regex patterns, taxonomy structures, feature formulas, training pipelines, and evaluation metrics were independently reviewed, executed, verified, and debugged on local CPU.
- Zero hosted LLM calls or external inference APIs are present in the application or runtime pipeline.

