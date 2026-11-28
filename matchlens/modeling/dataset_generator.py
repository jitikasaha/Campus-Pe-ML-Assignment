"""Synthetic dataset generator for Candidate-Job pairs with ground-truth labels and hard negatives."""
import json
import random
from pathlib import Path
from typing import List, Dict, Any
from ..config import DATA_DIR, SUITABLE, PARTIALLY_SUITABLE, UNSUITABLE

SEED = 42
random.seed(SEED)

ROLE_FAMILIES = {
    "software_engineering": [
        "Backend Python Engineer",
        "Full Stack Developer (React & Node)",
        "Senior Java / Spring Boot Engineer",
        "Frontend React Specialist"
    ],
    "data_and_ai": [
        "Machine Learning Engineer",
        "Data Scientist (NLP & Tabular)",
        "Data Analyst (SQL & BI)",
        "Computer Vision Researcher"
    ],
    "cloud_and_devops": [
        "DevOps & Platform Engineer",
        "Site Reliability Engineer (SRE)",
        "Cloud Solutions Architect (AWS)",
        "Kubernetes Infrastructure Engineer"
    ],
    "qa_and_testing": [
        "QA Automation Engineer (Selenium & PyTest)",
        "Software Development Engineer in Test (SDET)",
        "Performance Testing Specialist"
    ],
    # Held-out family for unseen domain generalization evaluation
    "held_out_mobile_and_sec": [
        "Android Mobile Developer",
        "iOS Swift Engineer",
        "Cybersecurity & Penetration Tester"
    ]
}


def build_synthetic_dataset() -> List[Dict[str, Any]]:
    """
    Constructs a diverse, realistic dataset of resume-JD pairs with explicit ground truth labels,
    seniority levels, hard negatives, varied stylistic phrasing, and explicit metadata.
    """
    records = []
    pair_id = 1

    # =========================================================================
    # 1. SOFTWARE ENGINEERING
    # =========================================================================
    # JD 1: Backend Python Engineer
    jd_se_1 = (
        "Role: Backend Python Engineer. Location: Bengaluru.\n"
        "Responsibilities: Build scalable microservices, manage relational databases, and maintain APIs.\n"
        "Requirements:\n"
        "- Minimum 3 years of hands-on experience with Python is required.\n"
        "- Proficiency in SQL (PostgreSQL or MySQL) is mandatory.\n"
        "- Experience with Docker and REST API architecture is required.\n"
        "- Bachelor's degree in Computer Science or related field.\n"
        "- Experience with Redis, Kubernetes, or AWS is preferred."
    )

    # 1.1 Suitable (Clear affirmative evidence across all mandatories, meet duration)
    records.append({
        "pair_id": f"SE_{pair_id:03d}",
        "role_family": "software_engineering",
        "jd_id": "JD_SE_PYTHON_1",
        "role_title": "Backend Python Engineer",
        "seniority": "Mid-Level",
        "job_description": jd_se_1,
        "resume": (
            "Alex Morgan | Bengaluru\n"
            "Summary: Senior Software Engineer with 4 years of professional experience building backend systems.\n"
            "Education: Bachelor's Degree in Computer Science, Graduated 2021.\n"
            "Experience:\n"
            "- Developed production Python microservices using FastAPI and Django for 4 years.\n"
            "- Designed and optimized PostgreSQL database schemas and high-throughput SQL queries.\n"
            "- Containerized backend applications using Docker and orchestrated deployments on AWS.\n"
            "- Implemented Redis caching layers reducing query latency by 45%.\n"
            "Skills: Python, SQL, PostgreSQL, Docker, AWS, REST API, Redis, Git."
        ),
        "label": SUITABLE,
        "label_rationale": "Meets 4 years Python (>=3 req), SQL/Postgres, Docker, degree completed, plus preferred AWS and Redis.",
        "is_hard_negative": False
    })
    pair_id += 1

    # 1.2 Partially Suitable (Has skills, but duration unverified / missing 1 secondary requirement)
    records.append({
        "pair_id": f"SE_{pair_id:03d}",
        "role_family": "software_engineering",
        "jd_id": "JD_SE_PYTHON_1",
        "role_title": "Backend Python Engineer",
        "seniority": "Junior / Entry",
        "job_description": jd_se_1,
        "resume": (
            "Jordan Lee | Bengaluru\n"
            "Summary: Software Developer with background in Python APIs and database development.\n"
            "Education: Bachelor of Technology in Information Technology, 2023.\n"
            "Experience:\n"
            "- Built REST APIs using Python and Flask framework.\n"
            "- Authored SQL scripts for MySQL relational databases.\n"
            "- Utilized Docker for local development containers.\n"
            "Skills: Python, MySQL, SQL, Docker, Flask, Git."
        ),
        "label": PARTIALLY_SUITABLE,
        "label_rationale": "Affirms all mandatory skills (Python, SQL, Docker, Degree) but states no explicit duration for Python tenure.",
        "is_hard_negative": False
    })
    pair_id += 1

    # 1.3 Unsuitable (Hard negative: high overlap with Java/C++ backend, but lacks Python)
    records.append({
        "pair_id": f"SE_{pair_id:03d}",
        "role_family": "software_engineering",
        "jd_id": "JD_SE_PYTHON_1",
        "role_title": "Backend Python Engineer",
        "seniority": "Senior",
        "job_description": jd_se_1,
        "resume": (
            "David Chen | Bengaluru\n"
            "Summary: Senior Backend Systems Architect with 7 years of enterprise development experience.\n"
            "Education: Bachelor of Science in Computer Engineering.\n"
            "Experience:\n"
            "- Architected high-concurrency microservices using Java and Spring Boot for 6 years.\n"
            "- Led relational database migration across PostgreSQL and Oracle DB with complex SQL.\n"
            "- Built Docker containers and CI/CD pipelines deploying to Kubernetes clusters.\n"
            "- Extensive experience with Redis distributed caching and AWS cloud architecture.\n"
            "Skills: Java, Spring Boot, SQL, PostgreSQL, Docker, Kubernetes, AWS, Redis, Microservices."
        ),
        "label": UNSUITABLE,
        "label_rationale": "Hard negative: High lexical and technical overlap (SQL, Docker, AWS, microservices), but lacks mandatory core language (Python).",
        "is_hard_negative": True
    })
    pair_id += 1

    # 1.4 Unsuitable (Confirmed Shortfall: only 1 year experience vs 3 required)
    records.append({
        "pair_id": f"SE_{pair_id:03d}",
        "role_family": "software_engineering",
        "jd_id": "JD_SE_PYTHON_1",
        "role_title": "Backend Python Engineer",
        "seniority": "Junior",
        "job_description": jd_se_1,
        "resume": (
            "Samira Patel\n"
            "Summary: Junior Software Engineer with 12 months in backend development.\n"
            "Education: Bachelor's in Computer Science, 2024.\n"
            "Experience:\n"
            "- Built Python backend scripts for 12 months at tech startup.\n"
            "- Wrote SQL queries in PostgreSQL.\n"
            "- Exposure to Docker files.\n"
            "Skills: Python, SQL, PostgreSQL, Docker."
        ),
        "label": UNSUITABLE,
        "label_rationale": "Explicit 12 months (1.0 yr) confirmed shortfall against mandatory 3 years requirement.",
        "is_hard_negative": False
    })
    pair_id += 1

    # JD 2: Senior Java / Spring Boot Engineer
    jd_se_2 = (
        "Position: Senior Java Developer. Location: Hyderabad or Remote.\n"
        "Requirements:\n"
        "- 5+ years of Java enterprise development is mandatory.\n"
        "- Solid expertise with Spring Boot and Microservices is required.\n"
        "- Hands-on relational database experience (MySQL, PostgreSQL, or Oracle DB).\n"
        "- Experience with Kafka or message queues is preferred.\n"
        "- Must have completed Bachelor's degree."
    )

    records.append({
        "pair_id": f"SE_{pair_id:03d}",
        "role_family": "software_engineering",
        "jd_id": "JD_SE_JAVA_2",
        "role_title": "Senior Java Developer",
        "seniority": "Senior",
        "job_description": jd_se_2,
        "resume": (
            "Rohan Verma | Hyderabad\n"
            "Summary: Lead Java Backend Engineer with 6 years experience building distributed financial systems.\n"
            "Education: B.Tech in Computer Engineering, Conferred 2019.\n"
            "Experience:\n"
            "- Designed scalable Spring Boot microservices in Java 17 for 6 years.\n"
            "- Optimized MySQL relational database storage and complex transactional SQL queries.\n"
            "- Integrated Apache Kafka event streams handling 20,000 events/second.\n"
            "Skills: Java, Spring Boot, MySQL, SQL, Kafka, Microservices, Git."
        ),
        "label": SUITABLE,
        "label_rationale": "6 yrs Java (>=5 req), Spring Boot, MySQL, Kafka preferred, completed B.Tech.",
        "is_hard_negative": False
    })
    pair_id += 1

    # Hard negative: JavaScript/Node developer applying for Java role
    records.append({
        "pair_id": f"SE_{pair_id:03d}",
        "role_family": "software_engineering",
        "jd_id": "JD_SE_JAVA_2",
        "role_title": "Senior Java Developer",
        "seniority": "Senior",
        "job_description": jd_se_2,
        "resume": (
            "Elena Rostova\n"
            "Summary: Senior Full Stack Engineer with 5 years building scalable web applications.\n"
            "Education: Bachelor of Science in Software Engineering, 2020.\n"
            "Experience:\n"
            "- Engineered backend services using JavaScript, TypeScript, and Node.js for 5 years.\n"
            "- Managed PostgreSQL relational databases and wrote complex SQL queries.\n"
            "- Built frontend client interfaces in React and Next.js.\n"
            "Skills: JavaScript, TypeScript, Node.js, React, Next.js, PostgreSQL, SQL."
        ),
        "label": UNSUITABLE,
        "label_rationale": "Hard negative: JavaScript developer has 5 years and SQL, but zero Java or Spring Boot experience.",
        "is_hard_negative": True
    })
    pair_id += 1

    # =========================================================================
    # 2. DATA SCIENCE & MACHINE LEARNING
    # =========================================================================
    # JD 3: Machine Learning Engineer
    jd_ds_1 = (
        "Job Title: Machine Learning Engineer. Work arrangement: Hybrid Bengaluru.\n"
        "Requirements:\n"
        "- Strong programming in Python is required.\n"
        "- Proven experience with Machine Learning frameworks (PyTorch or TensorFlow or Scikit-Learn) is mandatory.\n"
        "- Hands-on experience with SQL and Pandas is required.\n"
        "- Minimum 2 years of applied ML experience.\n"
        "- Master's or Bachelor's degree in Computer Science, Data Science, or quantitative field.\n"
        "- Experience with MLflow, Docker, or Cloud deployment is preferred."
    )

    records.append({
        "pair_id": f"DS_{pair_id:03d}",
        "role_family": "data_and_ai",
        "jd_id": "JD_DS_ML_1",
        "role_title": "Machine Learning Engineer",
        "seniority": "Mid-Level",
        "job_description": jd_ds_1,
        "resume": (
            "Priya Sharma | Bengaluru\n"
            "Summary: Data Scientist & ML Engineer with 3 years deploying predictive models to production.\n"
            "Education: Master's in Data Science, Completed 2022.\n"
            "Experience:\n"
            "- Developed end-to-end Machine Learning pipelines using Python and Scikit-Learn for 3 years.\n"
            "- Built deep learning neural network models using PyTorch for NLP classification.\n"
            "- Processed large datasets using Pandas, NumPy, and complex SQL joins in PostgreSQL.\n"
            "- Containerized model inference servers using Docker.\n"
            "Skills: Python, Machine Learning, PyTorch, Scikit-Learn, Pandas, NumPy, SQL, Docker, NLP."
        ),
        "label": SUITABLE,
        "label_rationale": "Meets Python, PyTorch/Scikit-Learn alternative, SQL, Pandas, 3 yrs ML (>2 req), completed Master's.",
        "is_hard_negative": False
    })
    pair_id += 1

    # Partially Suitable: Student / Degree in progress with coursework
    records.append({
        "pair_id": f"DS_{pair_id:03d}",
        "role_family": "data_and_ai",
        "jd_id": "JD_DS_ML_1",
        "role_title": "Machine Learning Engineer",
        "seniority": "Intern / Junior",
        "job_description": jd_ds_1,
        "resume": (
            "Kavita Raman | Bengaluru\n"
            "Summary: Graduate student specializing in Artificial Intelligence and predictive systems.\n"
            "Education: Pursuing Master's in Computer Science, Expected Graduation 2027.\n"
            "Experience:\n"
            "- Academic research building Machine Learning models in Python and Scikit-Learn.\n"
            "- Data cleaning and exploratory analysis with Pandas and SQL.\n"
            "- Completed introductory PyTorch coursework.\n"
            "Skills: Python, Machine Learning, Scikit-Learn, Pandas, SQL, PyTorch."
        ),
        "label": PARTIALLY_SUITABLE,
        "label_rationale": "Strong academic skill alignment (Python, Scikit-Learn, Pandas, SQL) but degree is in progress and lacks 2 yrs industry tenure.",
        "is_hard_negative": False
    })
    pair_id += 1

    # Hard negative: Business Intelligence Analyst applying for ML Engineer
    records.append({
        "pair_id": f"DS_{pair_id:03d}",
        "role_family": "data_and_ai",
        "jd_id": "JD_DS_ML_1",
        "role_title": "Machine Learning Engineer",
        "seniority": "Senior",
        "job_description": jd_ds_1,
        "resume": (
            "Mark Taylor | Bengaluru\n"
            "Summary: Lead Business Intelligence & Reporting Analyst with 5 years in business operations.\n"
            "Education: Bachelor of Business Administration, 2019.\n"
            "Experience:\n"
            "- Built enterprise dashboards using Tableau and Power BI for 5 years.\n"
            "- Formulated complex SQL reports and data warehouse extracts.\n"
            "- Automated Excel spreadsheets and monthly reporting metrics.\n"
            "Skills: SQL, Tableau, Power BI, Excel, Data Analysis, Reporting."
        ),
        "label": UNSUITABLE,
        "label_rationale": "Hard negative: High overlap on data/SQL/analytics terms, but zero Python, zero ML frameworks (PyTorch/Scikit-Learn/TensorFlow).",
        "is_hard_negative": True
    })
    pair_id += 1

    # =========================================================================
    # 3. CLOUD & DEVOPS
    # =========================================================================
    # JD 4: DevOps & Platform Engineer
    jd_devops_1 = (
        "Role: DevOps Engineer. Location: Pune or Remote.\n"
        "Requirements:\n"
        "- 3+ years of experience managing Linux infrastructure is mandatory.\n"
        "- Production experience with Docker and Kubernetes is required.\n"
        "- Strong proficiency with AWS or Azure cloud environments.\n"
        "- Hands-on experience with CI/CD pipelines (Jenkins, GitLab, or GitHub Actions) is required.\n"
        "- Terraform or Infrastructure as Code is preferred."
    )

    records.append({
        "pair_id": f"DO_{pair_id:03d}",
        "role_family": "cloud_and_devops",
        "jd_id": "JD_DO_AWS_1",
        "role_title": "DevOps Engineer",
        "seniority": "Mid-Level",
        "job_description": jd_devops_1,
        "resume": (
            "Arjun Nair | Pune\n"
            "Summary: DevOps Engineer with 4 years designing automated CI/CD and cloud platforms.\n"
            "Education: Bachelor's in Information Technology.\n"
            "Experience:\n"
            "- Administered Linux (Ubuntu/RedHat) production servers for 4 years.\n"
            "- Managed Kubernetes clusters and authored production Docker containers.\n"
            "- Architected cloud infrastructure on AWS utilizing EC2, S3, and EKS.\n"
            "- Created automated CI/CD pipelines with GitHub Actions.\n"
            "- Provisioned cloud resources using Terraform.\n"
            "Skills: Linux, Docker, Kubernetes, AWS, CI/CD, Terraform, Shell, Git."
        ),
        "label": SUITABLE,
        "label_rationale": "Meets 4 yrs Linux (>=3 req), Docker, Kubernetes, AWS, CI/CD, plus preferred Terraform.",
        "is_hard_negative": False
    })
    pair_id += 1

    # Hard negative: IT Support Technician applying for DevOps
    records.append({
        "pair_id": f"DO_{pair_id:03d}",
        "role_family": "cloud_and_devops",
        "jd_id": "JD_DO_AWS_1",
        "role_title": "DevOps Engineer",
        "seniority": "Junior",
        "job_description": jd_devops_1,
        "resume": (
            "Vikram Joshi\n"
            "Summary: IT Support & System Administrator with 3 years supporting office workstations.\n"
            "Education: Diploma in Computer Networks.\n"
            "Experience:\n"
            "- Maintained Windows and office Linux desktops for 3 years.\n"
            "- Resolved hardware issues, printer networking, and VPN configurations.\n"
            "- Basic shell scripting for backup routines.\n"
            "Skills: Linux, Windows, Shell, Active Directory, Network Support."
        ),
        "label": UNSUITABLE,
        "label_rationale": "Hard negative: Has Linux and 3 years, but lacks all core platform skills (Docker, Kubernetes, AWS, CI/CD).",
        "is_hard_negative": True
    })
    pair_id += 1

    # =========================================================================
    # 4. QA & AUTOMATION TESTING
    # =========================================================================
    jd_qa_1 = (
        "Position: QA Automation Engineer. Location: Remote.\n"
        "Requirements:\n"
        "- Minimum 2 years of experience in Test Automation is required.\n"
        "- Hands-on experience with Selenium or Playwright or Cypress is required.\n"
        "- Scripting proficiency in Python or Java is mandatory.\n"
        "- Experience with CI/CD and API testing (Postman) is required.\n"
        "- Bachelor's degree in Engineering or Computer Science."
    )

    records.append({
        "pair_id": f"QA_{pair_id:03d}",
        "role_family": "qa_and_testing",
        "jd_id": "JD_QA_AUTO_1",
        "role_title": "QA Automation Engineer",
        "seniority": "Mid-Level",
        "job_description": jd_qa_1,
        "resume": (
            "Ananya Sen | Remote\n"
            "Summary: Senior QA Automation Engineer with 3 years building automated test suites.\n"
            "Education: B.Tech in Computer Engineering, 2021.\n"
            "Experience:\n"
            "- Developed end-to-end browser automation suites using Selenium and Python for 3 years.\n"
            "- Executed API regression test suites using Postman and PyTest.\n"
            "- Integrated automated tests into CI/CD pipelines in GitLab.\n"
            "Skills: Selenium, Python, PyTest, Postman, CI/CD, Git, Automation."
        ),
        "label": SUITABLE,
        "label_rationale": "3 yrs automation (>=2 req), Selenium, Python, Postman, CI/CD, completed B.Tech.",
        "is_hard_negative": False
    })
    pair_id += 1

    # Hard negative: Manual QA with no automation or code
    records.append({
        "pair_id": f"QA_{pair_id:03d}",
        "role_family": "qa_and_testing",
        "jd_id": "JD_QA_AUTO_1",
        "role_title": "QA Automation Engineer",
        "seniority": "Mid-Level",
        "job_description": jd_qa_1,
        "resume": (
            "Deepak Rao\n"
            "Summary: Quality Assurance Analyst with 4 years executing manual test cases.\n"
            "Education: Bachelor's in Science, 2020.\n"
            "Experience:\n"
            "- Authored test cases, test plans, and bug reports in Jira for 4 years.\n"
            "- Performed manual exploratory testing, smoke testing, and user acceptance testing.\n"
            "- Verified web UI features across Chrome and Safari browsers manually.\n"
            "Skills: Manual Testing, Jira, Bug Tracking, Agile, Test Execution."
        ),
        "label": UNSUITABLE,
        "label_rationale": "Hard negative: High QA terminology overlap, but zero automation tools (Selenium/Cypress) and zero Python/Java coding.",
        "is_hard_negative": True
    })
    pair_id += 1

    # =========================================================================
    # 5. HELD-OUT ROLE FAMILY: MOBILE & CYBERSECURITY (for generalization test)
    # =========================================================================
    jd_heldout_1 = (
        "Position: Mobile Application Engineer (Android & Cross-Platform).\n"
        "Requirements:\n"
        "- Minimum 2 years of native Android application development is required.\n"
        "- Proficiency in Kotlin or Java is mandatory.\n"
        "- Hands-on experience with REST API integration and Git is required.\n"
        "- Experience with React Native or Flutter is preferred.\n"
        "- Bachelor's degree in Computer Science."
    )

    records.append({
        "pair_id": f"HO_{pair_id:03d}",
        "role_family": "held_out_mobile_and_sec",
        "jd_id": "JD_HO_MOBILE_1",
        "role_title": "Mobile Application Engineer",
        "seniority": "Mid-Level",
        "job_description": jd_heldout_1,
        "resume": (
            "Sunil Gupta\n"
            "Summary: Mobile Developer with 3 years building consumer Android applications.\n"
            "Education: B.Tech in Computer Science, 2022.\n"
            "Experience:\n"
            "- Developed production Android apps using Kotlin and Java for 3 years.\n"
            "- Integrated backend REST APIs and SQLite offline data synchronization.\n"
            "- Version control and branch workflows using Git.\n"
            "Skills: Android, Kotlin, Java, REST API, Git, SQLite."
        ),
        "label": SUITABLE,
        "label_rationale": "3 yrs Android (>2 req), Kotlin/Java, REST API, Git, completed degree.",
        "is_hard_negative": False
    })
    pair_id += 1

    records.append({
        "pair_id": f"HO_{pair_id:03d}",
        "role_family": "held_out_mobile_and_sec",
        "jd_id": "JD_HO_MOBILE_1",
        "role_title": "Mobile Application Engineer",
        "seniority": "Junior",
        "job_description": jd_heldout_1,
        "resume": (
            "Meera Nair\n"
            "Summary: Frontend Web Developer interested in mobile transition.\n"
            "Education: Bachelor's in CS, 2023.\n"
            "Experience:\n"
            "- Built web applications in React and JavaScript for 2 years.\n"
            "- Integrated REST API endpoints.\n"
            "- Completed personal hobby tutorial in Android SDK.\n"
            "Skills: React, JavaScript, HTML/CSS, REST API, Git."
        ),
        "label": PARTIALLY_SUITABLE,
        "label_rationale": "Has general coding and REST API skills, but lack commercial Android/Kotlin experience (tutorial only).",
        "is_hard_negative": False
    })
    pair_id += 1

    records.append({
        "pair_id": f"HO_{pair_id:03d}",
        "role_family": "held_out_mobile_and_sec",
        "jd_id": "JD_HO_MOBILE_1",
        "role_title": "Mobile Application Engineer",
        "seniority": "Senior",
        "job_description": jd_heldout_1,
        "resume": (
            "Rajesh Kulkarni\n"
            "Summary: Senior Database Administrator with 6 years in SQL and Oracle DB.\n"
            "Education: Bachelor's in Engineering.\n"
            "Experience:\n"
            "- Database performance tuning, backup, and indexing for enterprise databases.\n"
            "Skills: SQL, Oracle DB, PostgreSQL, Linux."
        ),
        "label": UNSUITABLE,
        "label_rationale": "Completely unrelated role (DBA) applying for Mobile Engineer.",
        "is_hard_negative": True
    })
    pair_id += 1

    # =========================================================================
    # SYSTEMATIC EXPANSION OF PAIRS WITH CONTROLLED PERMUTATIONS
    # Generating 240+ additional varied pairs covering all role families,
    # seniority tiers, writing styles, and labels.
    # =========================================================================
    tech_stacks = [
        # (Role, family, skills_mandatory, skills_preferred, years_req)
        ("Backend Python Engineer", "software_engineering", ["Python", "SQL", "Docker"], ["AWS", "Redis"], 3.0),
        ("Full Stack Developer (React & Node)", "software_engineering", ["React", "Node.js", "JavaScript"], ["TypeScript", "MongoDB"], 2.0),
        ("Senior Java / Spring Boot Engineer", "software_engineering", ["Java", "Spring Boot", "SQL"], ["Kubernetes", "Kafka"], 5.0),
        ("Machine Learning Engineer", "data_and_ai", ["Python", "Machine Learning", "Scikit-Learn"], ["PyTorch", "Docker"], 2.0),
        ("Data Scientist (NLP & Tabular)", "data_and_ai", ["Python", "SQL", "Pandas"], ["NLP", "Tableau"], 3.0),
        ("DevOps & Platform Engineer", "cloud_and_devops", ["Linux", "Docker", "AWS"], ["Kubernetes", "Terraform"], 3.0),
        ("Site Reliability Engineer (SRE)", "cloud_and_devops", ["Linux", "Kubernetes", "CI/CD"], ["Go", "Python"], 4.0),
        ("QA Automation Engineer (Selenium & PyTest)", "qa_and_testing", ["Selenium", "Python", "PyTest"], ["Postman", "CI/CD"], 2.0),
        ("Android Mobile Developer", "held_out_mobile_and_sec", ["Android", "Java"], ["Kotlin", "REST API"], 2.0),
        ("Cybersecurity & Penetration Tester", "held_out_mobile_and_sec", ["Cybersecurity", "Linux"], ["Shell", "Python"], 3.0),
    ]

    synonyms_map = {
        "Python": ["Python", "Python 3", "py"],
        "SQL": ["SQL", "relational database queries", "structured query language"],
        "Docker": ["Docker", "Docker containerization", "containerized services"],
        "AWS": ["AWS", "Amazon Web Services", "aws cloud platform"],
        "React": ["React", "React.js", "React web framework"],
        "Node.js": ["Node.js", "nodejs", "Node backend"],
        "JavaScript": ["JavaScript", "JS", "ES6"],
        "Java": ["Java", "Core Java", "Java 17"],
        "Spring Boot": ["Spring Boot", "Spring framework", "Spring microservices"],
        "Machine Learning": ["Machine Learning", "predictive statistical models", "ML"],
        "Scikit-Learn": ["Scikit-Learn", "sklearn", "scikit learn library"],
        "Pandas": ["Pandas", "Pandas dataframes", "Pandas data processing"],
        "Linux": ["Linux", "Linux OS", "Ubuntu/RedHat Linux"],
        "Kubernetes": ["Kubernetes", "k8s container orchestration", "kubectl clusters"],
        "Selenium": ["Selenium", "Selenium WebDriver", "Selenium browser automation"],
        "PyTest": ["PyTest", "pytest test suite", "automated pytest fixtures"],
        "Android": ["Android", "Android SDK", "native Android development"],
        "Cybersecurity": ["Cybersecurity", "network security", "infosec vulnerability audits"],
    }

    style_templates = [
        # Bulleted formal style
        "Bulleted Formal",
        # Narrative paragraph style
        "Narrative Paragraph",
        # Project-centric tech summary
        "Project Centric"
    ]

    # Generate variations per role
    # To have statistical depth for EDA and role-family evaluation, generate 24 variations per role
    for stack_idx, (role_name, family, mand_skills, pref_skills, req_yrs) in enumerate(tech_stacks):
        jd_code = f"JD_EXP_{family.upper()}_{stack_idx+1}"
        jd_body = (
            f"Position: {role_name}.\n"
            f"Requirements:\n"
            f"- At least {int(req_yrs)} years of hands-on experience is mandatory.\n"
            f"- Strong demonstrated expertise in {', '.join(mand_skills)} is required.\n"
            f"- Bachelor's degree in Computer Science or quantitative field is required.\n"
            f"- Experience with {', '.join(pref_skills)} is preferred."
        )

        for var_idx in range(24):
            # Equal representation across labels: 8 Suitable, 8 Partially Suitable, 8 Unsuitable
            if var_idx < 8:
                label_choice = SUITABLE
            elif var_idx < 16:
                label_choice = PARTIALLY_SUITABLE
            else:
                label_choice = UNSUITABLE

            style = style_templates[var_idx % len(style_templates)]
            cand_years = req_yrs + 1.0 + (var_idx % 4) if label_choice == SUITABLE else (req_yrs - 0.5 if var_idx % 2 == 0 else 1.0)
            is_hn = (label_choice == UNSUITABLE and (var_idx % 2 == 0))

            # Build resume text based on label
            if label_choice == SUITABLE:
                skills_included = mand_skills + ([pref_skills[var_idx % len(pref_skills)]] if pref_skills else [])
                resume_skills = [random.choice(synonyms_map.get(s, [s])) for s in skills_included]
                res_text = (
                    f"Candidate Profile: Professional Developer (Variant {var_idx+1})\n"
                    f"Style: {style}\n"
                    f"Education: Bachelor's Degree in Computer Science, Graduated 2021.\n"
                    f"Summary: Software professional with {cand_years:.1f} years of relevant industry experience.\n"
                    f"Experience:\n"
                    f"- Delivered production systems utilizing {', '.join(resume_skills[:2])} for {cand_years:.1f} years.\n"
                    f"- Applied {', '.join(resume_skills[2:])} across multiple production deployments.\n"
                    f"Technical Skills: {', '.join(resume_skills)}."
                )
                rationale = f"Satisfies all mandatory skills ({', '.join(mand_skills)}), exceeds {req_yrs} yrs requirement ({cand_years:.1f} yrs), completed degree."

            elif label_choice == PARTIALLY_SUITABLE:
                sub_type = var_idx % 4
                if sub_type == 0:
                    # Missing duration / unverified
                    skills_included = mand_skills
                    resume_skills = [random.choice(synonyms_map.get(s, [s])) for s in skills_included]
                    res_text = (
                        f"Candidate Profile: Emerging Developer (Variant {var_idx+1})\n"
                        f"Style: {style}\n"
                        f"Education: Bachelor of Technology, 2023.\n"
                        f"Summary: Developer working with modern tech stacks.\n"
                        f"Experience:\n"
                        f"- Developed applications with {', '.join(resume_skills)}.\n"
                        f"Technical Skills: {', '.join(resume_skills)}."
                    )
                    rationale = f"Matches all mandatory skills ({', '.join(mand_skills)}) but provides unverified tenure duration."
                elif sub_type == 1:
                    # Modest confirmed shortfall (e.g. 1.5 yrs vs 3 yrs)
                    skills_included = mand_skills
                    shortfall_yrs = max(0.5, req_yrs - 1.5)
                    resume_skills = [random.choice(synonyms_map.get(s, [s])) for s in skills_included]
                    res_text = (
                        f"Candidate Profile: Junior Developer (Variant {var_idx+1})\n"
                        f"Style: {style}\n"
                        f"Education: Bachelor of Science in Computing, 2024.\n"
                        f"Summary: Junior developer with {shortfall_yrs:.1f} years experience.\n"
                        f"Experience:\n"
                        f"- Hands-on programming in {', '.join(resume_skills)} for {shortfall_yrs:.1f} years.\n"
                        f"Technical Skills: {', '.join(resume_skills)}."
                    )
                    rationale = f"All skills present, but has confirmed experience shortfall ({shortfall_yrs:.1f} yrs vs {req_yrs:.1f} yrs required)."
                elif sub_type == 2:
                    # Degree in progress
                    skills_included = mand_skills
                    resume_skills = [random.choice(synonyms_map.get(s, [s])) for s in skills_included]
                    res_text = (
                        f"Candidate Profile: Student Candidate (Variant {var_idx+1})\n"
                        f"Style: {style}\n"
                        f"Education: Pursuing Bachelor's in CS, Expected Graduation 2027.\n"
                        f"Summary: Student researcher.\n"
                        f"Experience:\n"
                        f"- Projects building systems with {', '.join(resume_skills)}.\n"
                        f"Technical Skills: {', '.join(resume_skills)}."
                    )
                    rationale = f"Technical skills present, but degree is currently in progress rather than completed."
                else:
                    # Coursework only
                    skills_included = mand_skills
                    res_text = (
                        f"Candidate Profile: Self-Taught Developer (Variant {var_idx+1})\n"
                        f"Style: {style}\n"
                        f"Education: Bachelor's in Economics, 2022.\n"
                        f"Summary: Completed intensive bootcamp coursework.\n"
                        f"Experience:\n"
                        f"- Completed introductory course in {mand_skills[0]}.\n"
                        f"Technical Skills: {', '.join(mand_skills)}."
                    )
                    rationale = f"Coursework exposure only for {mand_skills[0]}."

            else:  # UNSUITABLE
                if is_hn:
                    # Hard negative: high technical overlap with non-mandatory technologies, but missing all mandatory core skills
                    distractor_skills = ["HTML/CSS", "Git", "SQL"] if mand_skills[0] != "SQL" else ["Git", "Shell", "Linux"]
                    res_text = (
                        f"Candidate Profile: Lateral Professional (Variant {var_idx+1})\n"
                        f"Style: {style}\n"
                        f"Education: Bachelor's in Arts / Commerce, 2020.\n"
                        f"Summary: Operations specialist with 5 years experience.\n"
                        f"Experience:\n"
                        f"- Managed administrative projects and technical workflows using {', '.join(distractor_skills)}.\n"
                        f"Technical Skills: {', '.join(distractor_skills)}."
                    )
                    rationale = f"Hard negative: Missing core mandatory skills ({', '.join(mand_skills)})."
                else:
                    # Complete mismatch
                    res_text = (
                        f"Candidate Profile: Unrelated Field (Variant {var_idx+1})\n"
                        f"Style: {style}\n"
                        f"Education: High School Diploma.\n"
                        f"Summary: Customer service associate.\n"
                        f"Experience:\n"
                        f"- Handled phone inquiries and customer correspondence.\n"
                        f"Skills: Microsoft Office, Communication, Typing."
                    )
                    rationale = f"Unsuitable: No matching skills or qualifications."

            records.append({
                "pair_id": f"SYN_{pair_id:03d}",
                "role_family": family,
                "jd_id": jd_code,
                "role_title": role_name,
                "seniority": "Senior" if cand_years >= 5.0 else ("Mid-Level" if cand_years >= 2.0 else "Junior"),
                "job_description": jd_body,
                "resume": res_text,
                "label": label_choice,
                "label_rationale": rationale,
                "is_hard_negative": is_hn
            })
            pair_id += 1

    return records


def save_dataset_to_disk() -> Path:
    """Generates the reproducible dataset and writes it to data/dataset.json."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DATA_DIR / "dataset.json"
    dataset = build_synthetic_dataset()
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2)
    return out_path
