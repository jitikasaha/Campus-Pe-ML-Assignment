"""Core Evidence Assessment Engine implementing strict 3-condition skill matching,
distinctions between unverified and confirmed shortfalls, and alternative requirement resolution."""
import re
from typing import List, Dict, Any, Optional
from ..config import (
    TYPE_SKILL,
    TYPE_EXPERIENCE,
    TYPE_QUALIFICATION,
    TYPE_LOCATION,
    TYPE_OTHER,
    PRIORITY_MANDATORY,
    PRIORITY_PREFERRED,
    PRIORITY_UNSPECIFIED,
    STATUS_MET,
    STATUS_CONFIRMED_SHORTFALL,
    STATUS_UNVERIFIED,
    STATUS_NOT_MET,
    STATUS_PARTIALLY_MET
)
from ..requirements.schema import JobRequirement, RequirementAssessment, EvidenceSnippet
from ..taxonomy.skills_vocab import SKILL_CATALOG_BY_NAME, find_skills_in_text, is_blacklisted_term
from ..taxonomy.skill_hierarchy import resolve_subsumed_evidence, get_subsumed_children
from .matcher import extract_skill_evidence
from .experience import extract_skill_durations, extract_overall_experience_years
from .qualifications import extract_qualifications


class EvidenceAssessmentResult:
    def __init__(
        self,
        matched_skills: List[Dict[str, Any]],
        missing_mandatory_requirements: List[Dict[str, Any]],
        experience_assessment: Dict[str, Any],
        qualification_assessment: Dict[str, Any],
        individual_assessments: List[RequirementAssessment]
    ):
        self.matched_skills = matched_skills
        self.missing_mandatory_requirements = missing_mandatory_requirements
        self.experience_assessment = experience_assessment
        self.qualification_assessment = qualification_assessment
        self.individual_assessments = individual_assessments

    def to_dict(self) -> Dict[str, Any]:
        return {
            "matched_skills": self.matched_skills,
            "missing_mandatory_requirements": self.missing_mandatory_requirements,
            "experience_assessment": self.experience_assessment,
            "qualification_assessment": self.qualification_assessment,
            "requirements": [r.to_dict() for r in self.individual_assessments]
        }


def assess_candidate_evidence(
    requirements: List[JobRequirement],
    resume_text: str,
    jd_text: str
) -> EvidenceAssessmentResult:
    """
    Evaluates extracted JD requirements against candidate resume evidence.
    Enforces the three mandatory matched-skill conditions and explicit distinction rules.
    """
    skill_evidence = extract_skill_evidence(resume_text)
    skill_durations = extract_skill_durations(resume_text)
    overall_years, exp_notes = extract_overall_experience_years(resume_text)
    qual_info = extract_qualifications(resume_text)

    individual_assessments: List[RequirementAssessment] = []
    matched_skills_map: Dict[str, Dict[str, Any]] = {}
    missing_mandatory: List[Dict[str, Any]] = []

    for req in requirements:
        req_type = req.req_type
        priority = req.priority
        is_mand = (priority == PRIORITY_MANDATORY)

        # -------------------------------------------------------------
        # 1. NAMED SKILL ASSESSMENTS (Single, Alternatives, Unknown)
        # -------------------------------------------------------------
        if req_type == TYPE_SKILL:
            # Handle Alternatives (e.g., "Python or Java")
            if req.is_alternative:
                alt_met = False
                qualifying_skill = None
                matched_via = None
                evidence_quotes = []

                for target in req.canonical_targets:
                    if target in skill_evidence:
                        # Check affirmative evidence (not negated)
                        valid_snippets = [s for s in skill_evidence[target] if not s.is_negated]
                        if valid_snippets:
                            alt_met = True
                            qualifying_skill = target
                            matched_via = target
                            evidence_quotes.append(f"{target}: \"{valid_snippets[0].source_text}\"")
                            break
                    # Also check subsumed child evidence for each alternative target
                    subsumed = resolve_subsumed_evidence(target, skill_evidence)
                    if subsumed:
                        child_name, child_snip = subsumed
                        alt_met = True
                        qualifying_skill = target
                        matched_via = child_name
                        evidence_quotes.append(f"{target} via {child_name}: \"{child_snip.source_text}\"")
                        break

                if alt_met:
                    status = STATUS_MET
                    via_msg = f" (via {matched_via})" if matched_via and matched_via != qualifying_skill else ""
                    reason = f"Alternative requirement met via verified evidence for {qualifying_skill}{via_msg}."
                    matched = [qualifying_skill]
                    missing = []
                    # Record in matched skills
                    cat = SKILL_CATALOG_BY_NAME.get(qualifying_skill.lower()) or (SKILL_CATALOG_BY_NAME.get(matched_via.lower()) if matched_via else None)
                    category_name = cat.category if cat else "General"
                    matched_skills_map[qualifying_skill] = {
                        "skill": qualifying_skill,
                        "matched_via": matched_via if matched_via else qualifying_skill,
                        "category": category_name,
                        "jd_snippet": req.original_text,
                        "resume_evidence": evidence_quotes[0] if evidence_quotes else ""
                    }
                else:
                    status = STATUS_NOT_MET if is_mand else STATUS_UNVERIFIED
                    reason = f"None of the required alternatives ({', '.join(req.canonical_targets)}) found with affirmative evidence in resume."
                    matched = []
                    missing = req.canonical_targets

                assessment = RequirementAssessment(
                    requirement_id=req.id,
                    requirement_text=req.original_text,
                    req_type=TYPE_SKILL,
                    priority=priority,
                    status=status,
                    reason=reason,
                    matched_items=matched,
                    missing_items=missing,
                    jd_snippet=req.original_text,
                    resume_evidence=evidence_quotes,
                    is_alternative_satisfied=alt_met
                )
                individual_assessments.append(assessment)
                if is_mand and status in [STATUS_NOT_MET, STATUS_CONFIRMED_SHORTFALL]:
                    missing_mandatory.append(assessment.to_dict())
                continue

            # Handle Unknown tool named in JD
            if req.is_unknown_skill:
                unknown_target = req.canonical_targets[0] if req.canonical_targets else ""
                # Check if resume happens to have this exact unknown term
                found_in_resume = False
                res_quote = ""
                for s in resume_text.splitlines():
                    if unknown_target.lower() in s.lower() and not is_blacklisted_term(unknown_target):
                        found_in_resume = True
                        res_quote = s.strip()
                        break

                if found_in_resume:
                    status = STATUS_MET
                    reason = f"Explicit tool '{unknown_target}' requested in JD affirmed by resume evidence."
                    matched_skills_map[unknown_target] = {
                        "skill": unknown_target,
                        "category": "External / Uncataloged Tool",
                        "jd_snippet": req.original_text,
                        "resume_evidence": res_quote
                    }
                    assessment = RequirementAssessment(
                        requirement_id=req.id,
                        requirement_text=req.original_text,
                        req_type=TYPE_SKILL,
                        priority=priority,
                        status=status,
                        reason=reason,
                        matched_items=[unknown_target],
                        jd_snippet=req.original_text,
                        resume_evidence=[res_quote]
                    )
                else:
                    status = STATUS_UNVERIFIED
                    reason = f"Named tool '{unknown_target}' is outside verified catalog and absent from resume; surfaced as unverified requirement."
                    assessment = RequirementAssessment(
                        requirement_id=req.id,
                        requirement_text=req.original_text,
                        req_type=TYPE_SKILL,
                        priority=priority,
                        status=status,
                        reason=reason,
                        missing_items=[unknown_target],
                        jd_snippet=req.original_text,
                        resume_evidence=[]
                    )

                individual_assessments.append(assessment)
                if is_mand and status in [STATUS_NOT_MET, STATUS_CONFIRMED_SHORTFALL]:
                    missing_mandatory.append(assessment.to_dict())
                continue

            # Standard Single Skill requirement
            target_skill = req.canonical_targets[0] if req.canonical_targets else ""
            if not target_skill or is_blacklisted_term(target_skill):
                continue

            evidence_list = skill_evidence.get(target_skill, [])
            valid_snippets = [s for s in evidence_list if not s.is_negated]
            negated_snippets = [s for s in evidence_list if s.is_negated]

            # Check if professional experience was requested
            req_asks_professional = bool("professional" in req.original_text.lower() or "industry" in req.original_text.lower() or "commercial" in req.original_text.lower())

            # Check for subsumed child match if direct evidence is absent
            subsumed_match = None
            if not valid_snippets and not negated_snippets:
                subsumed_match = resolve_subsumed_evidence(target_skill, skill_evidence)

            if negated_snippets and not valid_snippets:
                # E.g. Case E: "No professional AWS experience. Completed an introductory AWS course."
                coursework_snippets = [s for s in evidence_list if s.is_coursework_only]
                status = STATUS_NOT_MET
                reason = f"Resume explicitly states no professional experience for {target_skill}."
                quotes = [s.source_text for s in negated_snippets]
                if coursework_snippets:
                    reason += f" Found academic/introductory coursework: \"{coursework_snippets[0].source_text}\", which cannot substitute for requested professional requirement."
                    quotes.append(coursework_snippets[0].source_text)

                assessment = RequirementAssessment(
                    requirement_id=req.id,
                    requirement_text=req.original_text,
                    req_type=TYPE_SKILL,
                    priority=priority,
                    status=status,
                    reason=reason,
                    missing_items=[target_skill],
                    jd_snippet=req.original_text,
                    resume_evidence=quotes
                )
            elif valid_snippets or subsumed_match:
                if subsumed_match:
                    matched_child, child_snip = subsumed_match
                    active_snip = child_snip
                    is_subsumed = True
                else:
                    matched_child = target_skill
                    active_snip = valid_snippets[0]
                    is_subsumed = False

                if req_asks_professional and active_snip.is_coursework_only:
                    status = STATUS_CONFIRMED_SHORTFALL if is_mand else STATUS_PARTIALLY_MET
                    reason = f"Candidate documents only coursework/academic exposure to {matched_child}; professional industry experience was requested."
                    quotes = [active_snip.source_text]
                    assessment = RequirementAssessment(
                        requirement_id=req.id,
                        requirement_text=req.original_text,
                        req_type=TYPE_SKILL,
                        priority=priority,
                        status=status,
                        reason=reason,
                        missing_items=[target_skill],
                        jd_snippet=req.original_text,
                        resume_evidence=quotes
                    )
                else:
                    # Valid affirmative match satisfying all 3 conditions!
                    status = STATUS_MET
                    if is_subsumed:
                        reason = f"Affirmative evidence found for {target_skill} via concrete implementation {matched_child} in resume."
                        quotes = [f"{matched_child}: {active_snip.source_text}"]
                    else:
                        reason = f"Affirmative evidence found for {target_skill} in resume."
                        quotes = [active_snip.source_text]

                    cat = SKILL_CATALOG_BY_NAME.get(target_skill.lower()) or SKILL_CATALOG_BY_NAME.get(matched_child.lower())
                    category_name = cat.category if cat else "Technical Skill"

                    matched_skills_map[target_skill] = {
                        "skill": target_skill,
                        "matched_via": matched_child,
                        "category": category_name,
                        "jd_snippet": req.original_text,
                        "resume_evidence": active_snip.source_text
                    }

                    assessment = RequirementAssessment(
                        requirement_id=req.id,
                        requirement_text=req.original_text,
                        req_type=TYPE_SKILL,
                        priority=priority,
                        status=status,
                        reason=reason,
                        matched_items=[target_skill],
                        jd_snippet=req.original_text,
                        resume_evidence=quotes
                    )
            else:
                # Skill not present in resume
                status = STATUS_NOT_MET if is_mand else STATUS_UNVERIFIED
                reason = f"No mention or affirmative evidence of {target_skill} found in resume."
                assessment = RequirementAssessment(
                    requirement_id=req.id,
                    requirement_text=req.original_text,
                    req_type=TYPE_SKILL,
                    priority=priority,
                    status=status,
                    reason=reason,
                    missing_items=[target_skill],
                    jd_snippet=req.original_text,
                    resume_evidence=[]
                )

            individual_assessments.append(assessment)
            if is_mand and status in [STATUS_NOT_MET, STATUS_CONFIRMED_SHORTFALL]:
                missing_mandatory.append(assessment.to_dict())

        # -------------------------------------------------------------
        # 2. EXPERIENCE DURATION ASSESSMENTS
        # -------------------------------------------------------------
        elif req_type == TYPE_EXPERIENCE:
            req_skill = req.canonical_targets[0] if req.canonical_targets else None
            req_years = req.min_years or 0.0

            if req_skill:
                # Specific skill duration requested (e.g. 3 years of SQL)
                valid_snippets = [s for s in skill_evidence.get(req_skill, []) if not s.is_negated]
                has_skill_mention = len(valid_snippets) > 0
                found_duration = skill_durations.get(req_skill)

                subsumed_child = None
                if not has_skill_mention:
                    subsumed_res = resolve_subsumed_evidence(req_skill, skill_evidence)
                    if subsumed_res:
                        subsumed_child, subsumed_snip = subsumed_res
                        has_skill_mention = True
                        valid_snippets = [subsumed_snip]

                if found_duration is None:
                    # Check child skills for duration
                    children = get_subsumed_children(req_skill)
                    best_child_dur = None
                    best_child_name = None
                    for ch in children:
                        ch_dur = skill_durations.get(ch)
                        if ch_dur is not None:
                            if best_child_dur is None or ch_dur > best_child_dur:
                                best_child_dur = ch_dur
                                best_child_name = ch
                    if best_child_dur is not None:
                        found_duration = best_child_dur
                        subsumed_child = best_child_name

                if has_skill_mention:
                    # Satisfies 3-condition skill matching: named skill requested, affirmative evidence found, quoted snippets
                    cat = SKILL_CATALOG_BY_NAME.get(req_skill.lower()) or (SKILL_CATALOG_BY_NAME.get(subsumed_child.lower()) if subsumed_child else None)
                    category_name = cat.category if cat else "Technical Skill"
                    matched_skills_map[req_skill] = {
                        "skill": req_skill,
                        "matched_via": subsumed_child if subsumed_child else req_skill,
                        "category": category_name,
                        "jd_snippet": req.original_text,
                        "resume_evidence": valid_snippets[0].source_text
                    }

                via_suffix = f" (via {subsumed_child})" if subsumed_child else ""

                if found_duration is not None:
                    if found_duration >= req_years:
                        status = STATUS_MET
                        reason = f"Resume documents {found_duration:.1f} years of {req_skill}{via_suffix} experience, meeting required {req_years:.1f} years."
                        shortfall = None
                    else:
                        status = STATUS_CONFIRMED_SHORTFALL
                        shortfall = round(req_years - found_duration, 1)
                        reason = f"Resume explicitly states {found_duration:.1f} years of {req_skill}{via_suffix} experience, confirming a {shortfall:.1f}-year shortfall against {req_years:.1f} years required."
                    evidence = [s.source_text for s in valid_snippets]
                elif has_skill_mention:
                    # Skill is mentioned, but NO usable duration was stated!
                    status = STATUS_UNVERIFIED
                    reason = f"Resume documents {req_skill}{via_suffix} experience but supplies no usable duration; required {req_years:.1f} years cannot be verified."
                    shortfall = None
                    evidence = [s.source_text for s in valid_snippets]
                else:
                    # Skill not mentioned at all
                    status = STATUS_NOT_MET
                    reason = f"No evidence of {req_skill} found in resume; {req_years:.1f} years required."
                    shortfall = req_years
                    evidence = []

                assessment = RequirementAssessment(
                    requirement_id=req.id,
                    requirement_text=req.original_text,
                    req_type=TYPE_EXPERIENCE,
                    priority=priority,
                    status=status,
                    reason=reason,
                    matched_items=[req_skill] if status == STATUS_MET else [],
                    missing_items=[req_skill] if status != STATUS_MET else [],
                    jd_snippet=req.original_text,
                    resume_evidence=evidence,
                    duration_found_years=found_duration,
                    shortfall_years=shortfall
                )
            else:
                # General overall experience requested (e.g. 4 years of experience)
                if overall_years is not None:
                    if overall_years >= req_years:
                        status = STATUS_MET
                        reason = f"Candidate documents ~{overall_years:.1f} years of overall experience, meeting required {req_years:.1f} years."
                        shortfall = None
                    else:
                        status = STATUS_CONFIRMED_SHORTFALL
                        shortfall = round(req_years - overall_years, 1)
                        reason = f"Candidate documents ~{overall_years:.1f} years of overall experience, leaving a {shortfall:.1f}-year shortfall against {req_years:.1f} years."
                    evidence = exp_notes
                else:
                    status = STATUS_UNVERIFIED
                    reason = f"Resume provides no clear overall employment timeline; required {req_years:.1f} years cannot be verified."
                    shortfall = None
                    evidence = []

                assessment = RequirementAssessment(
                    requirement_id=req.id,
                    requirement_text=req.original_text,
                    req_type=TYPE_EXPERIENCE,
                    priority=priority,
                    status=status,
                    reason=reason,
                    jd_snippet=req.original_text,
                    resume_evidence=evidence,
                    duration_found_years=overall_years,
                    shortfall_years=shortfall
                )

            individual_assessments.append(assessment)
            if is_mand and status in [STATUS_NOT_MET, STATUS_CONFIRMED_SHORTFALL]:
                missing_mandatory.append(assessment.to_dict())

        # -------------------------------------------------------------
        # 3. QUALIFICATION ASSESSMENTS
        # -------------------------------------------------------------
        elif req_type == TYPE_QUALIFICATION:
            target_degree = req.degree_level or "Bachelor's"
            must_be_completed = req.degree_must_be_completed
            highest_degree = qual_info.get("highest_degree")
            is_in_progress = qual_info.get("is_in_progress", False)
            degrees = qual_info.get("degrees", [])

            matching_degree = next((d for d in degrees if d["degree"] == target_degree), None)

            if matching_degree:
                if must_be_completed and matching_degree["is_in_progress"]:
                    status = STATUS_CONFIRMED_SHORTFALL
                    reason = f"Degree is currently in progress ('{matching_degree['snippet']}'); JD specifies completed {target_degree} degree."
                else:
                    status = STATUS_MET
                    reason = f"Degree verified ({matching_degree['degree']}): '{matching_degree['snippet']}'."
                evidence = [matching_degree["snippet"]]
            elif highest_degree:
                # Check degree hierarchy: PhD > Master's > Bachelor's
                hierarchy = {"Bachelor's": 1, "Master's": 2, "PhD": 3}
                cand_rank = hierarchy.get(highest_degree, 1)
                req_rank = hierarchy.get(target_degree, 1)

                if cand_rank >= req_rank:
                    if must_be_completed and is_in_progress:
                        status = STATUS_CONFIRMED_SHORTFALL
                        reason = f"Candidate degree ({highest_degree}) is currently in progress; JD specifies completed {target_degree} degree."
                    else:
                        status = STATUS_MET
                        reason = f"Candidate holds higher/equivalent degree ({highest_degree}) satisfying {target_degree} requirement."
                    evidence = [d["snippet"] for d in degrees]
                else:
                    status = STATUS_CONFIRMED_SHORTFALL
                    reason = f"Highest degree found is {highest_degree}, which does not meet required {target_degree}."
                    evidence = [d["snippet"] for d in degrees]
            else:
                status = STATUS_UNVERIFIED
                reason = f"No formal degree or graduation record identified in resume."
                evidence = []

            assessment = RequirementAssessment(
                requirement_id=req.id,
                requirement_text=req.original_text,
                req_type=TYPE_QUALIFICATION,
                priority=priority,
                status=status,
                reason=reason,
                jd_snippet=req.original_text,
                resume_evidence=evidence
            )
            individual_assessments.append(assessment)
            if is_mand and status in [STATUS_NOT_MET, STATUS_CONFIRMED_SHORTFALL]:
                missing_mandatory.append(assessment.to_dict())

        # -------------------------------------------------------------
        # 4. LOCATION ASSESSMENTS
        # -------------------------------------------------------------
        elif req_type == TYPE_LOCATION:
            target_loc = req.location_target
            if target_loc:
                loc_found = bool(re.search(rf'\b{target_loc}\b', resume_text, re.IGNORECASE))
                if loc_found:
                    status = STATUS_MET
                    reason = f"Candidate documents matching location: {target_loc}."
                    # Find snippet
                    quote = ""
                    for line in resume_text.splitlines():
                        if re.search(rf'\b{target_loc}\b', line, re.IGNORECASE):
                            quote = line.strip()
                            break
                    evidence = [quote] if quote else []
                else:
                    status = STATUS_UNVERIFIED
                    reason = f"Resume does not explicitly confirm residence in {target_loc}."
                    evidence = []
            else:
                status = STATUS_UNVERIFIED
                reason = "Location requirement wording is open/unspecified."
                evidence = []

            assessment = RequirementAssessment(
                requirement_id=req.id,
                requirement_text=req.original_text,
                req_type=TYPE_LOCATION,
                priority=priority,
                status=status,
                reason=reason,
                jd_snippet=req.original_text,
                resume_evidence=evidence
            )
            individual_assessments.append(assessment)

        # -------------------------------------------------------------
        # 5. OTHER CONDITIONS
        # -------------------------------------------------------------
        else:
            assessment = RequirementAssessment(
                requirement_id=req.id,
                requirement_text=req.original_text,
                req_type=TYPE_OTHER,
                priority=priority,
                status=STATUS_UNVERIFIED,
                reason="General work condition or qualitative requirement evaluated qualitatively.",
                jd_snippet=req.original_text,
                resume_evidence=[]
            )
            individual_assessments.append(assessment)

    # Convert matched skills map to sorted list
    matched_skills = sorted(list(matched_skills_map.values()), key=lambda x: x["skill"])

    exp_summary = {
        "overall_years": overall_years,
        "skill_durations": skill_durations,
        "notes": exp_notes
    }

    qual_summary = {
        "highest_degree": qual_info.get("highest_degree"),
        "is_in_progress": qual_info.get("is_in_progress", False),
        "degrees": qual_info.get("degrees", [])
    }

    return EvidenceAssessmentResult(
        matched_skills=matched_skills,
        missing_mandatory_requirements=missing_mandatory,
        experience_assessment=exp_summary,
        qualification_assessment=qual_summary,
        individual_assessments=individual_assessments
    )
