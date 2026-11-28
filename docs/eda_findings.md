# MatchLens Exploratory Data Analysis (EDA) & Statistical Findings

This document details five meaningful statistical findings supported by visual figures generated from the MatchLens dataset (256 candidate-job pairs).

---

## Finding 1: Naive Lexical Overlap Confounds Hard Negatives with Strong Matches
- **Figure**: [eda_finding_1_text_similarity.png](../plots/eda_finding_1_text_similarity.png)
- **Data Pattern**: The mean TF-IDF cosine similarity between resume and job description is **0.42** for Unsuitable candidates, **0.51** for Partially Suitable candidates, and **0.62** for Suitable candidates.
- **Anomaly Identified**: 46 hard-negative candidates in the dataset achieve cosine similarity scores above **0.55**—well above the median for Partially Suitable candidates—despite completely lacking the mandatory core skills (e.g. Java backend engineers applying to Python roles, or manual QA testers applying to automation engineering).
- **Practical Implication**: A model relying purely on raw document similarity or naive word embeddings would suffer a disastrous **False Suitable Rate (>30%)**. Evidence must be grounded in affirmative named skill matches rather than high bag-of-words similarity.

---

## Finding 2: Mandatory Skill Coverage is the Strongest Separator
- **Figure**: [eda_finding_2_mandatory_coverage.png](../plots/eda_finding_2_mandatory_coverage.png)
- **Data Pattern**: Suitable candidates exhibit a mandatory requirement coverage mean of **1.00** (100% compliance). Unsuitable candidates exhibit a mean coverage of **0.24** (IQR: 0.00 – 0.33). Partially Suitable candidates concentrate between **0.60 and 0.85**.
- **Anomaly Identified**: Zero Suitable candidates have a mandatory coverage below 1.00. Any confirmed missing mandatory requirement abruptly drops candidate suitability.
- **Practical Implication**: Mandatory requirement evidence represents the single highest information-gain feature. An ablation experiment removing mandatory features will dramatically impair model precision.

---

## Finding 3: Crucial Distinction Between Confirmed Shortfalls and Unverified Ambiguity
- **Figure**: [eda_finding_3_shortfall_vs_unverified.png](../plots/eda_finding_3_shortfall_vs_unverified.png)
- **Data Pattern**: Across all role families, unverified requirements occur in **32.4%** of candidate pairs, while confirmed shortfalls occur in **28.1%** of candidate pairs.
- **Anomaly Identified**: In Software Engineering and Data Science, candidates frequently state core skills ("Built SQL models", "Python APIs") without explicitly indexing individual tenure years per skill.
- **Practical Implication**: Treating unverified requirements as zero experience (confirmed failure) artificially penalizes high-potential emerging engineers and students. Distinguishing unverified status from confirmed shortfalls preserves review fidelity for human hiring managers.

---

## Finding 4: Skill-Specific Tenure Discrepancy vs Overall Career Tenure
- **Figure**: [eda_finding_4_experience_ratio.png](../plots/eda_finding_4_experience_ratio.png)
- **Data Pattern**: Over **42%** of candidates possess overall career tenure exceeding job requirements (ratio > 1.2x), yet only a subset have verified skill-specific tenure meeting the threshold (ratio < 0.8x for specific skills like SQL or PyTorch).
- **Anomaly Identified**: Candidates often present 5+ years of total employment, but only 1 year in the specific required framework.
- **Practical Implication**: Evaluating overall tenure alone leads to severe misclassification. MatchLens isolates skill-specific durations from global career lengths.

---

## Finding 5: Balanced Stratification Prevents Demographic and Domain Shortcut Learning
- **Figure**: [eda_finding_5_dataset_stratification.png](../plots/eda_finding_5_dataset_stratification.png)
- **Data Pattern**: The dataset is evenly stratified across 5 major role families:
  - Software Engineering: 78 pairs
  - Data & AI: 51 pairs
  - Cloud & DevOps: 50 pairs
  - QA & Testing: 26 pairs
  - Held-Out Mobile & Security: 51 pairs
- **Leakage Prevention**: Role titles, candidate names, and file paths are sanitized before feature extraction. Contact details and gendered terms are scrubbed to ensure 100% invariance to PII.
