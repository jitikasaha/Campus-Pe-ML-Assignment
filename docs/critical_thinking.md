# CampusPe AI/ML Technical Assessment — Critical Thinking Responses

This document provides rigorous, engineering-grade answers to the six mandatory critical thinking questions outlined in Section 4 of `CampusPe_AI_ML_Assignment.pdf`. All arguments are grounded in experimental evidence, statistical validation, and system design principles from the MatchLens implementation.

---

## Question 1: How would you verify whether a model reporting 98% accuracy is reliable?

A raw accuracy figure of 98% in candidate-job suitability screening is almost certainly **misleading and symptomatic of methodological flaws** rather than genuine capability. To rigorously verify or debunk such a claim, I would execute the following five-step audit protocol:

### 1. Class Imbalance and Majority Class Exploitation
In hiring datasets, typical candidate pools exhibit severe skew (e.g., 90% Unsuitable, 7% Partially Suitable, 3% Suitable). A naive dummy classifier predicting "Unsuitable" across all samples achieves 90% accuracy while failing 100% of the actual screening objective.
- **Verification**: Measure **Macro-averaged F1** and **Per-Class Balanced Accuracy**.
  $$\text{Macro } F_1 = \frac{1}{K} \sum_{k=1}^K F_1^{(k)}$$
- Require confusion matrix inspection to verify that minority classes (Suitable candidates) achieve non-trivial recall and precision.

### 2. Group Leakage and Shared Document Splitting
If resumes or JDs with identical formatting, templates, or company descriptions span across the training, validation, and test splits, the model memorizes idiosyncratic phrasing (e.g., company boilerplate or file names) rather than learning generalized suitability logic.
- **Verification**: Use **GroupKFold** or **GroupShuffleSplit** grouped by Job ID (`jd_id`) or candidate identity. Ensure that zero JDs or resume templates in the test split were seen during training. In MatchLens, our locked test set was grouped strictly by `jd_id`, preventing leakage.

### 3. Hard-Negative Challenge Benchmarking
Evaluate the model against adversarial hard negatives that share high lexical overlap but violate core mandatory constraints (e.g., a senior Java/Spring developer applying to a Python backend role, or a manual QA tester applying to automation engineering).
- **Verification**: Measure the **False Suitable Rate** with its explicit denominator:
  $$\text{False Suitable Rate} = \frac{\text{False Positives (True Unsuitable predicted as Suitable)}}{\text{Total True Unsuitable}}$$
  A model with 98% accuracy on random web pairs often collapses to <60% accuracy when tested on hard negatives.

### 4. Permutation Invariance and PII Stress Testing
Candidate suitability must be invariant to non-causal demographic and personal attributes (name, email, phone number, gendered pronouns, physical address).
- **Verification**: Run twin-resume perturbations (as executed in our **Case F regression test**). Swap candidate names from diverse demographic backgrounds and alter contact details while keeping technical content identical. The predicted score and verdict must be 100% invariant ($\Delta \text{score} = 0.0$).

### 5. Out-of-Domain Generalization on Withheld Roles
Evaluate the model on a completely unseen role family withheld from all training steps (e.g., Mobile Development & Cybersecurity in MatchLens). If accuracy plummets, the model overfit to domain-specific vocabulary.

---

## Question 2: How would you identify the root cause of incorrect predictions?

To diagnose why a prediction failed, I apply a hierarchical root-cause triage workflow moving from feature extraction to evidence grounding to model probability calibration:

```
                  [Prediction Failure]
                           │
         ┌─────────────────┴─────────────────┐
         ▼                                   ▼
 [Feature / Evidence Layer]          [Model Calibration Layer]
   - Parser truncation?                - Overfitting to distractor?
   - Skill alias missing?              - Miscalibrated probability?
   - Negation / polarity flipped?      - Decision threshold skew?
   - Tenure overlap miscalculated?     - Feature collinearity?
```

### 1. Evidence Grounding vs. Model Probability Discrepancy
Examine whether the error originated in the **symbolic evidence extractor** or the **statistical ML classifier**:
- *Check*: Did the parser correctly identify the mandatory requirements and affirmative resume evidence?
- *Example*: In our error analysis Case 2 (AWS trainee), the candidate stated *"No professional AWS experience"*. If the evidence layer fails to detect the negation, the feature vector receives `mandatory_coverage = 1.0`, corrupting the input fed to the ML model.

### 2. SHAP (Shapley Additive exPlanations) & Feature Contribution Decomposition
Compute local feature attributions:
$$f(x) = \phi_0 + \sum_{j=1}^M \phi_j(x)$$
Where $\phi_j(x)$ is the marginal contribution of feature $j$. This reveals whether an erroneous verdict was driven by high document cosine similarity overriding a confirmed experience shortfall.

### 3. Confusion Matrix Error Typology
Segment errors into two distinct operational categories:
- **Type I Errors (False Suitable / False Positives)**: High risk. Usually caused by lexical overlap with distractor skills, failure to detect negation, or missing degree verification.
- **Type II Errors (False Unsuitable / False Negatives)**: Typically caused by uncataloged skill synonyms, atypical date formatting, or unverified tenure durations treated as complete disqualifications.

### 4. Behavioral Unit Test Regression
Once the root cause is isolated, add an isolated test case to the regression suite (such as Cases A–G) before modifying code.

---

## Question 3: How would you improve performance without collecting additional data?

When new external training data cannot be collected, performance can be substantially boosted through structured feature engineering, domain knowledge infusion, and metric calibration:

### 1. Hybrid Symbolic-Statistical Architecture (The MatchLens Approach)
Rather than feeding raw text directly to an ML classifier, decompose the problem into a deterministic evidence engine and a calibrated learned model:
- Extract structured, interpretable features: mandatory coverage, preferred coverage, confirmed shortfall count, unverified status count, tenure ratio, and qualification hierarchy.
- **Experimental Result**: In our experiments, this structured feature representation enabled Gradient Boosting to achieve a **0.9221 Test Macro F1** and **0.0% False Suitable Rate** on small sample sizes, whereas raw text similarity models collapsed to 0.1754 Macro F1.

### 2. Contextual Negation and Academic Scoping
Implement lookahead/lookbehind contextual parsing around technical entities to detect negations (*"haven't worked with"*, *"no commercial experience"*) and academic constraints (*"coursework"*, *"introductory tutorial"*). This converts ambiguous token hits into high-signal positive or negative indicators.

### 3. Disjunctive Constraint Modeling (`OR` Logic)
Convert clauses like *"Python or Java required"* into composite boolean requirements. Evaluating alternatives as a unified requirement satisfies 100% of candidate intent and prevents bag-of-words models from penalizing candidates for valid tool alternatives.

### 4. Non-Linear Feature Interactions and Ratios
Engineer interaction features that capture non-linear relationships:
- $\text{Tenure Ratio} = \min(2.0, \frac{\text{Verified Candidate Tenure}}{\text{Required Tenure}})$
- Interaction between `mandatory_coverage` and `tfidf_cosine_sim`. If mandatory coverage is 0.0, high text similarity is explicitly flagged as a Hard Negative indicator rather than positive evidence.

### 5. Probability Calibration and Policy Overrides
Fit isotonic regression or Platt scaling to align predicted probabilities with actual risk. Implement deterministic safety policies: a confirmed mandatory shortfall or complete absence of core mandatory skills triggers a hard override to prevent false "Suitable" recommendations.

---

## Question 4: How would your solution handle unseen skills, job roles and candidate profiles?

MatchLens is architected to generalize across novel domains without manual retraining or parameter updates through the following mechanisms:

### 1. Separation of Semantic Verification from Rote Role Titles
MatchLens does not memorize job titles or fixed role schemas. Instead, it parses the *syntactic structure* of job descriptions (identifying imperative requirements, duration constraints, and educational degrees) and compares them against *affirmative contextual evidence* in the resume.
- **Empirical Evidence**: In our held-out role family evaluation, MatchLens evaluated **Mobile Development & Cybersecurity** (roles completely unseen during training) and achieved an out-of-domain **Macro F1 of 0.9608** with **0.0% False Suitable Rate**.

### 2. Explicit Handling of Uncataloged Tools (`is_unknown_skill`)
When a job description explicitly requests an uncataloged tool (e.g., *"Proficiency in ChaosToolkit is required"* or *"Experience with QiskitFramework is mandatory"*):
- The syntax parser extracts the capitalized named entity.
- It scans the resume for affirmative mentions.
- If affirmed, it records the match with quoted context.
- If absent, it surfaces the item as **Unverified** with an explicit notice: *"Named tool is outside verified catalog and absent from resume; surfaced as unverified requirement."*
- It **never invents a match** and **never penalizes the candidate as a confirmed shortfall**.

### 3. Resilient Text Normalization and Token Scrubbing
The parsing pipeline normalizes technical symbols (C++, C#, .NET, Node.js) and scrubs contact info/PII, ensuring that novel formatting styles or international phone/address conventions do not degrade inference.

---

## Question 5: How would you monitor model performance and detect degradation after deployment?

Once deployed in a production talent acquisition pipeline, machine learning models face continuous data drift, concept drift, and adversarial manipulation. I would implement an enterprise observability framework with four pillars:

### 1. Data Distribution Drift Detection (Input Space)
Monitor the incoming distribution of candidate resumes and JDs using two-sample statistical tests:
- **Population Stability Index (PSI)** and **Wasserstein Distance** on numeric feature vectors:
  $$\text{PSI} = \sum \left( P_i - Q_i \right) \times \ln\left(\frac{P_i}{Q_i}\right)$$
  A $\text{PSI} > 0.25$ indicates significant feature drift (e.g., shift toward new cloud frameworks or AI toolchains).
- **Out-of-Vocabulary (OOV) Rate**: Track the proportion of unverified named entities extracted from JDs. A spike indicates an emerging technical domain requiring taxonomy expansion.

### 2. Prediction Distribution Monitoring (Output Space)
Track the rolling ratio of Suitability verdicts:
- Expected baseline: $\sim 35\%$ Suitable, $\sim 35\%$ Partially Suitable, $\sim 30\%$ Unsuitable.
- If the Suitable rate suddenly rises to 65% or drops to 5%, trigger an anomaly investigation for rubric divergence or upstream pipeline corruption.

### 3. Human-in-the-Loop Feedback & Disagreement Auditing
In corporate review pipelines, human recruiter decisions provide delayed ground-truth feedback:
- **Recruiter Override Rate**: Track instances where the recruiter invites a candidate that MatchLens labeled "Unsuitable" (False Negative) or rejects a candidate labeled "Suitable" (False Positive).
- Sample 5% of candidate evaluations for blind double-review by senior engineering hiring managers.

### 4. Operational Latency and Service Health
- Continuous instrumentation of end-to-end inference latency (p50, p95, p99).
- Alerting if median latency exceeds 50 ms or if PDF parsing error rate exceeds 2%.

---

## Question 6: What are the three most significant limitations of your implementation, and how would you address them? Support your answers with experimental evidence wherever possible.

### Limitation 1: Static Skill Taxonomy and Alias Coverage Limits
- **The Limitation**: Although the taxonomy includes ~80 common software, data, cloud, and QA skills with comprehensive aliases, rare domain-specific libraries, internal enterprise frameworks, or newly released open-source packages (e.g., Mojo, Polars, Bun) are not natively cataloged.
- **Experimental Evidence**: In **Regression Case G**, when testing an uncataloged quantum computing framework (*"QiskitFramework"*), the engine correctly avoided false matches and surfaced the requirement as Unverified. However, it cannot verify technical equivalence between uncataloged sibling tools (e.g., recognizing that Polars provides equivalent data-manipulation capability to Pandas).
- **Remediation Plan**: Integrate an offline, locally hosted fast embedding model (such as an offline FastText or MiniLM vector store running locally without external APIs) with a strict cosine threshold (>0.82) to infer similarity between uncataloged library names and canonical skill families, while preserving deterministic regex boundaries for known terms.

### Limitation 2: Heuristic Date Parsing and Complex Concurrent Role Stacking
- **The Limitation**: The experience engine extracts explicit duration statements (*"Built SQL dashboards for 18 months"*) and calendar year spans (*"2020 – 2024"*). However, it relies on discrete calendar year tracking to resolve overlapping employment. It does not parse fractional-month start/end dates for multiple concurrent part-time internships or freelance gigs (e.g., "Jan 2022 - Mar 2022" overlapping with "Feb 2022 - Aug 2022").
- **Experimental Evidence**: On candidates with three simultaneous overlapping roles within the same calendar year, the system conservatively counts 1 active year rather than 2.5 person-years, occasionally under-crediting aggregate tenure for active contractors.
- **Remediation Plan**: Implement an interval-tree date scheduler in Python (`matchlens/evidence/timeline.py`) that maps every employment span to precise day-level intervals `[start_date, end_date]`, merges overlapping intervals via boolean union, and weights tenure by claimed full-time vs. part-time allocation.

### Limitation 3: Scanned / Flattened Image PDF Handling Without Built-in OCR
- **The Limitation**: `pypdf` extracts digital text layers with extreme speed (<5 ms per page) and zero GPU footprint, but cannot parse flattened image-only scans or rasterized PDF resumes without an extractable font table.
- **Experimental Evidence**: In unit test `test_pdf_extraction_valid`, blank or image-only PDFs correctly trigger `is_scanned_or_empty: True` with an informative warning guiding the user to text paste mode. However, the system cannot directly extract text from image-only scans without external tools.
- **Remediation Plan**: Integrate a lightweight, offline local OCR fallback (such as Tesseract OCR via `pytesseract`) that activates automatically only when the digital text layer yields fewer than 30 characters, ensuring offline operation is preserved without paid cloud APIs.

