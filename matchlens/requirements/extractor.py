"""Parser that extracts structured requirements from Job Descriptions."""
import re
from typing import List, Optional, Tuple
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
from ..parsing.text_cleaner import split_into_clauses_and_sentences, normalize_text
from ..taxonomy.skills_vocab import find_skills_in_text, SKILL_CATALOG_BY_NAME, is_blacklisted_term
from .schema import JobRequirement
from .clause_classifier import (
    classify_clause_priority,
    classify_clause_type,
    EXPERIENCE_DURATION_REGEX,
    LOCATION_REGEX,
    QUALIFICATION_DEGREE_REGEX
)

WORD_TO_NUM = {
    "one": 1.0, "two": 2.0, "three": 3.0, "four": 4.0, "five": 5.0,
    "six": 6.0, "seven": 7.0, "eight": 8.0, "nine": 9.0, "ten": 10.0
}


def parse_duration_years(text: str) -> Optional[float]:
    """Extracts duration in years from text (e.g., '3 years', '18 months')."""
    # Check for months first
    m_month = re.search(r'(\d+(?:\.\d+)?)\s*(?:months?|mos?)\b', text, re.IGNORECASE)
    if m_month:
        months = float(m_month.group(1))
        return round(months / 12.0, 2)

    # Check for digit years
    m_yr = re.search(r'(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\b', text, re.IGNORECASE)
    if m_yr:
        return float(m_yr.group(1))

    # Check for word numbers
    m_word = re.search(r'\b(one|two|three|four|five|six|seven|eight|nine|ten)\s*\+?\s*(?:years?|yrs?)\b', text, re.IGNORECASE)
    if m_word:
        return WORD_TO_NUM.get(m_word.group(1).lower())

    return None


def extract_location_target(clause: str) -> Optional[str]:
    """Extracts city or work arrangement target from location clause."""
    cities = ["Bengaluru", "Bangalore", "Mumbai", "Delhi", "Hyderabad", "Pune", "Chennai", "Gurugram", "Noida", "Remote", "Hybrid", "Onsite"]
    for c in cities:
        if re.search(rf'\b{c}\b', clause, re.IGNORECASE):
            return "Bengaluru" if c.lower() in ["bengaluru", "bangalore"] else c
    return None


def extract_qualification_level(clause: str) -> Optional[str]:
    """Extracts degree level from qualification clause."""
    lower = clause.lower()
    if any(k in lower for k in ["phd", "ph.d", "doctorate"]):
        return "PhD"
    if any(k in lower for k in ["master", "m.tech", "m.s", "mtech", "ms"]):
        return "Master's"
    if any(k in lower for k in ["bachelor", "b.tech", "b.e", "btech", "be", "bs", "degree", "graduate"]):
        return "Bachelor's"
    return "Degree"


def check_for_skill_alternatives(clause: str, skills_in_clause: List[Tuple[str, str, int, int]]) -> Optional[List[str]]:
    """
    Checks if skills are joined by 'or', signifying mutually exclusive or alternate options.
    E.g. 'Python or Java', 'AWS or GCP or Azure'
    """
    if len(skills_in_clause) < 2:
        return None

    # Check if ' or ' sits between the skills
    or_pattern = re.search(r'\bor\b', clause, re.IGNORECASE)
    if or_pattern:
        return [s[0] for s in skills_in_clause]
    return None


def extract_unknown_tool_clauses(clause: str) -> Optional[str]:
    """
    Identifies if a clause asks for a specific named tool/technology outside the known vocabulary.
    E.g., 'Hands-on experience with ToolX is required' -> 'ToolX'
    """
    m = re.search(r'(?:experience\s+with|proficiency\s+in|knowledge\s+of|skilled\s+in|using|familiarity\s+with)\s+([A-Za-z0-9_.-]+)', clause, re.IGNORECASE)
    if m:
        candidate_tool = m.group(1).strip()
        if not is_blacklisted_term(candidate_tool) and candidate_tool.lower() not in SKILL_CATALOG_BY_NAME:
            return candidate_tool
    return None


# Regex Patterns for Filtering Non-Requirements (Headers, Fluff, Routine Duties)
SECTION_HEADER_REGEX = re.compile(
    r'^(?:'
    r'role(?:\s*:\s*.+|\s+overview|\s+title|\s+summary)?|'
    r'job(?:\s+overview|\s+title|\s+summary|\s+description|\s+type)?|'
    r'position(?:\s*:\s*.+|\s+title|\s+overview)?|'
    r'employment\s+type(?:\s*:\s*.+)?|work\s+schedule|'
    r'about(?:\s+the\s+role|\s+the\s+job|\s+the\s+company|\s+us|\s+our\s+team)?|'
    r'who\s+we\s+are|company\s+overview|'
    r'key\s+responsibilities|responsibilities(?:\s+and\s+duties)?|what\s+you(?:\'ll|\s+will)\s+do|duties|'
    r'qualifications(?:\s+and\s+skills)?|skills(?:\s+and\s+qualifications)?|requirements|basic\s+qualifications|preferred\s+qualifications|'
    r'what\s+we(?:\'re|\s+are)\s+looking\s+for|what\s+you\s+need|nice\s+to\s+have|'
    r'benefits|perks|compensation|how\s+to\s+apply|equal\s+opportunity\s+employer'
    r')\s*[:\-\—]?\s*$',
    re.IGNORECASE
)

NARRATIVE_FLUFF_REGEX = re.compile(
    r'^(?:'
    r'we(?:\s+are|\'re)\s+(?:looking|seeking|hiring|excited\s+to\s+welcome)|'
    r'as\s+a\s+.+,\s+you\s+will|'
    r'in\s+this\s+role,\s+you\s+will|'
    r'you\s+will\s+(?:learn|collaborate|work\s+closely|assist|help|be\s+part\s+of|join)|'
    r'our\s+team\s+is|'
    r'join\s+our\s+team'
    r')\b',
    re.IGNORECASE
)

EXPLICIT_CONDITION_REGEX = re.compile(
    r'\b(?:must\s+be\s+willing\s+to|security\s+clearance|work\s+authorization|authorized\s+to\s+work|relocate|relocation|night\s+shifts?|background\s+check)\b',
    re.IGNORECASE
)


def is_non_evaluable_clause(clause: str, has_skills: bool, req_type: str) -> bool:
    """
    Identifies if a clause is structural metadata, corporate narrative fluff,
    or routine workplace duty that should NOT be evaluated as a candidate requirement.
    """
    clean_clause = clause.strip()
    
    # 1. Skip if it is a section header or administrative metadata
    if SECTION_HEADER_REGEX.match(clean_clause):
        return True

    # 2. Skip if it ends with colon and has no skills/degree
    if clean_clause.endswith(":") and not has_skills and req_type not in [TYPE_EXPERIENCE, TYPE_QUALIFICATION]:
        return True

    # 3. Skip "You will learn..." - onboarding activities to be learned on the job, not candidate requirements
    if re.search(r'^\s*you\s+will\s+learn\b', clean_clause, re.IGNORECASE):
        return True

    # 4. Skip introductory narrative marketing unless an explicit requirement keyword is present
    has_req_keyword = bool(re.search(r'\b(?:required|must|proficiency|proficient|experience|skilled|knowledge\s+of|familiarity|degree|bachelor|master|phd|years?|months?)\b', clean_clause, re.IGNORECASE))
    if NARRATIVE_FLUFF_REGEX.match(clean_clause) and not has_req_keyword:
        return True

    return False


def extract_requirements_from_jd(jd_text: str) -> List[JobRequirement]:
    """
    Parses a Job Description into a list of structured JobRequirements,
    preserving original clause wording and classifying type and priority.
    """
    if not jd_text or not jd_text.strip():
        return []

    norm_text = normalize_text(jd_text)
    raw_clauses = split_into_clauses_and_sentences(norm_text)
    requirements: List[JobRequirement] = []
    seen_targets = set()

    for idx, clause in enumerate(raw_clauses):
        if len(clause) < 5:
            continue

        # 1. Identify skills mentioned in clause
        skills_in_clause = find_skills_in_text(clause)
        has_skills = len(skills_in_clause) > 0

        # 2. Classify priority & type
        priority, ambiguity_note = classify_clause_priority(clause)
        req_type = classify_clause_type(clause, has_skills)

        # 3. Filter out structural headers, corporate fluff, or non-evaluable metadata
        if is_non_evaluable_clause(clause, has_skills, req_type):
            continue

        # 4. Check for alternatives like 'Python or Java'
        alt_skills = check_for_skill_alternatives(clause, skills_in_clause)
        if alt_skills:
            req_id = f"req_{idx+1}_alt_skills"
            requirements.append(JobRequirement(
                id=req_id,
                original_text=clause,
                req_type=TYPE_SKILL,
                priority=priority,
                canonical_targets=alt_skills,
                is_alternative=True,
                ambiguity_reason=ambiguity_note
            ))
            for s in alt_skills:
                seen_targets.add(s)
            continue

        # 5. Handle Experience requirements with duration
        if req_type == TYPE_EXPERIENCE:
            years = parse_duration_years(clause)
            skill_targets = [s[0] for s in skills_in_clause]
            req_id = f"req_{idx+1}_exp"
            requirements.append(JobRequirement(
                id=req_id,
                original_text=clause,
                req_type=TYPE_EXPERIENCE,
                priority=priority,
                canonical_targets=skill_targets,
                min_years=years,
                ambiguity_reason=ambiguity_note
            ))
            for s in skill_targets:
                seen_targets.add(s)
            continue

        # 6. Handle Qualification requirements
        if req_type == TYPE_QUALIFICATION:
            degree = extract_qualification_level(clause)
            must_be_completed = not bool(re.search(r'\b(?:in\s+progress|pursuing|enrolled|final\s+year)\b', clause, re.IGNORECASE))
            req_id = f"req_{idx+1}_qual"
            requirements.append(JobRequirement(
                id=req_id,
                original_text=clause,
                req_type=TYPE_QUALIFICATION,
                priority=priority,
                degree_level=degree,
                degree_must_be_completed=must_be_completed,
                ambiguity_reason=ambiguity_note
            ))
            continue

        # 7. Handle Location requirements
        if req_type == TYPE_LOCATION:
            loc = extract_location_target(clause)
            req_id = f"req_{idx+1}_loc"
            requirements.append(JobRequirement(
                id=req_id,
                original_text=clause,
                req_type=TYPE_LOCATION,
                priority=priority,
                location_target=loc,
                ambiguity_reason=ambiguity_note
            ))
            continue

        # 8. Handle Individual Named Skills
        if has_skills:
            for s_name, matched_word, _, _ in skills_in_clause:
                # Avoid duplicate skill requirements if already extracted in this exact clause
                target_key = (s_name, priority)
                req_id = f"req_{idx+1}_{s_name.lower().replace('#', 'sharp').replace('+', 'p')}"
                requirements.append(JobRequirement(
                    id=req_id,
                    original_text=clause,
                    req_type=TYPE_SKILL,
                    priority=priority,
                    canonical_targets=[s_name],
                    is_alternative=False,
                    ambiguity_reason=ambiguity_note
                ))
                seen_targets.add(s_name)
            continue

        # 9. Check for explicit unknown tool
        unknown_tool = extract_unknown_tool_clauses(clause)
        if unknown_tool:
            req_id = f"req_{idx+1}_unknown_{unknown_tool.lower()}"
            requirements.append(JobRequirement(
                id=req_id,
                original_text=clause,
                req_type=TYPE_SKILL,
                priority=priority,
                canonical_targets=[unknown_tool],
                is_unknown_skill=True,
                ambiguity_reason="Explicit tool named in JD but outside verified catalog. Surfaced as unverified requirement."
            ))
            continue

        # 10. Only create Other Condition if it represents an explicit mandatory constraint or actionable condition
        is_explicit_condition = bool(EXPLICIT_CONDITION_REGEX.search(clause))
        is_mandatory_other = (priority == PRIORITY_MANDATORY and len(clause.split()) >= 3)
        if is_explicit_condition or is_mandatory_other:
            req_id = f"req_{idx+1}_other"
            requirements.append(JobRequirement(
                id=req_id,
                original_text=clause,
                req_type=TYPE_OTHER,
                priority=priority,
                ambiguity_reason=ambiguity_note
            ))

    return requirements
