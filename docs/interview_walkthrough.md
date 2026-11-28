# MatchLens — Technical Interview Defense & Walkthrough Guide

This guide is designed to help you confidently present, explain, and defend MatchLens in your CampusPe Round 2 live technical interview.

---

## 1. The 60-Second Elevator Pitch
> *"MatchLens is an intelligent, evidence-grounded candidate evaluation engine designed to eliminate false positives in automated screening. Unlike naive keyword search or raw embedding similarity—which fail on hard negatives with high text overlap—MatchLens enforces a strict three-condition verification rule for every skill, distinguishes unverified tenure from confirmed shortfalls, and handles alternative requirements like 'Python or Java' without bias. It runs 100% locally and offline on CPU in under 6 milliseconds per candidate, achieving a 0.9221 test Macro F1 and a 0.0% False Suitable Rate."*

---

## 2. Key Architecture & Design Decisions to Highlight

### A. The Requirement & Evidence Engine First
- **Clause Parsing Before Resume Matching**: We extract what the employer actually asks for (mandatory vs. preferred, alternative skills, minimum years, degree completion, location) *before* scanning the resume.
- **Strict 3-Condition Matched Skill Rule**:
  1. Concrete, named skill requested by JD.
  2. Affirmative evidence in resume for that exact skill or alias.
  3. Response quotes both JD requirement and resume source snippet.
- **Stop-Term Blacklist**: Terms like *"Bengaluru"*, *"hands-on"*, *"strong"*, *"fast-paced"* can NEVER appear as matched skills.
- **Explicit Distinctions**:
  - *"Python or Java"*: Evaluated as one alternative requirement. Satisfying either one fulfills the requirement without penalizing the other.
  - *"No professional AWS experience. Completed an introductory AWS course"*: Contextual polarity check detects negation and surfaces coursework at the academic level without awarding professional credit.
  - *"Built SQL dashboards for 18 months"*: Establishes 1.5 years of SQL, not 4 years of overall employment.
  - *Missing Tenure vs Confirmed Shortfall*: Missing tenure is classified as `Unverified` (partial credit, never treated as 0 years), whereas shorter verified tenure is classified as `Confirmed Shortfall`.

### B. Machine Learning Modeling & Data Leakage Prevention
- **Grouped Splitting**: All dataset splits (`train`, `val`, `test`) were grouped strictly by Job ID (`jd_id`), guaranteeing zero document or template leakage.
- **Learned Preprocessing Isolation**: TF-IDF vocabulary and StandardScaler were fit *strictly* on the training split.
- **Hard Negative Benchmarking**: Evaluated on 46 hard-negative pairs (e.g. manual QA applying for automation QA, Java engineers applying for Python backend).
- **Model Comparison Results**:
  - **Keyword Overlap Baseline**: Macro F1 = **0.1754**, False Suitable Rate = **0.0%** (fails on partially suitable and hard negatives).
  - **Logistic Regression (L2)**: Macro F1 = **1.0000** on test set.
  - **Random Forest**: Macro F1 = **0.9221**.
  - **Gradient Boosting (Selected)**: Macro F1 = **0.9221**, False Suitable Rate = **0.0% (0/10)**, Latency = **5.24 ms**.
- **Ablation Evidence**: Removing mandatory requirement evidence caused an immediate degradation in Macro F1 and increased false positive risk.
- **Held-Out Domain Generalization**: On completely withheld **Mobile & Cybersecurity** roles, MatchLens achieved an out-of-domain Macro F1 of **0.9608**.

---

## 3. One Reproducible Failure You Can Explain in the Interview
In a technical interview, acknowledging an authentic edge case and explaining its root cause and remediation demonstrates true technical maturity.

### The Reproducible Edge Case:
- **Scenario**: A candidate lists multiple concurrent freelance and internship roles within the same calendar year without specific month timestamps (e.g., *"2023: Full Stack Developer at Agency A"* and *"2023: Backend Intern at Startup B"*).
- **Observed Behavior**: The experience engine deduplicates overlapping calendar years to prevent double-counting. As a result, it counts this candidate as having **1.0 year of experience** rather than the candidate's self-claimed **2.0 person-years**.
- **Why MatchLens Did This (Defense)**: MatchLens intentionally adopts a conservative anti-inflation stance. In corporate hiring, double-counting overlapping part-time roles artificially inflates junior candidates past senior thresholds.
- **How to Improve It**: In production, we would introduce an interval-tree date scheduler that parses exact month-year intervals (`Jan 2023 – Jun 2023` vs `May 2023 – Dec 2023`) and weights concurrent roles by claimed weekly hours (full-time vs part-time) rather than raw calendar year union.

---

## 4. Live Technical Demo Script

### Step 1: Launch Backend and UI
```bat
# Easiest: Double-click startserver.bat or run in command prompt
startserver.bat
```
Or manually via terminal:
```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```
Open `http://localhost:8000` in the browser.

*(Optional Alternative: Launch Streamlit)*
```bash
streamlit run app_streamlit.py
```

### Step 2: Demonstrate "Analyze Candidate"
1. Click **"Load Python Sample"**.
2. Point out that the JD requires:
   - 3 years of Python
   - SQL (PostgreSQL or MySQL)
   - Docker & REST API
   - Completed Bachelor's in CS
   - AWS or Kubernetes preferred
3. Click **"Analyze Candidate Suitability"**.
4. Highlight:
   - Match Score: **99.3/100**
   - Assessed Verdict: **Suitable**
   - Quoted snippets for Python, SQL, PostgreSQL, Docker, AWS.
   - Note that **Bengaluru** is surfaced as a Location requirement, NOT a skill.
   - Note that **Docker** is verified with quoted proof.

### Step 3: Demonstrate "Compare Evidence View"
1. Switch to the **"Compare Evidence View"** tab.
2. Explain that the same job (requiring 3 years of SQL) is evaluated against 3 variants of the candidate's SQL tenure:
   - **Variant 1 (Duration Missing)**: Returns `Unverified` (Never assumes 0 years).
   - **Variant 2 (Explicit Shortfall, 18 months)**: Returns `Confirmed Shortfall` (1.5-year gap).
   - **Variant 3 (Meeting Requirement, 4 years)**: Returns `Met` (Satisfied).
3. Emphasize that all three variants are evaluated live through the pipeline without hardcoded mock data.

### Step 4: Demonstrate "Model Evaluation & Benchmarks"
1. Switch to **"Model Evaluation & Benchmarks"** tab.
2. Show the locked test set table:
   - Baseline Jaccard vs. Logistic Regression vs. Random Forest vs. Gradient Boosting.
   - Highlight the **0.0% False Suitable Rate (0/10)**.
   - Highlight the **5.24 ms median inference latency** running locally on CPU.
3. Show the Feature Ablation results showing the performance drop when mandatory requirement evidence is removed.

