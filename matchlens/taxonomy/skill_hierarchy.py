"""Universal skill ontology and subsumption hierarchy.
Maps broad parent concepts and tech families to concrete dialect/implementation children."""
from typing import Dict, List, Optional, Set, Tuple
from ..requirements.schema import EvidenceSnippet

# Universal Subsumption Hierarchy: Parent Concept -> List of Concrete Implementation Children
SKILL_SUBSUMPTION_MAP: Dict[str, List[str]] = {
    # Relational Database Family
    "SQL": [
        "PostgreSQL", "MySQL", "SQLite", "Oracle DB", "SQL Server", 
        "Snowflake", "BigQuery", "MariaDB", "PL/SQL", "NoSQL", "MongoDB"
    ],
    "Relational Databases": [
        "SQL", "PostgreSQL", "MySQL", "SQLite", "Oracle DB", "MariaDB"
    ],
    "RDBMS": [
        "SQL", "PostgreSQL", "MySQL", "SQLite", "Oracle DB", "MariaDB"
    ],
    
    # NoSQL Database Family
    "NoSQL": [
        "MongoDB", "Redis", "Cassandra", "DynamoDB", "CouchDB", 
        "Neo4j", "Elasticsearch", "Firebase"
    ],
    
    # Generic Databases
    "Database": [
        "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Oracle DB", 
        "Cassandra", "DynamoDB", "SQLite", "NoSQL", "Snowflake", "BigQuery"
    ],
    "Databases": [
        "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Oracle DB", 
        "Cassandra", "DynamoDB", "SQLite", "NoSQL", "Snowflake", "BigQuery"
    ],
    "DBMS": [
        "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Oracle DB", 
        "Cassandra", "DynamoDB", "SQLite", "NoSQL", "Snowflake", "BigQuery"
    ],

    # Cloud Platforms
    "Cloud": [
        "AWS", "Azure", "GCP", "Oracle Cloud", "DigitalOcean"
    ],
    "Cloud Computing": [
        "AWS", "Azure", "GCP"
    ],

    # Containerization & Orchestration
    "Containers": [
        "Docker", "Kubernetes", "Podman", "OpenShift"
    ],
    "Containerization": [
        "Docker", "Kubernetes", "Podman"
    ],

    # CI/CD & Automation
    "CI/CD": [
        "Jenkins", "GitHub Actions", "GitLab CI", "CircleCI", "ArgoCD", "Travis CI"
    ],
    "Continuous Integration": [
        "Jenkins", "GitHub Actions", "GitLab CI", "CircleCI"
    ],

    # Version Control
    "Version Control": [
        "Git", "GitHub", "GitLab", "Bitbucket", "SVN"
    ],

    # Machine Learning & AI
    "Machine Learning": [
        "Scikit-Learn", "PyTorch", "TensorFlow", "Keras", "XGBoost", "LightGBM"
    ],
    "Deep Learning": [
        "PyTorch", "TensorFlow", "Keras", "JAX"
    ],
    "NLP": [
        "Transformers", "Hugging Face", "SpaCy", "NLTK", "LLMs", "LangChain"
    ],

    # Web Development Families
    "Frontend": [
        "React", "Angular", "Vue.js", "Next.js", "HTML/CSS", "TypeScript", "JavaScript"
    ],
    "Backend": [
        "Node.js", "FastAPI", "Django", "Flask", "Spring Boot", "Express.js", ".NET"
    ],
    "Web Frameworks": [
        "React", "Angular", "Vue.js", "Node.js", "FastAPI", "Django", "Flask", "Spring Boot"
    ],

    # Operating Systems
    "Linux": [
        "Ubuntu", "Debian", "CentOS", "RedHat", "RHEL", "Fedora", "Alpine Linux"
    ],
    "Unix": [
        "Linux", "Ubuntu", "Debian", "CentOS", "RedHat", "macOS", "FreeBSD"
    ],

    # QA & Testing
    "Test Automation": [
        "Selenium", "Playwright", "Cypress", "PyTest", "JUnit", "Postman", "JMeter"
    ],
    "Testing": [
        "Selenium", "Playwright", "Cypress", "PyTest", "JUnit", "Postman", "Manual Testing"
    ],

    # Mobile Development
    "Mobile Development": [
        "Android", "iOS", "React Native", "Flutter", "Swift", "Kotlin"
    ],

    # CS Fundamentals & Paradigms (Inherited via core programming languages)
    "OOP": [
        "Java", "C++", "Python", "C#", "TypeScript", "Kotlin", "Swift", "PHP", "Scala", "Ruby"
    ],
    "Object-Oriented Programming": [
        "Java", "C++", "Python", "C#", "TypeScript", "Kotlin", "Swift", "PHP", "Scala", "Ruby"
    ],
    "Data Structures": [
        "Java", "C++", "C", "Python", "Go", "DSA", "Algorithms"
    ],
    "Data Structures and Algorithms": [
        "Java", "C++", "C", "Python", "Go", "DSA", "Algorithms"
    ],
    "DSA": [
        "Java", "C++", "C", "Python", "Go", "Data Structures", "Algorithms"
    ],
}

# Reverse Mapping: Child -> Set of Parents
CHILD_TO_PARENTS_MAP: Dict[str, Set[str]] = {}
for parent, children in SKILL_SUBSUMPTION_MAP.items():
    for child in children:
        c_norm = child.lower()
        if c_norm not in CHILD_TO_PARENTS_MAP:
            CHILD_TO_PARENTS_MAP[c_norm] = set()
        CHILD_TO_PARENTS_MAP[c_norm].add(parent)


def get_subsumed_children(parent_skill: str) -> List[str]:
    """Returns list of concrete implementation skills that satisfy the parent skill requirement."""
    for p_name, children in SKILL_SUBSUMPTION_MAP.items():
        if p_name.lower() == parent_skill.lower():
            return children
    return []


def resolve_subsumed_evidence(
    target_skill: str,
    skill_evidence: Dict[str, List[EvidenceSnippet]]
) -> Optional[Tuple[str, EvidenceSnippet]]:
    """
    Checks if a target skill requirement (e.g. 'SQL' or 'NoSQL' or 'Cloud') is satisfied
    by any concrete child implementation present in the candidate's verified evidence
    (e.g. 'PostgreSQL', 'MongoDB', 'AWS').
    
    Returns:
        (child_skill_name, matching_evidence_snippet) or None
    """
    children = get_subsumed_children(target_skill)
    if not children:
        return None

    for child in children:
        if child in skill_evidence:
            valid_snippets = [s for s in skill_evidence[child] if not s.is_negated]
            if valid_snippets:
                return child, valid_snippets[0]

    return None
