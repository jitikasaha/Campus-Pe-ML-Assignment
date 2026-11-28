"""Core inference engine for MatchLens, providing evidence extraction, ML scoring,
verdict override policy, and grounded explanation generation."""
import json
from pathlib import Path
from typing import Dict, Any, Optional
import numpy as np
import joblib

from .config import (
    MODEL_ARTIFACT_PATH,
    MODEL_METADATA_PATH,
    SUITABLE,
    PARTIALLY_SUITABLE,
    UNSUITABLE,
    PRIORITY_MANDATORY,
    STATUS_MET,
    STATUS_CONFIRMED_SHORTFALL,
    STATUS_UNVERIFIED,
    STATUS_NOT_MET,
    TYPE_EXPERIENCE,
    TYPE_QUALIFICATION
)
from .parsing.text_cleaner import scrub_pii, normalize_text
from .requirements.extractor import extract_requirements_from_jd
from .evidence.assessor import assess_candidate_evidence
from .modeling.feature_extractor import FeatureExtractor


class ModelUnavailableError(Exception):
    """Raised when the serialized model artifact cannot be located."""
    pass


_LOADED_ARTIFACTS = None


def get_model_artifacts() -> Dict[str, Any]:
    """Loads and caches the model artifacts."""
    global _LOADED_ARTIFACTS
    if _LOADED_ARTIFACTS is None:
        if not MODEL_ARTIFACT_PATH.exists():
            raise ModelUnavailableError(
                f"Model artifact not found at '{MODEL_ARTIFACT_PATH}'. "
                "Recovery Instruction: Please run 'python -m matchlens.modeling.train' to train and save the model before calling inference."
            )
        try:
            _LOADED_ARTIFACTS = joblib.load(MODEL_ARTIFACT_PATH)
        except Exception as e:
            raise ModelUnavailableError(
                f"Failed to load model artifact at '{MODEL_ARTIFACT_PATH}': {str(e)}. "
                "Recovery Instruction: Please retrain the model by running 'python -m matchlens.modeling.train'."
            )
    return _LOADED_ARTIFACTS


def calculate_match_score(
    assessment_dict: Dict[str, Any],
    tfidf_sim: float
) -> float:
    """
    Computes calibrated match score between 0 and 100 based on verified evidence:
    - Mandatory requirement coverage (50 pts)
    - Preferred requirement coverage (20 pts)
    - Experience duration alignment (15 pts)
    - Qualification compliance (10 pts)
    - Document contextual similarity (5 pts)
    - Penalty for confirmed mandatory shortfalls (-25 pts each)
    """
    reqs = assessment_dict.get("requirements", [])
    mand_reqs = [r for r in reqs if r.get("priority") == PRIORITY_MANDATORY]
    pref_reqs = [r for r in reqs if r.get("priority") == "Preferred"]

    mand_met = sum(1 for r in mand_reqs if r.get("status") == STATUS_MET)
    mand_shortfalls = sum(1 for r in mand_reqs if r.get("status") == STATUS_CONFIRMED_SHORTFALL)
    pref_met = sum(1 for r in pref_reqs if r.get("status") == STATUS_MET)

    mand_pct = (mand_met / len(mand_reqs)) if mand_reqs else 1.0
    pref_pct = (pref_met / len(pref_reqs)) if pref_reqs else 0.5

    # Base score
    score = (mand_pct * 50.0) + (pref_pct * 20.0)

    # Experience contribution
    exp_summary = assessment_dict.get("experience_assessment", {})
    exp_reqs = [r for r in reqs if r.get("req_type") == TYPE_EXPERIENCE]
    if exp_reqs:
        exp_status = exp_reqs[0].get("status")
        if exp_status == STATUS_MET:
            score += 15.0
        elif exp_status == STATUS_UNVERIFIED:
            score += 8.0 # Partial credit for unverified tenure
        elif exp_status == STATUS_CONFIRMED_SHORTFALL:
            score += 3.0
    else:
        score += 15.0

    # Qualification contribution
    qual_summary = assessment_dict.get("qualification_assessment", {})
    qual_reqs = [r for r in reqs if r.get("req_type") == TYPE_QUALIFICATION]
    if qual_reqs:
        q_status = qual_reqs[0].get("status")
        if q_status == STATUS_MET:
            score += 10.0
        elif q_status == STATUS_CONFIRMED_SHORTFALL:
            score += 4.0
    else:
        score += 10.0

    # Contextual TF-IDF bonus
    score += min(5.0, tfidf_sim * 10.0)

    # Penalty for confirmed shortfalls
    score -= (mand_shortfalls * 25.0)

    # Bounded strictly between 0.0 and 100.0
    return round(float(np.clip(score, 0.0, 100.0)), 1)


def generate_concise_explanation(
    verdict: str,
    score: float,
    assessment_dict: Dict[str, Any],
    override_applied: bool,
    override_reason: Optional[str]
) -> str:
    """Generates an evidence-grounded explanation summarizing the verdict."""
    matched_skills = [m["skill"] for m in assessment_dict.get("matched_skills", [])]
    missing_mand = [m["requirement_text"] for m in assessment_dict.get("missing_mandatory_requirements", [])]
    exp_summary = assessment_dict.get("experience_assessment", {})
    qual_summary = assessment_dict.get("qualification_assessment", {})

    parts = []
    parts.append(f"Candidate scored {score}/100 and is classified as {verdict}.")

    if matched_skills:
        parts.append(f"Verified affirmative evidence for {len(matched_skills)} required skill(s): {', '.join(matched_skills[:5])}{'...' if len(matched_skills) > 5 else ''}.")
    else:
        parts.append("No affirmative evidence found for requested skills.")

    if missing_mand:
        parts.append(f"Identified {len(missing_mand)} mandatory requirement gap(s) or confirmed shortfall(s): \"{missing_mand[0]}\".")

    if override_applied and override_reason:
        parts.append(f"Policy override: {override_reason}")

    return " ".join(parts)


def predict(resume: str, job_description: str) -> Dict[str, Any]:
    """
    Public API evaluating candidate-job suitability.
    Accepts two plain-text strings and returns a fully JSON-serializable dictionary.
    
    Args:
        resume: Plain-text string of candidate resume.
        job_description: Plain-text string of job description.
        
    Returns:
        JSON-serializable dictionary with matching_score, suitability, matched_skills,
        missing_mandatory_requirements, experience_assessment, qualification_assessment,
        requirements, and prediction explanation.
    """
    if not isinstance(resume, str) or not isinstance(job_description, str):
        raise ValueError("Both 'resume' and 'job_description' must be plain-text strings.")

    clean_res = normalize_text(scrub_pii(resume))
    clean_jd = normalize_text(job_description)

    if not clean_res.strip() or not clean_jd.strip():
        # Clean empty input handling
        return {
            "matching_score": 0.0,
            "suitability": UNSUITABLE,
            "matched_skills": [],
            "missing_mandatory_requirements": [],
            "experience_assessment": {"overall_years": None, "skill_durations": {}, "notes": []},
            "qualification_assessment": {"highest_degree": None, "is_in_progress": False, "degrees": []},
            "requirements": [],
            "explanation": "Empty resume or job description provided. Please provide text for both inputs.",
            "override_applied": False,
            "override_reason": None,
            "learned_verdict": UNSUITABLE,
            "confidence_probabilities": {"Unsuitable": 1.0, "Partially Suitable": 0.0, "Suitable": 0.0}
        }

    # 1. Load trained model artifacts
    artifacts = get_model_artifacts()
    model = artifacts["model"]
    fe: FeatureExtractor = artifacts["feature_extractor"]

    # 2. Extract features and detailed evidence assessment
    feature_vec, assessment_dict = fe.extract_single_pair(clean_res, clean_jd)
    tfidf_sim = float(feature_vec[-1])

    # 3. Model Inference (Probabilities & Learned Verdict)
    X_input = feature_vec.reshape(1, -1)
    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(X_input)[0]
        prob_dict = {
            UNSUITABLE: round(float(probs[0]), 4),
            PARTIALLY_SUITABLE: round(float(probs[1]), 4),
            SUITABLE: round(float(probs[2]), 4)
        }
        learned_class_idx = int(np.argmax(probs))
    else:
        pred_label = model.predict(X_input)[0]
        learned_class_idx = int(pred_label)
        prob_dict = {UNSUITABLE: 0.0, PARTIALLY_SUITABLE: 0.0, SUITABLE: 0.0}
        prob_dict[artifacts["classes"][learned_class_idx]] = 1.0

    learned_verdict = artifacts["classes"][learned_class_idx]

    # 4. Confirmed Shortfall Override Policy
    # Policy Rule: If candidate has a confirmed mandatory shortfall or is missing core mandatory skills,
    # they cannot be awarded "Suitable".
    final_verdict = learned_verdict
    override_applied = False
    override_reason = None

    confirmed_mand_shortfalls = [
        r for r in assessment_dict.get("requirements", [])
        if r.get("priority") == PRIORITY_MANDATORY and r.get("status") == STATUS_CONFIRMED_SHORTFALL
    ]
    missing_mand_skills = [
        r for r in assessment_dict.get("requirements", [])
        if r.get("priority") == PRIORITY_MANDATORY and r.get("status") == STATUS_NOT_MET
    ]
    mand_reqs = [r for r in assessment_dict.get("requirements", []) if r.get("priority") == PRIORITY_MANDATORY]
    mand_cov = (sum(1 for r in mand_reqs if r.get("status") == STATUS_MET) / len(mand_reqs)) if mand_reqs else 1.0

    if learned_verdict == SUITABLE:
        if confirmed_mand_shortfalls:
            final_verdict = PARTIALLY_SUITABLE
            override_applied = True
            shortfall_text = confirmed_mand_shortfalls[0].get("requirement_text")
            override_reason = f"Candidate has confirmed mandatory shortfall ('{shortfall_text}'). Overriding learned verdict from Suitable to Partially Suitable."
        elif missing_mand_skills:
            final_verdict = UNSUITABLE
            override_applied = True
            gap_text = missing_mand_skills[0].get("requirement_text")
            override_reason = f"Candidate completely lacks mandatory requirement ('{gap_text}'). Overriding learned verdict from Suitable to Unsuitable."
    elif learned_verdict == UNSUITABLE:
        # Safeguard: If candidate satisfies all mandatory requirements with zero shortfalls,
        # they must not be marked Unsuitable due to brief text length artifacts.
        if mand_cov >= 1.0 and not confirmed_mand_shortfalls and not missing_mand_skills:
            unverified_mand = [r for r in mand_reqs if r.get("status") == STATUS_UNVERIFIED]
            if unverified_mand:
                final_verdict = PARTIALLY_SUITABLE
                override_applied = True
                override_reason = "Overridden from Unsuitable to Partially Suitable: Candidate meets core skills with unverified secondary conditions."
            else:
                final_verdict = SUITABLE
                override_applied = True
                override_reason = "Overridden from Unsuitable to Suitable: Candidate meets 100% of mandatory requirements with zero confirmed shortfalls."

    # 5. Calculate calibrated match score (0-100)
    match_score = calculate_match_score(assessment_dict, tfidf_sim)

    # 6. Concise explanation
    explanation = generate_concise_explanation(
        verdict=final_verdict,
        score=match_score,
        assessment_dict=assessment_dict,
        override_applied=override_applied,
        override_reason=override_reason
    )

    return {
        "matching_score": match_score,
        "suitability": final_dict_verdict(final_verdict),
        "matched_skills": assessment_dict.get("matched_skills", []),
        "missing_mandatory_requirements": assessment_dict.get("missing_mandatory_requirements", []),
        "experience_assessment": assessment_dict.get("experience_assessment", {}),
        "qualification_assessment": assessment_dict.get("qualification_assessment", {}),
        "requirements": assessment_dict.get("requirements", []),
        "explanation": explanation,
        "override_applied": override_applied,
        "pre_override_verdict": learned_verdict if override_applied else None,
        "override_reason": override_reason,
        "confidence_probabilities": prob_dict,
        "document_similarity": round(tfidf_sim, 4)
    }


def final_dict_verdict(val: str) -> str:
    """Enforces strictly one of the 3 allowed verdict strings."""
    if val in [SUITABLE, PARTIALLY_SUITABLE, UNSUITABLE]:
        return val
    return UNSUITABLE

