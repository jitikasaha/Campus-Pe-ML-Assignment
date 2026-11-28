"""Evidence extraction and boundary/context-aware skill matcher."""
import re
from typing import Dict, List, Optional, Tuple
from ..taxonomy.skills_vocab import (
    find_skills_in_text,
    SKILL_CATALOG_BY_NAME,
    is_blacklisted_term
)
from ..requirements.schema import EvidenceSnippet
from ..parsing.text_cleaner import split_into_clauses_and_sentences

# Negation patterns
NEGATION_REGEX = re.compile(
    r'\b(?:no|not|neither|nor|never|without|lack|haven\'t|hasn\'t|hadn\'t|limited|minimal|zero)\s+(?:commercial|professional|industry|production|work|hands-on)?\s*(?:experience\s+with|exposure\s+to|knowledge\s+of)?\b',
    re.IGNORECASE
)

# Academic / Coursework patterns
COURSEWORK_REGEX = re.compile(
    r'\b(?:course(?:work)?|class|curriculum|academic|university|college|student|bootcamp|tutorial|certification|certificate|introductory|training|learning)\b',
    re.IGNORECASE
)

# Professional affirmation patterns
PROFESSIONAL_REGEX = re.compile(
    r'\b(?:production|commercial|client|deployed|shipped|maintained|engineered|built|led|developed|designed|architected|implemented)\b',
    re.IGNORECASE
)


def extract_skill_evidence(resume_text: str) -> Dict[str, List[EvidenceSnippet]]:
    """
    Extracts affirmative evidence for skills from resume text.
    For each matched skill, evaluates:
    - Exact context sentence
    - Negation presence (e.g. "No professional AWS experience")
    - Coursework vs professional distinction
    """
    if not resume_text:
        return {}

    sentences = split_into_clauses_and_sentences(resume_text)
    evidence_by_skill: Dict[str, List[EvidenceSnippet]] = {}

    for sentence in sentences:
        skills_found = find_skills_in_text(sentence)
        for canon_name, matched_term, start_idx, end_idx in skills_found:
            # Check for non-skill blacklist
            if is_blacklisted_term(matched_term) or is_blacklisted_term(canon_name):
                continue

            # Context window around the match
            prefix = sentence[:start_idx].strip()
            suffix = sentence[end_idx:].strip()
            context_window = sentence

            # Check for negation
            # Look at 40 chars before the skill
            pre_window = sentence[max(0, start_idx - 50):start_idx]
            is_negated = bool(NEGATION_REGEX.search(pre_window))
            
            # Check for coursework vs professional
            is_coursework = bool(COURSEWORK_REGEX.search(sentence))
            is_prof = bool(PROFESSIONAL_REGEX.search(sentence))
            if is_prof:
                is_coursework = False

            snippet = EvidenceSnippet(
                source_text=sentence.strip(),
                is_negated=is_negated,
                is_coursework_only=is_coursework and not is_prof,
                confidence=0.5 if is_negated else (0.8 if is_coursework else 1.0)
            )

            if canon_name not in evidence_by_skill:
                evidence_by_skill[canon_name] = []
            evidence_by_skill[canon_name].append(snippet)

    return evidence_by_skill

