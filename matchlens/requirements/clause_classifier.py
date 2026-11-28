"""Classifier for Job Description clauses into functional requirement types and priorities."""
import re
from typing import Tuple, Optional
from ..config import (
    TYPE_SKILL,
    TYPE_EXPERIENCE,
    TYPE_QUALIFICATION,
    TYPE_LOCATION,
    TYPE_OTHER,
    PRIORITY_MANDATORY,
    PRIORITY_PREFERRED,
    PRIORITY_UNSPECIFIED,
)

# Regex Patterns for Priority
MANDATORY_REGEX = re.compile(
    r'\b(?:required|must(?:\s+have|\s+be|\s+possess)?|essential|mandatory|minimum(?:\s+of)?|need(?:s)?\s+to\s+have)\b',
    re.IGNORECASE
)
PREFERRED_REGEX = re.compile(
    r'\b(?:preferred|plus|nice\s+to\s+have|good\s+to\s+have|bonus|desired|advantageous|optional|a\s+plus)\b',
    re.IGNORECASE
)
AMBIGUOUS_REGEX = re.compile(
    r'\b(?:familiarity\s+with|exposure\s+to|knowledge\s+of|working\s+understanding|open\s+to)\b',
    re.IGNORECASE
)

# Regex Patterns for Requirement Types
LOCATION_REGEX = re.compile(
    r'\b(?:location|hiring\s+in|based\s+in|work\s+from\s+home|remote|hybrid|onsite|relocate|relocation|bengaluru|bangalore|mumbai|delhi|hyderabad|pune|chennai|gurugram|noida)\b',
    re.IGNORECASE
)
EXPERIENCE_DURATION_REGEX = re.compile(
    r'\b(?:\d+(?:\.\d+)?|\b(?:one|two|three|four|five|six|seven|eight|nine|ten)\b)\+?\s*(?:years?|yrs?|months?|mos?)\b',
    re.IGNORECASE
)
QUALIFICATION_DEGREE_REGEX = re.compile(
    r'\b(?:bachelor(?:\'?s)?|master(?:\'?s)?|b\.?e\.?|b\.?tech|m\.?tech|m\.?s\.?|ph\.?d|doctorate|diploma|degree|graduate)\b',
    re.IGNORECASE
)


def classify_clause_priority(clause: str, section_header: Optional[str] = None) -> Tuple[str, Optional[str]]:
    """
    Determines requirement priority (Mandatory, Preferred, Unspecified)
    and surfaces ambiguity notes when phrasing is uncertain.
    """
    has_mandatory = bool(MANDATORY_REGEX.search(clause))
    has_preferred = bool(PREFERRED_REGEX.search(clause))
    has_ambiguous = bool(AMBIGUOUS_REGEX.search(clause))

    if has_preferred and not has_mandatory:
        return PRIORITY_PREFERRED, None
    
    if has_mandatory and not has_preferred:
        return PRIORITY_MANDATORY, None

    if has_mandatory and has_preferred:
        # Conflict in same sentence, e.g. "Required 2 years, AWS preferred"
        return PRIORITY_UNSPECIFIED, "Clause contains mixed priority signals ('required' and 'preferred')."

    if has_ambiguous:
        return PRIORITY_UNSPECIFIED, "Phased with passive familiarity rather than explicit mandatory constraint."

    # Infer from section header if available
    if section_header:
        hdr = section_header.lower()
        if "preferred" in hdr or "nice to have" in hdr or "bonus" in hdr:
            return PRIORITY_PREFERRED, None
        if "requirement" in hdr or "must" in hdr or "qualification" in hdr:
            return PRIORITY_MANDATORY, None

    return PRIORITY_UNSPECIFIED, "No explicit priority modifier ('required' or 'preferred') provided; marked unverified."


def classify_clause_type(clause: str, has_identified_skills: bool) -> str:
    """
    Categorizes the requirement into one of the 5 canonical types.
    """
    # 1. Location check
    if LOCATION_REGEX.search(clause) and not has_identified_skills:
        return TYPE_LOCATION
    
    # 2. Experience duration check (e.g. "3 years of ...")
    if EXPERIENCE_DURATION_REGEX.search(clause):
        return TYPE_EXPERIENCE

    # 3. Qualification / Degree check
    if QUALIFICATION_DEGREE_REGEX.search(clause) and not has_identified_skills:
        return TYPE_QUALIFICATION

    # 4. If identified known skills are present
    if has_identified_skills:
        # Check if duration is also requested in this skill clause
        if EXPERIENCE_DURATION_REGEX.search(clause):
            return TYPE_EXPERIENCE
        return TYPE_SKILL

    # Check qualification even if skills mentioned
    if QUALIFICATION_DEGREE_REGEX.search(clause):
        return TYPE_QUALIFICATION

    # Fallback checks
    if LOCATION_REGEX.search(clause):
        return TYPE_LOCATION

    return TYPE_OTHER

