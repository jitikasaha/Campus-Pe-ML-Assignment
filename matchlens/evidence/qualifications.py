"""Educational qualification parsing and status verification."""
import re
from typing import Dict, Any, List
from ..parsing.text_cleaner import split_into_clauses_and_sentences

IN_PROGRESS_REGEX = re.compile(
    r'\b(?:pursuing|enrolled|in\s+progress|expected(?:\s+graduation)?(?:\s+in)?\s+20(?:2[6-9]|3\d)|final\s+year|current\s+student)\b',
    re.IGNORECASE
)

COMPLETED_REGEX = re.compile(
    r'\b(?:graduated|completed|conferred|passed|cgpa|gpa|class\s+of\s+20(?:1\d|2[0-5]))\b',
    re.IGNORECASE
)

DEGREE_MAP = [
    ("PhD", re.compile(r'\b(?:ph\.?d|doctorate|doctoral)\b', re.IGNORECASE)),
    ("Master's", re.compile(r'\b(?:master(?:\'?s)?|m\.?tech|m\.?s\.?|msc|mca|mba)\b', re.IGNORECASE)),
    ("Bachelor's", re.compile(r'\b(?:bachelor(?:\'?s)?|b\.?tech|b\.?e\.?|bsc|bca|b\.?s\.?|undergraduate)\b', re.IGNORECASE)),
]


def extract_qualifications(resume_text: str) -> Dict[str, Any]:
    """
    Extracts degrees and assesses completion status (Completed vs In-Progress).
    """
    if not resume_text:
        return {"degrees": [], "highest_degree": None, "is_in_progress": False}

    sentences = split_into_clauses_and_sentences(resume_text)
    detected_degrees = []
    is_in_progress = False

    for s in sentences:
        for deg_name, deg_rx in DEGREE_MAP:
            if deg_rx.search(s):
                in_prog = bool(IN_PROGRESS_REGEX.search(s))
                if in_prog:
                    is_in_progress = True
                detected_degrees.append({
                    "degree": deg_name,
                    "snippet": s.strip(),
                    "is_in_progress": in_prog
                })

    highest = None
    for level in ["PhD", "Master's", "Bachelor's"]:
        if any(d["degree"] == level for d in detected_degrees):
            highest = level
            break

    return {
        "degrees": detected_degrees,
        "highest_degree": highest,
        "is_in_progress": is_in_progress,
    }

