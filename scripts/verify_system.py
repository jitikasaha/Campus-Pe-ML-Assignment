"""System verification script:
1. Model loading confirmation
2. Agreement between Python predict() and FastAPI /api/predict
3. PDF upload via FastAPI endpoint
4. Fresh unseen pair evaluation (SRE role)
"""
import io, sys, os
sys.path.insert(0, os.path.abspath("."))

from fastapi.testclient import TestClient
from app import app
from predict import predict
from matchlens.config import MODEL_ARTIFACT_PATH
import joblib

# 1. Confirm model artifact
artifacts = joblib.load(MODEL_ARTIFACT_PATH)
print("Loaded model type:", type(artifacts['model']).__name__)
print("Classes:", artifacts['classes'])
print("Features count:", len(artifacts['feature_names']))

# 2. Test Agreement: Python predict() vs FastAPI /api/predict
client = TestClient(app)
test_jd = "Full Stack Engineer. Proficiency in React and Node.js is required. Experience with TypeScript is preferred."
test_resume = "Software Developer with 3 years building web apps in React and Node.js. Used TypeScript in past 6 months."

direct_res = predict(test_resume, test_jd)
api_res = client.post("/api/predict", json={"resume": test_resume, "job_description": test_jd}).json()

assert direct_res["matching_score"] == api_res["matching_score"], "Score mismatch!"
assert direct_res["suitability"] == api_res["suitability"], "Suitability mismatch!"
assert len(direct_res["matched_skills"]) == len(api_res["matched_skills"]), "Matched skills count mismatch!"
print("API & Python predict() agreement verified! Score:", direct_res["matching_score"], "Verdict:", direct_res["suitability"])

# 3. Test PDF Upload endpoint
from pypdf import PdfWriter
if os.path.exists("CampusPe_AI_ML_Assignment.pdf"):
    with open("CampusPe_AI_ML_Assignment.pdf", "rb") as f:
        pdf_bytes = f.read()
else:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buf = io.BytesIO()
    writer.write(buf)
    pdf_bytes = buf.getvalue()

resp = client.post("/api/upload-pdf", files={"file": ("test_resume.pdf", pdf_bytes, "application/pdf")})
assert resp.status_code == 200, f"PDF upload failed with status {resp.status_code}"
pdf_data = resp.json()
print("PDF Upload endpoint verified! Extracted text length:", len(pdf_data["text"]), "Pages:", pdf_data["num_pages"])

# 4. Fresh unseen candidate-job pair beyond demo
fresh_jd = """Role: Site Reliability Engineer (SRE).
Minimum 3 years of Linux systems administration is required.
Hands-on experience with Kubernetes and Terraform is mandatory.
Bachelor degree in Engineering or Computer Science.
Prometheus monitoring is preferred."""

fresh_resume = """Senior DevOps Engineer with 4 years managing Ubuntu and Debian Linux servers in high-scale environments.
Engineered infrastructure as code using Terraform across hybrid clouds.
Orchestrated multi-tenant microservices clusters on Kubernetes (K8s).
Configured Prometheus metrics alerts and Grafana dashboards.
Education: Bachelor of Technology (B.Tech) in Computer Science, 2020."""

fresh_res = predict(fresh_resume, fresh_jd)
print("\n=== FRESH UNSEEN SRE PAIR EVALUATION ===")
print("Score:", fresh_res["matching_score"], "/ 100")
print("Verdict:", fresh_res["suitability"])
print("Matched Skills:", [(m["skill"], m.get("matched_via")) for m in fresh_res["matched_skills"]])
print("Missing Mandatory:", [m["requirement_text"] for m in fresh_res["missing_mandatory_requirements"]])
print("Requirements Assessment:")
for r in fresh_res["requirements"]:
    print(f"  [{r['req_type']} - {r['priority']}] {r['status']}: {r['reason']}")
