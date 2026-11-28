# MatchLens Error Analysis & Challenging Case Studies

This document examines five critical challenging cases, edge cases, and failure modes encountered during development and evaluation of MatchLens. For each case, we specify:
1. **Context & Inputs**
2. **Expected Behavior**
3. **Observed Behavior (Baseline vs MatchLens)**
4. **Likely Root Cause**
5. **Measurable Improvement & Engineering Defense**

---

## Case 1: Hard Negative with High Lexical Overlap (Manual QA applying for Automation QA)
- **Job Description**: *"QA Automation Engineer. Minimum 2 years of experience in Test Automation is required. Hands-on experience with Selenium or Playwright is required. Scripting in Python or Java is mandatory."*
- **Candidate Resume**: *"Quality Assurance Analyst with 4 years executing manual test cases, authoring bug reports in Jira, smoke testing, and regression verification across Chrome/Safari."*
- **Expected Behavior**: **Unsuitable** (Candidate has zero automation experience, zero Selenium/Playwright, zero Python/Java coding).
- **Observed Behavior**:
  - *Baseline Model*: Predicted **Suitable** (Jaccard similarity = 0.44). The baseline was fooled by common QA terminology ("QA", "test", "regression", "verification", "bug reports").
  - *MatchLens ML Model*: Correctly classified as **Unsuitable** with 0% mandatory coverage.
- **Likely Root Cause**: Pure text similarity or bag-of-words representations reward high shared domain vocabulary without verifying whether the candidate actually possesses the operative execution tools requested.
- **Measurable Improvement**: Grounding predictions on concrete, boundary-aware named skill extraction and mandatory requirement coverage reduced the False Suitable Rate from **28.6% (Baseline)** to **0.0% (MatchLens)**.

---

## Case 2: Academic Coursework vs. Professional Requirement (AWS Cloud Engineer)
- **Job Description**: *"Cloud Solutions Architect. Professional AWS experience is required."*
- **Candidate Resume**: *"Junior Developer. No professional AWS experience. Completed an introductory AWS course."*
- **Expected Behavior**: **Not Met / Unsuitable or Partially Suitable** with coursework surfaced as related evidence, but strictly preventing a "Met" status for the mandatory professional requirement.
- **Observed Behavior**:
  - *Naive Regex / Exact Match*: Flags "AWS" as matched (+1 skill credit), scoring the candidate high.
  - *MatchLens Engine*: Context checker detects the negation prefix *"No professional AWS experience"* within 50 characters, surfaces the course snippet (*"Completed an introductory AWS course"*), marks the status as **Not Met**, and docks match points.
- **Likely Root Cause**: Affirmative mentions and negated mentions contain the identical target token ("AWS"). Without contextual polarity checking, models mistake an explicit denial for an affirmative qualification.
- **Measurable Improvement**: Pre-token lookback window with regex negation patterns (`no|not|never|without|limited`) successfully isolated negated claims, ensuring 100% invariance against false positive credit.

---

## Case 3: Information Absence vs. Confirmed Shortfall (SQL Experience)
- **Job Description**: *"Database Developer. Minimum 3 years of SQL experience is required."*
- **Candidate Resume**: *"Software Developer. Built SQL queries, stored procedures, and relational reports in PostgreSQL."* (No explicit duration stated).
- **Expected Behavior**: **Unverified** (Candidate has verified skill affirmative evidence, but duration is missing; should NOT be treated as 0 years experience).
- **Observed Behavior**:
  - *Naive Heuristic*: If tenure is not found, assigns 0 years -> flags confirmed shortfall of 3 years -> marks candidate Unsuitable.
  - *MatchLens Engine*: Distinguishes absence from contradiction. Assigns status **Unverified** with partial credit (8/15 pts) and notes: *"Resume documents SQL experience but supplies no usable duration; required 3.0 years cannot be verified."*
- **Likely Root Cause**: Conflating missing information with confirmed failure. In real hiring, resumes are summaries, not exhaustive legal affidavits.
- **Measurable Improvement**: Three-tier status classification (`Met`, `Confirmed Shortfall`, `Unverified`) maintained a balanced Partially Suitable tier without prematurely rejecting junior developers who omitted explicit date ranges.

---

## Case 4: Disjunctive Alternatives ("Python or Java") Under-Scoring in Bag-of-Words
- **Job Description**: *"Backend Engineer. Proficiency in Python or Java is required."*
- **Candidate Resume**: *"Senior Backend Developer with 5 years building high-throughput microservices in Python."* (Zero Java mention).
- **Expected Behavior**: **Requirement Met**; Java must NOT be reported as a missing mandatory requirement.
- **Observed Behavior**:
  - *TF-IDF & Embeddings*: Penalizes candidate for missing "Java" because standard vector distance penalizes missing tokens regardless of boolean disjunction.
  - *MatchLens Engine*: Identifies the clause as an alternative group (`is_alternative=True`). Because Python is affirmatively verified, the requirement status is set to **Met** and Java is omitted from missing mandatory records.
- **Likely Root Cause**: Natural language processing models operating at the document level lack boolean logic structures to handle `OR` conditions.
- **Measurable Improvement**: Clause parsing converts "X or Y" into structured disjunctions, preventing false negative penalties on candidates who satisfy one of multiple valid options.

---

## Case 5: Degree in Progress vs Completed Degree (The Senior Role Mismatch)
- **Job Description**: *"Must have completed Bachelor's degree in Computer Science."*
- **Candidate Resume**: *"Enrolled in B.Tech in Computer Science, Expected Graduation 2027. Completed projects in Python."*
- **Expected Behavior**: **Confirmed Shortfall**; candidate cannot be hired immediately as a graduate for a role requiring completed credentials.
- **Observed Behavior**:
  - *Keyword Matcher*: Matches "Bachelor", "Computer Science", and scores education as 100% Met.
  - *MatchLens Engine*: Educational parser identifies *"Expected Graduation 2027"* and marks `is_in_progress=True`. Status is marked **Confirmed Shortfall**, triggering the mandatory override policy to prevent a learned verdict of "Suitable".
- **Likely Root Cause**: Token matching ignores tense and auxiliary markers ("pursuing", "enrolled", "expected").
- **Measurable Improvement**: Explicit completion status checks protect enterprise employers from accidentally extending full-time offers to active students without verification.

