"""Experience duration analysis, skill-specific tenure mapping, and shortfall detection."""
import re
from typing import Dict, Optional, Tuple, List
from ..parsing.text_cleaner import split_into_clauses_and_sentences
from ..taxonomy.skills_vocab import find_skills_in_text

# Regex for finding years/months tied to experience phrases
DURATION_CLAUSE_REGEX = re.compile(
    r'(?:for\s+|with\s+|over\s+)?(\d+(?:\.\d+)?)\s*\+?\s*(years?|yrs?|months?|mos?)\b',
    re.IGNORECASE
)

DATE_RANGE_REGEX = re.compile(
    r'\b(20\d{2}|19\d{2})\s*(?:-|to|–|—)\s*(20\d{2}|19\d{2}|present|current)\b',
    re.IGNORECASE
)


def extract_skill_durations(resume_text: str) -> Dict[str, float]:
    """
    Extracts explicit durations associated with specific skills.
    e.g. "Built SQL dashboards for 18 months" -> {"SQL": 1.5}
    e.g. "3 years working in Python" -> {"Python": 3.0}
    """
    if not resume_text:
        return {}

    skill_durations: Dict[str, float] = {}
    sentences = split_into_clauses_and_sentences(resume_text)

    for sentence in sentences:
        skills = find_skills_in_text(sentence)
        if not skills:
            continue

        # Look for duration in this sentence
        for m in DURATION_CLAUSE_REGEX.finditer(sentence):
            num = float(m.group(1))
            unit = m.group(2).lower()
            years = round(num / 12.0, 2) if "month" in unit or "mo" in unit else num

            # Associate this duration with all skills present in this local clause
            for skill_name, _, _, _ in skills:
                # Keep highest verified duration for this skill if multiple statements exist
                if skill_name not in skill_durations or years > skill_durations[skill_name]:
                    skill_durations[skill_name] = years

    return skill_durations


def extract_overall_experience_years(resume_text: str) -> Tuple[Optional[float], List[str]]:
    """
    Extracts overall professional experience years from summary statements or date ranges,
    handling overlapping dates to prevent double-counting.
    """
    if not resume_text:
        return None, []

    sentences = split_into_clauses_and_sentences(resume_text)
    notes = []
    max_claimed = None

    # 1. Direct claims like "4 years of overall experience"
    for s in sentences:
        m = re.search(r'(\d+(?:\.\d+)?)\s*\+?\s*years?\s+(?:of\s+)?(?:total|overall|professional|industry)?\s*(?:work\s+)?experience', s, re.IGNORECASE)
        if m:
            years = float(m.group(1))
            if max_claimed is None or years > max_claimed:
                max_claimed = years
                notes.append(f"Explicit tenure claim: {s.strip()}")

    # 2. Date ranges (e.g. 2020 - 2024)
    # Track discrete active years to prevent double counting overlapping roles
    active_years = set()
    current_year = 2026

    for m in DATE_RANGE_REGEX.finditer(resume_text):
        start_yr = int(m.group(1))
        end_str = m.group(2).lower()
        end_yr = current_year if ("present" in end_str or "current" in end_str) else int(end_str)
        if 1980 <= start_yr <= current_year and start_yr <= end_yr <= current_year + 1:
            for y in range(start_yr, end_yr):
                active_years.add(y)

    total_from_dates = len(active_years) if active_years else None
    if total_from_dates:
        notes.append(f"Calculated {total_from_dates} distinct calendar years across employment history (overlapping periods deduped).")

    final_overall = max_claimed if max_claimed is not None else total_from_dates
    return final_overall, notes

