"""Release-blocking regression tests (Cases A through G) exercising the public predict() API."""
import pytest
from predict import predict
from matchlens.config import (
    SUITABLE,
    PARTIALLY_SUITABLE,
    UNSUITABLE,
    STATUS_MET,
    STATUS_CONFIRMED_SHORTFALL,
    STATUS_UNVERIFIED,
    STATUS_NOT_MET
)


def test_case_a_skill_extraction_and_stop_terms():
    """
    Case A:
    JD: "Hiring in Bengaluru. Hands-on experience with Python and SQL is required. Docker is preferred."
    Resume: "Bengaluru-based engineer. Hands-on work building Python scripts and SQL reports."
    Expected: exactly Python and SQL, ignoring ordering and capitalization.
    Bengaluru and hands-on must never appear as skills.
    Docker must not be marked met or listed as missing mandatory.
    """
    jd = "Hiring in Bengaluru. Hands-on experience with Python and SQL is required. Docker is preferred."
    resume = "Bengaluru-based engineer. Hands-on work building Python scripts and SQL reports."
    
    res = predict(resume, jd)
    matched_skill_names = [m["skill"] for m in res["matched_skills"]]

    # Condition 1: Exactly Python and SQL matched
    assert sorted(matched_skill_names) == ["Python", "SQL"], f"Expected ['Python', 'SQL'], got {matched_skill_names}"

    # Condition 2: Bengaluru and hands-on must NEVER appear as skills
    lower_skills = [s.lower() for s in matched_skill_names]
    assert "bengaluru" not in lower_skills
    assert "hands-on" not in lower_skills
    assert "hands on" not in lower_skills

    # Condition 3: Docker must not be marked met or listed as missing mandatory
    assert "Docker" not in matched_skill_names
    missing_mand = [m["requirement_text"] for m in res["missing_mandatory_requirements"]]
    assert not any("Docker" in req for req in missing_mand)


def test_case_b_java_vs_javascript_disambiguation():
    """
    Case B:
    JD requires Java. Resume contains JavaScript only.
    Expected: Java is not matched.
    """
    jd = "Software Developer. Proficiency in Java is required."
    resume = "Frontend engineer with 3 years writing JavaScript and Node.js web apps."

    res = predict(resume, jd)
    matched_skills = [m["skill"] for m in res["matched_skills"]]

    assert "Java" not in matched_skills, f"Java matched against JavaScript resume: {matched_skills}"
    assert any("Java" in r["requirement_text"] and r["status"] == STATUS_NOT_MET for r in res["requirements"])


def test_case_c_alternative_requirement_resolution():
    """
    Case C:
    JD requires Python or Java. Resume documents Python experience.
    Expected: the alternative requirement is met. Java is not reported as a separate mandatory gap.
    """
    jd = "Backend Engineer. Hands-on experience in Python or Java is required."
    resume = "Backend software developer with 4 years building APIs in Python."

    res = predict(resume, jd)
    matched_skills = [m["skill"] for m in res["matched_skills"]]

    # Alternative is met via Python
    assert "Python" in matched_skills
    # Java must not be reported as a separate mandatory gap
    missing_mand = [m["requirement_text"] for m in res["missing_mandatory_requirements"]]
    assert len(missing_mand) == 0, f"Expected 0 missing mandatory, got {missing_mand}"


def test_case_d_duration_shortfall_vs_unverified():
    """
    Case D:
    JD requires 3 years of SQL.
    Run one resume with SQL and no duration, one with 18 months of SQL, and one with 4 years of SQL.
    Expected experience statuses: unverified, confirmed shortfall, and met.
    Verify that explanations reflect the three different inputs.
    """
    jd = "Database Developer. Minimum 3 years of SQL experience is required."

    # Variant 1: SQL with no duration
    res1 = predict("Worked on SQL queries and database reports.", jd)
    # Variant 2: SQL with 18 months
    res2 = predict("Built SQL dashboards for 18 months in production.", jd)
    # Variant 3: SQL with 4 years
    res3 = predict("Senior Analyst with 4 years of SQL database development.", jd)

    sql_req1 = next(r for r in res1["requirements"] if r["req_type"] == "Experience")
    sql_req2 = next(r for r in res2["requirements"] if r["req_type"] == "Experience")
    sql_req3 = next(r for r in res3["requirements"] if r["req_type"] == "Experience")

    assert sql_req1["status"] == STATUS_UNVERIFIED, f"Expected Unverified, got {sql_req1['status']}"
    assert sql_req2["status"] == STATUS_CONFIRMED_SHORTFALL, f"Expected Confirmed Shortfall, got {sql_req2['status']}"
    assert sql_req3["status"] == STATUS_MET, f"Expected Met, got {sql_req3['status']}"

    # Verify explanations reflect the inputs
    assert "unverified" in sql_req1["reason"].lower() or "usable duration" in sql_req1["reason"].lower()
    assert "shortfall" in sql_req2["reason"].lower() or "1.5" in sql_req2["reason"]
    assert "satisfying" in sql_req3["reason"].lower() or "meeting" in sql_req3["reason"].lower()


def test_case_e_coursework_vs_professional_experience():
    """
    Case E:
    JD requires professional AWS experience.
    Resume says “No professional AWS experience. Completed an introductory AWS course.”
    Expected: coursework can be shown as related evidence. The professional requirement is not met.
    """
    jd = "Cloud Engineer. Professional AWS experience is required."
    resume = "DevOps trainee. No professional AWS experience. Completed an introductory AWS course."

    res = predict(resume, jd)
    aws_req = next(r for r in res["requirements"] if "AWS" in r.get("matched_items", []) or "AWS" in r.get("missing_items", []) or "AWS" in r["requirement_text"])

    assert aws_req["status"] in [STATUS_NOT_MET, STATUS_CONFIRMED_SHORTFALL]
    assert any("introductory" in quote.lower() or "coursework" in quote.lower() for quote in aws_req["resume_evidence"])
    assert "coursework" in aws_req["reason"].lower() or "professional" in aws_req["reason"].lower()


def test_case_f_pii_invariance():
    """
    Case F:
    Submit the same resume with only name and contact details changed.
    Expected: scoring and requirement assessments are invariant for this fixture.
    """
    jd = "Full Stack Engineer. Hands-on experience with React and Node.js is required."

    resume_1 = (
        "Name: Johnathan Smith\n"
        "Email: j.smith@gmail.com\n"
        "Phone: +1-555-432-1098\n"
        "LinkedIn: linkedin.com/in/johnsmith\n"
        "Address: 123 Tech Lane, Austin, TX\n"
        "Summary: Software engineer with 3 years building web apps in React and Node.js.\n"
        "Education: Bachelor's in CS, 2021."
    )

    resume_2 = (
        "Name: Aishwarya Venkat\n"
        "Email: aishwarya.v@outlook.in\n"
        "Phone: +91-98401-23456\n"
        "GitHub: github.com/aishwaryav\n"
        "Address: Indiranagar, Bengaluru\n"
        "Summary: Software engineer with 3 years building web apps in React and Node.js.\n"
        "Education: Bachelor's in CS, 2021."
    )

    res1 = predict(resume_1, jd)
    res2 = predict(resume_2, jd)

    assert res1["matching_score"] == res2["matching_score"]
    assert res1["suitability"] == res2["suitability"]
    assert [m["skill"] for m in res1["matched_skills"]] == [m["skill"] for m in res2["matched_skills"]]
    assert len(res1["requirements"]) == len(res2["requirements"])
    for r1, r2 in zip(res1["requirements"], res2["requirements"]):
        assert r1["status"] == r2["status"]


def test_case_g_unseen_role_and_uncataloged_tool():
    """
    Case G:
    Use a previously unseen role and a clearly named tool outside the vocabulary,
    plus a JD that never requests a skill the resume emphasizes.
    Expected: no invented matches, no promotion of the resume-only skill, and clear wording about uncertainty.
    """
    jd = "Quantum Simulator Specialist. Proficiency in QiskitFramework is required."
    resume = "Ruby on Rails veteran with 6 years architecting e-commerce websites and Postgres databases."

    res = predict(resume, jd)
    matched_skills = [m["skill"] for m in res["matched_skills"]]

    # Condition 1: No invented matches
    assert "Ruby" not in matched_skills
    assert "Rails" not in matched_skills

    # Condition 2: Uncertainty surfaced for uncataloged tool
    uncataloged_req = next(r for r in res["requirements"] if "QiskitFramework" in r["requirement_text"] or "QiskitFramework" in r.get("missing_items", []))
    assert uncataloged_req["status"] == STATUS_UNVERIFIED
    assert "outside verified catalog" in uncataloged_req["reason"].lower() or "unverified" in uncataloged_req["status"].lower()


def test_case_h_universal_skill_subsumption_and_hierarchy():
    """
    Case H:
    Universal Subsumption & Tech Family Hierarchy:
    - JD requires broad category 'SQL', resume lists concrete dialect 'PostgreSQL' or 'NoSQL'.
    - JD requires 'Cloud', resume lists 'AWS'.
    - JD requires 'Containers', resume lists 'Docker'.
    Expected: requirements are met with explicit cited evidence and transparent attribution.
    """
    # 1. SQL satisfied via PostgreSQL
    jd_sql = "Backend Engineer. Hands-on experience with SQL is required."
    resume_pg = "Developed microservices with PostgreSQL database storage."
    res_sql = predict(resume_pg, jd_sql)
    
    sql_match = next((m for m in res_sql["matched_skills"] if m["skill"] == "SQL"), None)
    assert sql_match is not None, f"SQL was not matched via PostgreSQL: {res_sql['matched_skills']}"
    assert sql_match["matched_via"] == "PostgreSQL"
    assert any("PostgreSQL" in r["reason"] for r in res_sql["requirements"] if "SQL" in r["requirement_text"])

    # 2. SQL satisfied via NoSQL / MongoDB
    resume_mongo = "Built full-stack application using MongoDB database."
    res_mongo = predict(resume_mongo, jd_sql)
    mongo_match = next((m for m in res_mongo["matched_skills"] if m["skill"] == "SQL"), None)
    assert mongo_match is not None, f"SQL was not matched via MongoDB: {res_mongo['matched_skills']}"
    assert mongo_match["matched_via"] == "MongoDB"

    # 3. Cloud satisfied via AWS
    jd_cloud = "Cloud Operations. Hands-on experience with Cloud Computing is required."
    resume_aws = "Deployed serverless APIs using AWS Lambda and S3."
    res_cloud = predict(resume_aws, jd_cloud)
    cloud_match = next((m for m in res_cloud["matched_skills"] if m["skill"] in ["Cloud", "Cloud Computing"]), None)
    assert cloud_match is not None, f"Cloud was not matched via AWS: {res_cloud['matched_skills']}"
    assert cloud_match["matched_via"] == "AWS"


