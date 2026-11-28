# Third-Party Repository Study & Attribution Audit

In accordance with the CampusPe assignment instructions, this document provides a thorough audit of the three reference repositories:
1. `https://github.com/AnasAito/SkillNER`
2. `https://github.com/tharunpravin/Resume-JD-Matcher`
3. `https://github.com/Lujain-Mahesar/AI-Resume-Screening-System`

For each repository, we examine:
- **Purpose & Core Architecture**
- **Verified Source Implementation**
- **Code License vs. Data License**
- **Usability & False Positive / Pretrained Download Analysis**
- **What Was Evaluated, Reused, or Rejected with Provenance**

---

## 1. SkillNER (`AnasAito/SkillNER`)

### Purpose
SkillNER is an open-source NLP library designed to extract technical and soft skills from raw text (resumes, job postings) using rule-based phrase matching on top of spaCy.

### Source Code Verification
- **Repository**: `https://github.com/AnasAito/SkillNER`
- **Authors**: Anas AIT AOMAR & Badr MOUFAD
- **Architecture**:
  - Uses `spacy`'s `PhraseMatcher` and a sliding-window token processor (`skillner/matchers/sliding_window.py`).
  - Downloads an external serialized knowledge base: `.skillner-kb/ESCO_EN.pkl` (European Skills, Competences, Qualifications and Occupations taxonomy) or EMSI skills database.
  - Matches multi-word phrases and unigrams using token-level stemmers and type identifiers (`skillner/word_processing/word_processor.py`).
- **Dependencies**: `spacy`, `nltk`, `pandas`, `jellyfish`, `scipy`. Requires downloading large language models (`python -m spacy download en_core_web_lg`, ~800 MB).

### License Audit
- **Code License**: **MIT License** (Copyright (c) 2021-2023 Anas AIT AOMAR & Badr MOUFAD). Permissive for modification and reuse.
- **Data License**: 
  - SkillNER's knowledge base relies on **ESCO** (European Commission Open Data, licensed under Commission Decision 2011/833/EU / CC BY 4.0) and in earlier versions **EMSI Open Skills**.
  - EMSI Open Skills has a separate terms-of-use agreement requiring API registration and attribution, distinct from the MIT code license.
  - Furthermore, `.skillner-kb/ESCO_EN.pkl` requires an active network download via `skillner-download ESCO_EN`, which violates our assignment's 100% offline requirement.

### False Positive Analysis
General labor taxonomies like ESCO and EMSI include thousands of broad conversational words and workplace attributes as "skills" (e.g., *"communication"*, *"adaptability"*, *"writing"*, *"teamwork"*, *"hands-on"*, *"fast-paced"*, *"responsibilities"*). If applied naively to candidate screening:
- Non-skill phrases like *"hands-on experience"* or location names like *"Bengaluru"* get tagged as skills.
- The assignment explicitly forbids this:
  > *"A matched skill must satisfy all three conditions: concrete named skill in JD, affirmative evidence in resume, and quoted snippets. In particular, 'Bengaluru,' 'hands-on,' 'strong,' 'experience,' 'preferred,' and 'fast-paced' cannot appear as skills."*

### What MatchLens Used vs. Rejected
- **Rejected**: We rejected SkillNER's external pickle download, spaCy pipeline dependency, and uncurated taxonomy to keep MatchLens 100% offline and free of non-skill false positives.
- **Adopted**: We adopted the architectural concept of **canonical skill naming, alias mapping, and boundary-aware phrase matching**, implementing it natively in Python using compiled regex boundaries and a dedicated stop-term blacklist (`matchlens/taxonomy/skills_vocab.py`).

---

## 2. Resume-JD-Matcher (`tharunpravin/Resume-JD-Matcher`)

### Purpose
Resume-JD-Matcher is a Streamlit web application that scores candidate resumes against job descriptions using dense sentence embeddings (`all-MiniLM-L6-v2`), highlights skill gaps, segments text by resume section, and tests algorithmic bias across identity variations.

### Source Code Verification
- **Repository**: `https://github.com/tharunpravin/Resume-JD-Matcher`
- **Author**: TK (Tharun Pravin)
- **Architecture**:
  - `src/embedder.py`: Loads `sentence-transformers/all-MiniLM-L6-v2` (80 MB pretrained model) to generate 384-dimensional dense semantic vectors.
  - `src/matcher.py`: Calculates cosine similarity between resume and JD embeddings, and computes skill overlap (matched, missing, extra).
  - `src/bias_checker.py`: Generates controlled resume variants by substituting identity-adjacent tokens (demographic names, pronouns, university tiers) and verifies score variance.
  - `src/extractor.py`: Extracts plain text from PDF and DOCX files using `pdfplumber` and `python-docx`.
  - `data/skills_taxonomy.json`: JSON dictionary cataloging skills across categories.

### License Audit
- **Code License**: **MIT License** (Copyright (c) 2026 TK). Permissive open-source license.
- **Data License**: `data/skills_taxonomy.json` is bundled in the repository under the same MIT license.

### Pretrained Embedding Download Analysis
- `src/embedder.py` executes:
  ```python
  from sentence_transformers import SentenceTransformer
  model = SentenceTransformer("all-MiniLM-L6-v2")
  ```
- This triggers an automatic model download from Hugging Face Hub at startup.
- The assignment strictly prohibits external model downloads:
  > *"Training, feature extraction, evaluation, and inference must run locally. Do not use Gemini, OpenAI, hosted embeddings, paid services, model downloads, API keys, or external inference endpoints in the application or ML pipeline. After setup, all training and inference must work offline."*

### What MatchLens Used vs. Rejected
- **Rejected**: We strictly rejected `sentence-transformers` and `all-MiniLM-L6-v2` model downloads. MatchLens relies solely on local scikit-learn TF-IDF and structured symbolic evidence vectors that compute in under 6 milliseconds with zero network access.
- **Adopted**: 
  1. **Fairness / Bias Testing Concept**: We adapted the identity-permutation testing methodology from `src/bias_checker.py` into our release-blocking **Regression Test Case F** (`test_case_f_pii_invariance`). We verify that altering names, emails, phone numbers, and addresses across demographic profiles yields 100% identical match scores and suitability classifications.
  2. **Taxonomy Curation**: We used the skill categories as a cross-reference to ensure comprehensive coverage of modern software, cloud, and database tools in `matchlens/taxonomy/skills_vocab.py`.

---

## 3. AI-Resume-Screening-System (`Lujain-Mahesar/AI-Resume-Screening-System`)

### Purpose
An academic coursework project (BSCS 6A, by Lujain Mahesar) featuring a Streamlit application that accepts PDF resumes, extracts text using PyMuPDF / pdfminer, and calculates a match percentage against a job description.

### Source Code Verification
- **Repository**: `https://github.com/Lujain-Mahesar/AI-Resume-Screening-System`
- **Author**: Lujain Mahesar (2312120)
- **Architecture**:
  - `utils.py`: Contains text cleaning, PyMuPDF extraction, TF-IDF vectorization, and scoring.
  - `compute_tfidf_similarity()`: Uses `sklearn.feature_extraction.text.TfidfVectorizer(ngram_range=(1, 2), max_features=5000)` and `cosine_similarity`.
  - `score_resume()`: Computes an ad-hoc weighted score:
    $$\text{Score} = 0.55 \times (\text{cosine\_similarity} \times 3.5) + 0.35 \times (\text{skill\_ratio} \times 100) + 0.10 \times \min(\text{num\_skills} \times 0.8, 10)$$
  - `get_match_category()`: Thresholds the score ($\ge 60$ Strong Match, $40-59$ Moderate, $<40$ Low).

### License Audit
- **Code & Data License**: **No license file** is present in the repository.
- Under international intellectual property law (and GitHub's Terms of Service), when no license is specified, standard copyright applies (all rights reserved to the author). Direct copying or republishing of source code is not permitted.

### Empirical Evaluation as a Baseline
- **Not a Machine Learning Model**: Although titled "AI-Resume-Screening-System", the project contains **no trained ML model**. There are no trained weights, no classification rubric, no labeled dataset, no loss optimization, and no validation splits. It is strictly an ad-hoc heuristic formula wrapping TF-IDF cosine similarity.
- **Vulnerability to Hard Negatives**: In our benchmark evaluation ([`docs/model_experiments.md`](file:///c:/Visual%20Studio/Campus_Pe/docs/model_experiments.md)), this pure text-similarity approach achieved a dismal **0.1754 Macro F1** on locked test data. It routinely misclassifies unqualified candidates who share superficial domain vocabulary (e.g. manual testers applying for test automation, or junior developers who completed an introductory cloud tutorial) as "Suitable".

### What MatchLens Used vs. Rejected
- **Rejected**: We did not copy any source code due to the absence of an open-source license. We also rejected arbitrary heuristic scoring multipliers (like `similarity * 3.5`).
- **Adopted**: We formalized the TF-IDF + Cosine Similarity approach as an empirical **Baseline Benchmark** in [`matchlens/modeling/train.py`](file:///c:/Visual%20Studio/Campus_Pe/matchlens/modeling/train.py), demonstrating quantitatively how genuine machine learning with structured evidence features outperforms naive similarity.

---

## Summary Comparison Matrix

| Dimension | SkillNER | Resume-JD-Matcher | AI-Resume-Screening-System | MatchLens (Our System) |
| :--- | :--- | :--- | :--- | :--- |
| **Code License** | MIT | MIT | None (All Rights Reserved) | MIT |
| **Data License** | ESCO / EMSI (Separate terms) | MIT | None | MIT (Self-curated) |
| **Offline Safety** | Requires Spacy model & KB download | Requires SentenceTransformer download | Offline (Local scikit-learn) | **100% Offline (Zero downloads)** |
| **Model Type** | Rule-based regex/spacy | Pretrained dense embeddings | Ad-hoc heuristic TF-IDF | **Trained Gradient Boosting + Rule Engine** |
| **Evidence Grounding** | Tokens only | Keyword overlap counts | Keyword overlap counts | **Exact JD clause + quoted resume snippet** |
| **Disjunctive Logic (`OR`)** | No | No | No | **Yes (`Python or Java` handled)** |
| **Negation Detection** | No | No | No | **Yes (Lookbehind context checking)** |
| **Tenure / Duration** | No | No | No | **Yes (Shortfall vs Unverified)** |
| **PII Invariance** | Not tested | Tested via `bias_checker.py` | Not tested | **Verified invariant via Case F** |
| **Test Macro F1** | N/A | N/A | 0.1754 (Baseline) | **0.9221 (Locked Test) / 0.9608 (Held-out)** |
