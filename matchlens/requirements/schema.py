"""Data structures and schemas for extracted requirements and evidence assessments."""
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
from ..config import (
    PRIORITY_MANDATORY,
    PRIORITY_PREFERRED,
    PRIORITY_UNSPECIFIED,
    TYPE_SKILL,
    STATUS_UNVERIFIED
)


@dataclass
class JobRequirement:
    """Represents a discrete requirement parsed from a Job Description."""
    id: str
    original_text: str
    req_type: str  # Named Skill, Experience, Qualification, Location, Other Condition
    priority: str  # Mandatory, Preferred, Unspecified
    canonical_targets: List[str] = field(default_factory=list) # e.g. ["Python", "Java"]
    is_alternative: bool = False # True for "Python or Java"
    min_years: Optional[float] = None # e.g., 3.0
    degree_level: Optional[str] = None # e.g., "Bachelor's", "Master's"
    degree_must_be_completed: bool = True
    location_target: Optional[str] = None
    is_unknown_skill: bool = False # Flagged if JD explicitly names a tool outside known catalog
    ambiguity_reason: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class EvidenceSnippet:
    """Represents a quoted piece of text from the resume supporting or failing a requirement."""
    source_text: str
    section: Optional[str] = None
    confidence: float = 1.0
    is_coursework_only: bool = False
    is_negated: bool = False
    duration_months: Optional[float] = None


@dataclass
class RequirementAssessment:
    """Assessment of a candidate against a specific JobRequirement."""
    requirement_id: str
    requirement_text: str
    req_type: str
    priority: str
    status: str  # Met, Confirmed Shortfall, Unverified, Not Met, Partially Met
    reason: str
    matched_items: List[str] = field(default_factory=list)
    missing_items: List[str] = field(default_factory=list)
    jd_snippet: str = ""
    resume_evidence: List[str] = field(default_factory=list)
    is_alternative_satisfied: bool = False
    duration_found_years: Optional[float] = None
    shortfall_years: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

