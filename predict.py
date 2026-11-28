"""Top-level entrypoint providing callable predict(resume, job_description) function for MatchLens."""
from typing import Dict, Any
from matchlens.inference import predict as _core_predict


def predict(resume: str, job_description: str) -> Dict[str, Any]:
    """
    Evaluates candidate-job suitability using skills, experience, qualifications,
    and contextual relevance.
    
    Args:
        resume (str): Unstructured plain-text resume of candidate.
        job_description (str): Plain-text job description with requirements.
        
    Returns:
        dict: JSON-serializable dictionary containing:
            - matching_score (float, 0-100)
            - suitability (str: 'Suitable', 'Partially Suitable', or 'Unsuitable')
            - matched_skills (list of dicts)
            - missing_mandatory_requirements (list of dicts)
            - experience_assessment (dict)
            - qualification_assessment (dict)
            - requirements (list of individual requirement assessments)
            - explanation (str)
    """
    return _core_predict(resume, job_description)


if __name__ == "__main__":
    import json

    sample_jd = (
        "Role: Backend Engineer. Hiring in Bengaluru.\n"
        "Requirements:\n"
        "- Hands-on experience with Python and SQL is required.\n"
        "- Docker is preferred."
    )
    sample_resume = (
        "Bengaluru-based engineer.\n"
        "Experience: Hands-on work building Python scripts and SQL reports."
    )

    result = predict(sample_resume, sample_jd)
    print(json.dumps(result, indent=2))

