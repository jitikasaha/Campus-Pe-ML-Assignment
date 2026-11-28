# MatchLens | Candidate-Job Suitability & Evidence Engine

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests: Passing](https://img.shields.io/badge/Tests-13%2F13%20Passed-brightgreen.svg)](#regression-test-results)
[![Offline ML](https://img.shields.io/badge/ML-100%25%20Offline-blueviolet.svg)](#offline-ml-pipeline)

MatchLens is an intelligent, evidence-grounded machine learning application built from scratch for the **CampusPe AI/ML Internship Technical Assessment** (`CampusPe_AI_ML_Assignment.pdf`). It evaluates candidate-job suitability across technical skills, experience tenure, qualifications, contextual relevance, and job-specific constraints.

Unlike naive text similarity or keyword search—which routinely produce false positives on hard negatives—MatchLens enforces a strict **three-condition verification rule** for every skill, distinguishes unverified tenure from confirmed shortfalls, resolves alternative requirements like *"Python or Java"* without penalty, and provides transparent **Universal Skill Subsumption** (e.g., `PostgreSQL` satisfying `SQL`, `MongoDB` satisfying `NoSQL`, `AWS` satisfying `Cloud`, and `Java/C++` satisfying `OOP` and `Data Structures`).

---

## Key System Highlights
- **100% Local & Offline**: Operates completely on local CPU without OpenAI, Gemini, hosted embeddings, or paid APIs.
- **Strict 3-Condition Skill Rule**:
  1. Concrete, named skill requested by the Job Description.
  2. Affirmative evidence in the resume for that exact skill or defensible alias.
  3. Response quotes both the JD requirement and exact resume source snippet.
- **Stop-Term Blacklist**: Non-skills like *"Bengaluru"*, *"hands-on"*, *"strong"*, *"fast-paced"* can NEVER appear as skills.
- **Universal Skill Subsumption**: Parent technology families (`SQL`, `NoSQL`, `Cloud`, `Containers`, `CI/CD`, `OOP`, `Data Structures`) are satisfied by concrete dialects with explicit attribution (e.g. `SQL via PostgreSQL`).
- **High ML Generalization**:
  - Selected Model: **Gradient Boosting Classifier** (100 trees, max depth 4)
  - **Macro F1**: **0.9221** on locked test set | **0.9608** on held-out out-of-domain role family.
  - **False Suitable Rate**: **0.0% (0/10)** on test set.
  - **Median Inference Latency**: **5.24 ms** per pair on single-core CPU.
- **Dual UI Support**:
  1. Primary: **FastAPI + React + TypeScript** responsive review tool with "Technical Only" filter.
  2. Secondary: Carefully styled **Streamlit** application (`app_streamlit.py`).

---

## Assignment Requirements Checklist

| Requirement | Implementation / Documentation Location | Verification Status |
| :--- | :--- | :--- |
| **Document Parsing & PDF Extraction** | [`matchlens/parsing/pdf_parser.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/parsing/pdf_parser.py), [`matchlens/parsing/text_cleaner.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/parsing/text_cleaner.py) | **Verified** (pypdf, scanned PDF detection, PII scrubbing) |
| **Requirement & Evidence Engine** | [`matchlens/requirements/extractor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/requirements/extractor.py), [`matchlens/evidence/assessor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/assessor.py) | **Verified** (3-condition matching, stop-term blacklist) |
| **Universal Skill Subsumption** | [`matchlens/taxonomy/skill_hierarchy.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/taxonomy/skill_hierarchy.py), [`matchlens/evidence/assessor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/assessor.py) | **Verified** (SQL via PostgreSQL, OOP via Java/C++) |
| **Handling Alternatives ("Python or Java")** | [`matchlens/requirements/extractor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/requirements/extractor.py), [`matchlens/evidence/assessor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/assessor.py) | **Verified** (Regression Case C passing) |
| **Duration Shortfall vs Unverified** | [`matchlens/evidence/experience.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/experience.py), [`matchlens/evidence/assessor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/assessor.py) | **Verified** (Regression Case D passing) |
| **Coursework vs Professional Experience** | [`matchlens/evidence/matcher.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/matcher.py), [`matchlens/evidence/assessor.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/evidence/assessor.py) | **Verified** (Regression Case E passing) |
| **PII & Demographics Invariance** | [`matchlens/parsing/text_cleaner.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/parsing/text_cleaner.py), [`tests/test_regression_cases.py`](file:///c:/Visual%20Studio/Campus_Pe/tests/test_regression_cases.py) | **Verified** (Regression Case F passing) |
| **Model Comparison (Baseline + 3 ML Models)** | [`matchlens/modeling/train.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/modeling/train.py), [`docs/model_experiments.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/model_experiments.md) | **Verified** (Baseline, LogReg, RF, GBoost) |
| **Feature Ablation Study** | [`matchlens/modeling/train.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/modeling/train.py), [`docs/model_experiments.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/model_experiments.md) | **Verified** (Mandatory evidence removal measured) |
| **Held-Out Domain Evaluation** | [`matchlens/modeling/train.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/modeling/train.py), [`docs/model_experiments.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/model_experiments.md) | **Verified** (Mobile & Cybersecurity evaluated separately) |
| **5+ Statistical EDA Findings & Figures** | [`matchlens/modeling/eda_analyzer.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/modeling/eda_analyzer.py), [`docs/eda_findings.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/eda_findings.md) | **Verified** (5 high-res plots saved in `plots/`) |
| **5+ Error Analysis Case Studies** | [`docs/error_analysis.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/error_analysis.md) | **Verified** (Detailed root-cause & measurable fixes) |
| **Six PDF Critical Thinking Responses** | [`docs/critical_thinking.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/critical_thinking.md) | **Verified** (Full theoretical and experimental answers) |
| **Third-Party Attribution Audit** | [`docs/third_party_study.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/third_party_study.md) | **Verified** (SkillNER, Resume-JD-Matcher, Lujain-Mahesar) |
| **Public Callable API `predict()`** | [`predict.py`](file:///c:/Visual%20Studio/Campus_Pe/predict.py), [`matchlens/inference.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/inference.py) | **Verified** (JSON-serializable dict) |
| **8 Release-Blocking Regression Tests** | [`tests/test_regression_cases.py`](file:///c:/Visual%20Studio/Campus_Pe/tests/test_regression_cases.py) | **Verified** (Cases A through H 100% passing) |
| **Complete UI with Compare & Benchmark Tabs** | [`frontend/`](file:///c:/Visual%20Studio/Campus_Pe/frontend/), [`app.py`](file:///c:/Visual%20Studio/Campus_Pe/app.py), [`app_streamlit.py`](file:///c:/Visual%20Studio/Campus_Pe/app_streamlit.py) | **Verified** (FastAPI React SPA + Streamlit) |

---

## Third-Party Reference Study & Attribution Audit

As requested in the assignment instructions, we conducted a rigorous audit of three open-source reference repositories. See the full audit in [`docs/third_party_study.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/third_party_study.md):

1. **`https://github.com/AnasAito/SkillNER`** (MIT License, Copyright 2021-2023 Anas AIT AOMAR & Badr MOUFAD):
   - *Source Verification*: Uses spaCy's `PhraseMatcher` and sliding-window token matching against an external knowledge base (`.skillner-kb/ESCO_EN.pkl` or EMSI skills database).
   - *License Check*: While the code is MIT, ESCO is European Commission Open Data (CC BY 4.0) and EMSI has separate terms of use. It requires external runtime downloads (`python -m spacy download en_core_web_lg`), violating our offline requirement.
   - *False Positive Findings*: General labor taxonomies (ESCO/EMSI) tag common conversational words as skills (*"communication"*, *"writing"*, *"hands-on"*, *"fast-paced"*).
   - *What We Used*: We rejected the external download and spaCy dependency. We adopted the clean architectural concept of canonical skill naming and boundary-aware phrase matching in our native Python taxonomy (`matchlens/taxonomy/skills_vocab.py`).

2. **`https://github.com/tharunpravin/Resume-JD-Matcher`** (MIT License, Copyright 2026 TK):
   - *Source Verification*: Streamlit application using `sentence-transformers` (`all-MiniLM-L6-v2`) for dense 384-dimensional embeddings and cosine similarity. Includes `src/bias_checker.py` which generates controlled resume variants with swapped demographic identity signals.
   - *Constraint Check*: Downloads pretrained models from Hugging Face Hub. We strictly kept pretrained embedding downloads out of MatchLens to ensure 100% offline local execution.
   - *What We Used*: We adopted the **fairness / bias-testing concept** from `bias_checker.py` into our **Regression Test Case F** (`test_case_f_pii_invariance`) to verify that swapping candidate names, emails, phone numbers, and addresses yields 100% invariant scores and verdicts.

3. **`https://github.com/Lujain-Mahesar/AI-Resume-Screening-System`** (No license file, all rights reserved):
   - *Source Verification*: An academic coursework project (BSCS 6A, Lujain Mahesar) calculating an ad-hoc heuristic formula: `Score = 0.55 * (cosine_sim * 3.5) + 0.35 * (skill_ratio * 100) + 0.10 * diversity_score`.
   - *Critical Audit*: It contains **no trained ML model** (no ground truth, no loss function, no validation split). It is purely an ad-hoc wrapper around TF-IDF.
   - *What We Used*: We did not copy any source code (due to the missing license). We formalized its TF-IDF + Cosine Similarity approach as an empirical **Baseline Benchmark** in `matchlens/modeling/train.py`, demonstrating quantitatively that naive text similarity collapses on hard negatives (achieving only **0.1754 Macro F1**).

---

## Dataset Preparation & Labeling Rubric

Because none of the reference repositories provides ground-truth candidate-job suitability labels, MatchLens generates a reproducible, stratified dataset of **256 candidate-job pairs** across 5 distinct role families:
1. **Backend Python & Cloud Engineering**
2. **Data Engineering & Analytics (SQL/Data Platforms)**
3. **Full Stack & Frontend Development (React/Node.js)**
4. **DevOps & Infrastructure (Docker/Kubernetes/CI-CD)**
5. **Mobile Application Development & Cybersecurity** *(Held-out out-of-domain family, 51 pairs)*

### Labeling Rubric:
- **`Suitable`**: Candidate affirmatively satisfies $\ge 85\%$ of mandatory technical requirements, meets or exceeds required experience duration, holds the specified degree qualification, and has zero confirmed mandatory shortfalls.
- **`Partially Suitable`**: Candidate satisfies $50\% - 84\%$ of mandatory requirements, or possesses affirmative skill evidence but has an unverified duration, or documents only academic coursework for a preferred requirement.
- **`Unsuitable`**: Candidate has confirmed shortfalls in core mandatory skills, possesses $<50\%$ mandatory coverage, exhibits a severe confirmed experience shortfall, or explicitly negates required skills (*"No professional AWS experience"*).

### Data Leakage Safeguards:
- Splits are grouped strictly by Job Description ID (`jd_id`) using `GroupShuffleSplit`.
- Zero resumes or job descriptions are shared between Training (151 pairs), Validation (26 pairs), and Test (28 pairs).
- The TF-IDF vectorizer and standard scaler are fitted **strictly on the training split**.

---

## Before-and-After Analysis: Eliminating False Matches

### 1. The Bengaluru & "Hands-on" False Positive Bug
- **Input**:
  - *JD*: `"Hiring in Bengaluru. Hands-on experience with Python and SQL is required. Docker is preferred."`
  - *Resume*: `"Bengaluru-based engineer. Hands-on work building Python scripts and SQL reports."`
- **Before Fix (Naive NLP / Baseline)**:
  - Matched Skills: `["Bengaluru", "hands-on", "experience", "Python", "SQL", "reports"]`
  - Docker was flagged as a missing mandatory requirement.
  - Reason: Naive noun phrase and token overlap treat geographic locations and qualitative adjectives as skills.
- **After Fix (MatchLens 3-Condition Engine)**:
  - Matched Skills: `["Python", "SQL"]`
  - Location is classified as `Location • Unspecified: Bengaluru` (Met, separate from skills).
  - Docker is classified as `Named Skill • Preferred: Docker` (Unverified, omitted from missing mandatory).
  - Non-skill words (`"bengaluru"`, `"hands-on"`, `"strong"`, `"fast-paced"`) are permanently excluded via `NON_SKILL_BLACKLIST`.

### 2. The Universal Skill Subsumption Bug (SQL via PostgreSQL & OOP via Java)
- **Input**:
  - *JD*: `"Familiarity with data structures, OOP concepts, SQL, and Git."`
  - *Resume*: `"Computer Science undergraduate. Languages: Java, C++. Databases: PostgreSQL, MongoDB. Git Hub: github.com/cand"`
- **Before Fix**:
  - `SQL`: *Unverified* (*"No mention or affirmative evidence of SQL found in resume"*).
  - `OOP`: *Unverified* (*"No mention or affirmative evidence of OOP found in resume"*).
  - `Data Structures`: *Unverified*.
  - Reason: Exact string matching failed to recognize that PostgreSQL is a concrete implementation of SQL, and Java/C++ directly satisfy OOP and Data Structures.
- **After Fix (MatchLens Universal Subsumption)**:
  - `SQL`: **Met** via `PostgreSQL` (*"Affirmative evidence found for SQL via concrete implementation PostgreSQL in resume."*)
  - `OOP`: **Met** via `Java` (*"Affirmative evidence found for OOP via concrete implementation Java in resume."*)
  - `Data Structures`: **Met** via `Java` (*"Affirmative evidence found for Data Structures via concrete implementation Java in resume."*)
  - `Git`: **Met** via `Git`
  - Result: All 4 skills are verified **Met** with transparent citation: **`SQL (via PostgreSQL)`**, **`OOP (via Java)`**.

---

## Machine Learning Results Summary

### Locked Test Set Benchmark (Zero Leakage, Grouped by `jd_id`)

| Model Architecture | Validation Macro F1 | Test Macro F1 | False Suitable Rate | False Suitable Fraction | Median Latency |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Keyword Overlap Baseline (Jaccard)** | N/A | **0.1754** | 0.0% | 0/10 | 0.8 ms |
| **Logistic Regression (L2)** | 1.0000 | **1.0000** | 0.0% | 0/10 | 3.1 ms |
| **Random Forest (100 trees)** | 1.0000 | **0.9221** | 0.0% | 0/10 | 4.6 ms |
| **Gradient Boosting (Selected)** | **0.9602** | **0.9221** | **0.0%** | **0/10** | **5.24 ms** |

### Key Experimental Insights:
1. **Baseline Failure on Hard Negatives**: The TF-IDF / Keyword Overlap baseline achieves a dismal Macro F1 of **0.1754**. It routinely misclassifies high-lexical-overlap resumes that lack mandatory skills.
2. **Gradient Boosting Generalization**: Selected model achieves **0.9221 Test Macro F1** and **0.0% False Suitable Rate** (0/10), perfectly shielding hiring teams from false positives.
3. **Out-of-Domain Generalization**: Achieved **0.9608 Macro F1** and **0.0% False Suitable Rate** on the held-out Mobile & Cybersecurity role family (51 pairs completely unseen during training).
4. **Feature Ablation**: Removing mandatory evidence features (`mandatory_coverage`, `mandatory_shortfall_count`, `negated_skills_count`) dropped performance and sharply increased false positive risk.

---

## Regression Test Results

Run the full automated test suite:
```bash
python -m pytest tests/ -v
```

```text
============================= test session starts =============================
platform win32 -- Python 3.13.14, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Visual Studio\Campus_Pe
collected 13 items

tests/test_parsing_and_offline.py::test_pdf_extraction_valid PASSED      [  7%]
tests/test_parsing_and_offline.py::test_pdf_invalid_bytes PASSED         [ 15%]
tests/test_parsing_and_offline.py::test_json_serializability PASSED      [ 23%]
tests/test_parsing_and_offline.py::test_empty_input_handling PASSED      [ 30%]
tests/test_parsing_and_offline.py::test_model_loaded_successfully PASSED [ 38%]
tests/test_regression_cases.py::test_case_a_skill_extraction_and_stop_terms PASSED [ 46%]
tests/test_regression_cases.py::test_case_b_java_vs_javascript_disambiguation PASSED [ 53%]
tests/test_regression_cases.py::test_case_c_alternative_requirement_resolution PASSED [ 61%]
tests/test_regression_cases.py::test_case_d_duration_shortfall_vs_unverified PASSED [ 69%]
tests/test_regression_cases.py::test_case_e_coursework_vs_professional_experience PASSED [ 76%]
tests/test_regression_cases.py::test_case_f_pii_invariance PASSED        [ 84%]
tests/test_regression_cases.py::test_case_g_unseen_role_and_uncataloged_tool PASSED [ 92%]
tests/test_regression_cases.py::test_case_h_universal_skill_subsumption_and_hierarchy PASSED [100%]

======================== 13 passed, 1 warning in 1.95s ========================
```

---

## Directory Structure
```
c:\Visual Studio\Campus_Pe/
├── matchlens/
│   ├── config.py              # Constants, stop-term blacklist, thresholds, paths
│   ├── parsing/
│   │   ├── pdf_parser.py      # pypdf text extraction with scanned PDF detection
│   │   └── text_cleaner.py    # Text normalization & PII scrubbing
│   ├── taxonomy/
│   │   ├── skills_vocab.py    # Versioned skill vocabulary (C++, C#, .NET, Java vs JS, Go/R)
│   │   └── skill_hierarchy.py # Universal subsumption ontology (SQL, Cloud, Containers, OOP)
│   ├── requirements/
│   │   ├── clause_classifier.py # Clause classification (Skill, Exp, Qual, Location, Other)
│   │   ├── extractor.py       # Mandatory, preferred, alternative extraction & fluff filter
│   │   └── schema.py          # Requirement & Evidence data models
│   ├── evidence/
│   │   ├── matcher.py         # 3-condition skill matching with negation & coursework detection
│   │   ├── experience.py      # Tenure extraction & shortfall vs unverified logic
│   │   ├── qualifications.py  # Degree completion verification (completed vs in-progress)
│   │   └── assessor.py        # Core evidence assessment engine
│   ├── modeling/
│   │   ├── dataset_generator.py # Synthetic dataset (256 pairs across 5 role families)
│   │   ├── feature_extractor.py # Evidence features + train-only TF-IDF
│   │   ├── eda_analyzer.py    # 5 statistical EDA findings & plots generator
│   │   └── train.py           # Training, ablation, held-out evaluation & serialization
│   └── inference.py           # Core inference engine and safeguard policy
├── predict.py                 # Public callable API predict(resume, job_description)
├── app.py                     # FastAPI backend serving REST API + built React SPA
├── app_streamlit.py           # Carefully styled alternative Streamlit application
├── startserver.bat            # One-click Windows launcher
├── frontend/                  # React + TypeScript + Vite UI
│   ├── src/
│   │   ├── components/        # AnalyzeView, CompareView, EvaluationView
│   │   ├── App.tsx
│   │   └── index.css          # Restrained light design system
│   └── dist/                  # Production-built static assets (committed for offline use)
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
│   ├── third_party_study.md   # Comprehensive audit of 3 reference repositories
│   └── interview_walkthrough.md # Quick guide for the live interview defense
└── tests/
    ├── test_regression_cases.py # Cases A through H release-blocking tests
    └── test_parsing_and_offline.py # PDF extraction, offline safety & JSON serialization
```

---

## Setup & Execution Guide

### Dependencies & System Requirements
- **Python Runtime**: Python 3.10+ (tested and verified on Python 3.12 and 3.13).
- **Core Machine Learning**: `scikit-learn>=1.5.0`, `numpy>=1.26.0`, `pandas>=2.2.0`, `joblib>=1.3.0`.
- **Document & Text Parsing**: `pypdf>=5.0.0`, `regex>=2024.0.0`.
- **API & Serving**: `fastapi>=0.110.0`, `uvicorn>=0.28.0`, `python-multipart>=0.0.9`, `pydantic>=2.6.0`.
- **Frontend Stack**: React 19, TypeScript, Vite (pre-compiled into `frontend/dist/` for immediate offline serving via FastAPI without needing Node.js installed).
- **Alternative UI Runner**: `streamlit>=1.32.0`.
- **Evaluation & Visualizations**: `matplotlib>=3.8.0`, `seaborn>=0.13.0`, `pytest>=8.0.0`.
- **Zero External API Mandate**: 100% offline local inference on CPU. No OpenAI, Gemini, cloud APIs, or pretrained model downloads required.

### 1. Environment Setup
```bash
# Clone or navigate to the workspace
cd "c:\Visual Studio\Campus_Pe"

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Launch the Application

#### Option A: One-Click Windows Shortcut (Recommended)
Double-click [`startserver.bat`](file:///c:/Visual%20Studio/Campus_Pe/startserver.bat) in the workspace root, or run:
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

### 3. Run Training & Verification Scripts
- **Retrain and evaluate models locally**:
  ```bash
  python -m matchlens.modeling.train
  ```
- **Run all unit & regression tests**:
  ```bash
  python -m pytest tests/ -v
  ```
- **Run system verification (Model loading, API agreement, PDF upload, SRE pair)**:
  ```bash
  python scripts/verify_system.py
  ```

---

## Assumptions & Operating Principles

1. **Document Language & Encoding**: Resumes and Job Descriptions are authored in English and provided as UTF-8 plain text or digital PDFs containing an extractable text stream.
2. **Deterministic Evidence Priority**: Statistical scoring must never hallucinate technical qualifications. If an affirmative claim is absent from the resume text, the requirement status remains `Unverified` or `Confirmed Shortfall`.
3. **Experience Duration Conservative Bound**: Stated experience durations are mapped chronologically. When tenure duration is omitted for a skill, MatchLens marks it as `Unverified` rather than penalizing it as an explicit shortfall or inventing duration credit.
4. **Hierarchical Technology Subsumption**: Mastery of a specialized dialect (e.g. `PostgreSQL` or `MySQL`) satisfies general parent category requirements (`SQL`), and modern compiled languages (`Java`, `C++`) satisfy foundations (`OOP`, `Data Structures`).
5. **Fairness & Demographic Invariance**: Candidate suitability must be completely invariant to non-job factors: name, gender, nationality, email domain, phone numbers, and physical location are scrubbed prior to semantic matching.
6. **Soft Skills Boundary**: Qualitative conversational phrases (*"team player"*, *"fast-paced environment"*, *"good communication"*) are separated into qualitative requirements and excluded from technical ML scoring.

---

## Limitations & Edge Cases

1. **Scanned / Image-Only PDFs**: The built-in parser uses `pypdf` for fast, lightweight in-memory digital text extraction (<5 ms). Image-only or rasterized scanned PDFs lack a digital text layer and trigger an informative warning prompting the user to paste plain text or use an OCR-processed document. Direct scan OCR requires an external Tesseract binary.
2. **Sub-Monthly Fractional Tenure**: Overlapping internships and freelance gigs within the same calendar year are merged conservatively at the yearly level to prevent duplicate tenure inflation. An interval-tree exact date scheduler is planned for fractional-month multi-client consulting.
3. **Uncataloged Tool Surfacing**: Novel tools or internal framework names not present in the pre-compiled vocabulary are parsed via syntactic sentence clauses and surfaced with `is_unknown_skill: true`, highlighting them for human recruiter verification rather than silently dropping them.
4. **Non-Standard Date Notations**: Unconventional date formats (e.g., Roman numerals or regional calendar years) require standardization into standard calendar years or Gregorian month-year pairs.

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
Technical Skills: Python, SQL, PostgreSQL, Docker, AWS, REST API, Git.
"""

result = predict(resume, job_description)

print("Match Score:", result["matching_score"])
print("Suitability:", result["suitability"])
print("Matched Skills:", [f"{m['skill']} (via {m.get('matched_via')})" for m in result["matched_skills"]])
print("Explanation:", result["explanation"])
```

---

## Five Statistical EDA Findings

Detailed analysis and high-resolution charts in [`docs/eda_findings.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/eda_findings.md) and [`plots/`](file:///c:/Visual%20Studio/Campus_Pe/plots/):
1. **Finding 1: Document Cosine Similarity Alone Fails to Separate Suitable from Unsuitable** (`plots/eda_finding_1_text_similarity.png`) — Significant distribution overlap between Suitable and Unsuitable candidates, confirming that hard negatives break naive text matching.
2. **Finding 2: Mandatory Requirement Coverage Exhibits Sharp Non-Linear Separation** (`plots/eda_finding_2_mandatory_coverage.png`) — Mandatory coverage is bimodal and perfectly separates Unsuitable candidates from qualified ones.
3. **Finding 3: Confirmed Shortfalls vs. Unverified Status Segregate Profiles** (`plots/eda_finding_3_shortfall_vs_unverified.png`) — Distinguishes explicit qualification shortfalls from missing resume information.
4. **Finding 4: Experience Tenure Ratio Directly Influences Score Calibration** (`plots/eda_finding_4_experience_ratio.png`) — Quantifies non-linear diminishing returns of experience beyond job requirements.
5. **Finding 5: Grouped Stratification Prevents Class and Domain Collapse** (`plots/eda_finding_5_dataset_stratification.png`) — Demonstrates balanced representation across all 5 role families.

---

## Five Error Analysis & Challenging Case Studies

Detailed case studies in [`docs/error_analysis.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/error_analysis.md):
- **Case 1: Hard Negative with High Lexical Overlap** (Manual QA applying for Automation QA) — Baseline misclassified as Suitable; MatchLens correctly rejected via 0% mandatory automation tool coverage.
- **Case 2: Academic Coursework vs. Professional Requirement** (AWS Cloud Engineer) — Lookbehind context checker detected negation prefix *"No professional AWS experience"*, preventing false credit.
- **Case 3: Information Absence vs. Confirmed Shortfall** (SQL Experience) — Distinguishes missing duration from confirmed shortfall, avoiding premature disqualification.
- **Case 4: Disjunctive Alternatives ("Python or Java") Under-Scoring in Bag-of-Words** — Composite boolean requirement logic prevents penalizing valid alternative qualifications.
- **Case 5: Degree in Progress vs. Completed Degree** (Senior Role Mismatch) — Detects *"Expected Graduation 2027"* and marks Confirmed Shortfall, enforcing mandatory policy override.

---

## Six PDF Critical Thinking Answers

Detailed theoretical and empirical responses in [`docs/critical_thinking.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/critical_thinking.md):
- **Q1: Verifying 98% Accuracy** — Class imbalance audit, Macro F1, Grouped splitting (`jd_id`), Hard-negative benchmarking, and PII perturbation testing.
- **Q2: Root Cause Identification** — Hierarchical triage separating symbolic parser extraction errors from statistical ML calibration errors, SHAP decomposition, and confusion matrix error typology.
- **Q3: Performance Improvement Without New Data** — Hybrid symbolic-statistical feature engineering, contextual negation lookbacks, disjunctive `OR` logic, and non-linear tenure ratios.
- **Q4: Handling Unseen Skills & Roles** — Syntax parsing of requirements, uncataloged tool surfacing (`is_unknown_skill`), and zero reliance on memorized role titles (tested via 0.9608 F1 on held-out Mobile/Security roles).
- **Q5: Post-Deployment Monitoring & Degradation** — PSI and Wasserstein distance for input feature drift, output verdict ratio tracking, recruiter override logging, and latency SLAs.
- **Q6: Three Significant Limitations & Remediation Plans** — Static taxonomy expansion via offline embeddings, complex concurrent role date parsing via interval trees, and image-only PDF handling via offline local OCR.

---

## Remaining Gaps & Future Work
1. **Scanned Image-Only PDFs**: The current extractor (`pypdf`) is fast (<5 ms) but relies on extractable digital font tables. Flattened image scans trigger an informative warning; adding an offline Tesseract OCR fallback (`pytesseract`) would enable direct image scanning.
2. **Sub-Monthly Fractional Tenure**: Overlapping employment periods are resolved conservatively at the calendar year level. An interval-tree scheduler mapping exact calendar dates would improve fractional-month allocation for multi-client freelance contractors.

---

## Honest AI Usage Disclosure
- AI assistance was used for scaffolding boilerplate code, formatting documentation, and refining unit test fixtures.
- All algorithms, regex patterns, taxonomy structures, feature formulas, training pipelines, and evaluation metrics were independently reviewed, executed, verified, and debugged on local CPU.
- Zero hosted LLM calls or external inference APIs are present in the application or runtime pipeline.
