"""FastAPI backend application for MatchLens review tool."""
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from matchlens.config import DATA_DIR, BENCHMARK_RESULTS_PATH
from matchlens.inference import predict as core_predict, ModelUnavailableError
from matchlens.parsing.pdf_parser import extract_text_from_pdf, PDFParsingError

app = FastAPI(
    title="MatchLens API",
    description="Intelligent candidate-job suitability and evidence engine",
    version="1.0.0"
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIST = Path(__file__).resolve().parent / "frontend" / "dist"


class PredictRequest(BaseModel):
    resume: str
    job_description: str


class CompareVariant(BaseModel):
    id: str
    label: str
    experience_sentence: str


class CompareRequest(BaseModel):
    job_description: str
    base_resume: str
    variants: List[CompareVariant]


# -----------------------------------------------------------------------------
# Curated Sample Data
# -----------------------------------------------------------------------------
SAMPLE_JD = (
    "Role: Senior Backend Python Engineer. Location: Bengaluru.\n\n"
    "About the Role:\n"
    "We are seeking an experienced Backend Engineer to build high-scale distributed services.\n\n"
    "Key Requirements:\n"
    "- Minimum 3 years of hands-on experience with Python is required.\n"
    "- Proficiency in SQL (PostgreSQL or MySQL) is mandatory.\n"
    "- Production experience with Docker and REST APIs is required.\n"
    "- Bachelor's degree in Computer Science or related engineering field.\n"
    "- Experience with AWS or Kubernetes is preferred."
)

SAMPLE_RESUME = (
    "Aarav Mehta | Bengaluru | aarav.mehta@example.com\n\n"
    "Professional Summary:\n"
    "Software Engineer with 4 years of experience designing and deploying scalable backend services.\n\n"
    "Education:\n"
    "Bachelor of Engineering in Computer Science, Graduated 2021.\n\n"
    "Experience:\n"
    "- Developed production Python microservices using FastAPI and Django for 4 years.\n"
    "- Engineered relational schemas and optimized high-throughput SQL queries in PostgreSQL.\n"
    "- Packaged microservices into Docker containers for automated CI/CD deployments.\n"
    "- Configured AWS EC2 and S3 storage instances for cloud data pipelines.\n\n"
    "Technical Skills:\n"
    "Python, SQL, PostgreSQL, Docker, AWS, REST API, Git, Linux."
)


@app.get("/api/health")
def health_check():
    """System health and model readiness check."""
    from matchlens.inference import get_model_artifacts
    try:
        get_model_artifacts()
        model_ready = True
        err = None
    except Exception as e:
        model_ready = False
        err = str(e)

    return {
        "status": "healthy" if model_ready else "degraded",
        "model_loaded": model_ready,
        "error": err,
        "version": "1.0.0"
    }


@app.get("/api/sample")
def get_sample_data():
    """Provides curated sample JD and resume for one-click testing."""
    return {
        "job_description": SAMPLE_JD,
        "resume": SAMPLE_RESUME,
        "role_title": "Senior Backend Python Engineer",
        "notes": "Demonstrates full compliance with mandatory requirements, exceeding duration, and preferred skills."
    }


@app.post("/api/predict")
def run_predict(req: PredictRequest):
    """Executes suitability evaluation and evidence extraction."""
    try:
        result = core_predict(req.resume, req.job_description)
        return result
    except ModelUnavailableError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")


@app.post("/api/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """Extracts plain text from uploaded PDF resume, with scanned PDF detection."""
    try:
        contents = await file.read()
        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty (0 bytes).")

        parse_result = extract_text_from_pdf(contents)
        return {
            "filename": file.filename,
            "text": parse_result["text"],
            "num_pages": parse_result["num_pages"],
            "is_scanned_or_empty": parse_result["is_scanned_or_empty"],
            "warning": parse_result["warning"]
        }
    except PDFParsingError as e:
        raise HTTPException(status_code=422, detail=f"PDF Parsing Failed: {str(e)}. Please use text paste mode.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error parsing file: {str(e)}")


@app.get("/api/benchmark")
def get_benchmark_results():
    """Retrieves locked benchmark results and evaluation metrics."""
    if not BENCHMARK_RESULTS_PATH.exists():
        raise HTTPException(
            status_code=404,
            detail="Benchmark results not found. Please run 'python -m matchlens.modeling.train' first."
        )
    with open(BENCHMARK_RESULTS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data


@app.post("/api/compare")
def compare_evidence_variants(req: CompareRequest):
    """
    Evaluates 3 variants of an experience claim live through the public prediction pipeline.
    Never hardcoded: each variant is processed fresh through extract_requirements_from_jd,
    assess_candidate_evidence, and the trained model.
    """
    results = []

    for var in req.variants:
        # Construct candidate resume by injecting the variant sentence into base resume
        # Replace existing experience bullet with the variant experience sentence
        variant_resume = (
            f"Candidate Profile | Bengaluru\n\n"
            f"Education: Bachelor's Degree in Computer Science, 2021.\n\n"
            f"Experience:\n"
            f"- {var.experience_sentence}\n"
            f"- Designed and implemented PostgreSQL database tables and SQL routines.\n\n"
            f"Skills: Python, SQL, PostgreSQL."
        )

        pred = core_predict(variant_resume, req.job_description)

        # Find status of experience requirement
        exp_req = next((r for r in pred["requirements"] if r["req_type"] == "Experience"), None)
        exp_status = exp_req["status"] if exp_req else "Unknown"
        exp_reason = exp_req["reason"] if exp_req else "No experience clause found."

        results.append({
            "variant_id": var.id,
            "label": var.label,
            "experience_sentence": var.experience_sentence,
            "experience_status": exp_status,
            "experience_reason": exp_reason,
            "matching_score": pred["matching_score"],
            "suitability": pred["suitability"],
            "explanation": pred["explanation"],
            "override_applied": pred.get("override_applied", False),
            "override_reason": pred.get("override_reason")
        })

    return {
        "job_description": req.job_description,
        "results": results
    }


# Mount built static frontend if present
if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = FRONTEND_DIST / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(FRONTEND_DIST / "index.html")

