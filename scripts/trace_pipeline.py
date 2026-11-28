"""Diagnostic script tracing one JD and resume end-to-end through MatchLens."""
import sys, os
sys.path.insert(0, os.path.abspath("."))

from matchlens.parsing.text_cleaner import normalize_text, scrub_pii
from matchlens.requirements.extractor import extract_requirements_from_jd
from matchlens.evidence.assessor import assess_candidate_evidence
from matchlens.modeling.feature_extractor import FeatureExtractor
from predict import predict

jd = "Hiring in Bengaluru. Hands-on experience with Python and SQL is required. Docker is preferred."
resume = "Bengaluru-based engineer. Hands-on work building Python scripts and SQL reports."

print("=== 1. PARSING & SCRUBBING ===")
print("Norm JD:", normalize_text(jd))
print("Norm Resume:", normalize_text(resume))
print("Scrubbed Resume:", scrub_pii(resume))

print("\n=== 2. REQUIREMENT EXTRACTION ===")
reqs = extract_requirements_from_jd(jd)
for r in reqs:
    print(f"[{r.req_type} • {r.priority}] {r.original_text} -> Targets: {r.canonical_targets}")

print("\n=== 3. EVIDENCE ASSESSMENT ===")
assess_res = assess_candidate_evidence(reqs, resume, jd)
print("Matched Skills:")
for m in assess_res.matched_skills:
    print(f"  - {m['skill']} (via: {m.get('matched_via')}, cat: {m['category']}) | JD: \"{m['jd_snippet']}\" | Resume: \"{m['resume_evidence']}\"")
print("Missing Mandatory Requirements:", assess_res.missing_mandatory_requirements)
print("Individual Assessments:")
for a in assess_res.individual_assessments:
    print(f"  [{a.req_type} • {a.priority}] Status: {a.status} | Reason: {a.reason}")

print("\n=== 4. PUBLIC PREDICT API OUTPUT ===")
pred = predict(resume, jd)
print("Suitability:", pred['suitability'])
print("Matching Score:", pred['matching_score'])
print("Matched Skills List:", [m['skill'] for m in pred['matched_skills']])
print("Missing Mandatory List:", [m['requirement_text'] for m in pred['missing_mandatory_requirements']])
