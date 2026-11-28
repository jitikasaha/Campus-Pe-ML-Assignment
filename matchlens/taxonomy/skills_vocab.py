"""Versioned skill vocabulary with canonical definitions, aliases, and boundary-aware regexes."""
import re
from typing import Dict, List, Optional, Set, Tuple
from ..config import SKILL_VOCAB_VERSION, NON_SKILL_BLACKLIST

class SkillDefinition:
    def __init__(
        self,
        canonical_name: str,
        category: str,
        aliases: List[str],
        is_short_term: bool = False,
        negative_lookaheads: Optional[List[str]] = None
    ):
        self.canonical_name = canonical_name
        self.category = category
        self.aliases = aliases
        self.is_short_term = is_short_term
        self.negative_lookaheads = negative_lookaheads or []
        self.regex = self._compile_regex()

    def _compile_regex(self) -> re.Pattern:
        terms = [self.canonical_name] + self.aliases
        # Sort by length descending to match longest phrases first
        terms.sort(key=len, reverse=True)
        escaped_terms = []
        for t in terms:
            esc = re.escape(t)
            escaped_terms.append(esc)

        if self.is_short_term:
            # Extra strict boundaries for C, R, Go
            if self.canonical_name == "Go":
                pattern = r'(?:\bGolang\b|\b[Gg]o\s+(?:language|lang|programming|code|developer|backend)\b|(?:in|with|using)\s+Go\b)'
                return re.compile(pattern)
            elif self.canonical_name == "R":
                pattern = r'(?:\bR\s+(?:language|programming|scripting|studio|packages?)\b|(?:Python|SQL|SAS|SPSS),\s*R\b|\bR,\s*(?:Python|SQL|SAS|SPSS)\b)'
                return re.compile(pattern, re.IGNORECASE)
            elif self.canonical_name == "C":
                pattern = r'(?:\bC\s+(?:programming|language)\b|\bC/(?:C\+\+|x86)\b|(?:in|with|using)\s+C(?!\+\+|#)\b)'
                return re.compile(pattern)

        combined = "|".join(escaped_terms)
        # Word boundary handling respecting technical symbols (+, #, .)
        if any(c in self.canonical_name for c in ["+", "#", "."]):
            pattern = rf'(?<![A-Za-z0-9])(?:{combined})(?![A-Za-z0-9+#])'
        else:
            pattern = rf'\b(?:{combined})\b'

        return re.compile(pattern, re.IGNORECASE)


# Canonical Skill Definitions
RAW_SKILLS_CATALOG = [
    # Programming Languages
    SkillDefinition("Python", "Languages", ["python3", "python 3", "py"]),
    SkillDefinition("Java", "Languages", ["core java", "java 8", "java 11", "java 17", "java 21"], negative_lookaheads=["script"]),
    SkillDefinition("JavaScript", "Languages", ["js", "ecmascript", "es6", "vanilla js"]),
    SkillDefinition("TypeScript", "Languages", ["ts"]),
    SkillDefinition("C++", "Languages", ["cpp", "c plus plus"]),
    SkillDefinition("C#", "Languages", ["c sharp", "csharp", "c#.net"]),
    SkillDefinition("C", "Languages", ["c language", "c programming"], is_short_term=True),
    SkillDefinition("Go", "Languages", ["golang"], is_short_term=True),
    SkillDefinition("Rust", "Languages", ["rustlang"]),
    SkillDefinition("R", "Languages", ["r language", "r programming", "r-project"], is_short_term=True),
    SkillDefinition("PHP", "Languages", ["php7", "php8"]),
    SkillDefinition("Ruby", "Languages", ["ruby on rails", "ror"]),
    SkillDefinition("Scala", "Languages", []),
    SkillDefinition("Kotlin", "Languages", []),
    SkillDefinition("Swift", "Languages", []),
    SkillDefinition("Shell", "Languages", ["bash", "sh", "zsh", "shell scripting", "powershell"]),

    # CS Fundamentals
    SkillDefinition("Data Structures", "CS Fundamentals", ["data structure", "data structures and algorithms", "dsa", "algorithms"]),
    SkillDefinition("OOP", "CS Fundamentals", ["object-oriented programming", "object oriented programming", "oop concepts", "oops"]),

    # Databases & Storage
    SkillDefinition("SQL", "Databases", ["relational database", "rdbms", "ansi sql", "structured query language"]),
    SkillDefinition("NoSQL", "Databases", ["non-relational database", "document database", "key-value store"]),
    SkillDefinition("DBMS", "Databases", ["database management system", "database", "databases"]),
    SkillDefinition("PostgreSQL", "Databases", ["postgres", "psql", "postgre"]),
    SkillDefinition("MySQL", "Databases", ["my sql"]),
    SkillDefinition("MongoDB", "Databases", ["mongo", "mongodb atlas"]),
    SkillDefinition("Redis", "Databases", ["redis cache"]),
    SkillDefinition("SQLite", "Databases", []),
    SkillDefinition("Oracle DB", "Databases", ["oracle database", "pl/sql", "plsql"]),
    SkillDefinition("Cassandra", "Databases", ["apache cassandra"]),
    SkillDefinition("DynamoDB", "Databases", ["aws dynamodb"]),
    SkillDefinition("Snowflake", "Databases", ["snowflake dw"]),
    SkillDefinition("BigQuery", "Databases", ["google bigquery"]),

    # Cloud & DevOps
    SkillDefinition("Cloud", "Cloud & DevOps", ["cloud computing", "cloud platforms", "cloud infrastructure"]),
    SkillDefinition("Containers", "Cloud & DevOps", ["containerization", "container technology"]),
    SkillDefinition("AWS", "Cloud & DevOps", ["amazon web services", "aws cloud", "ec2", "s3", "lambda"]),
    SkillDefinition("Azure", "Cloud & DevOps", ["microsoft azure", "azure cloud", "azure devops"]),
    SkillDefinition("GCP", "Cloud & DevOps", ["google cloud platform", "google cloud"]),
    SkillDefinition("Docker", "Cloud & DevOps", ["docker containers", "containerization", "dockerfile"]),
    SkillDefinition("Kubernetes", "Cloud & DevOps", ["k8s", "kubectl", "helm"]),
    SkillDefinition("Terraform", "Cloud & DevOps", ["hashicorp terraform", "iac", "infrastructure as code"]),
    SkillDefinition("Ansible", "Cloud & DevOps", []),
    SkillDefinition("Linux", "Cloud & DevOps", ["unix", "ubuntu", "centos", "redhat", "debian"]),
    SkillDefinition("CI/CD", "Cloud & DevOps", ["cicd", "ci cd", "continuous integration", "continuous deployment", "jenkins", "github actions", "gitlab ci"]),
    SkillDefinition("Git", "Cloud & DevOps", ["github", "gitlab", "version control"]),

    # Web & Frameworks
    SkillDefinition("Frontend", "Web Frameworks", ["frontend development", "front-end", "client-side development"]),
    SkillDefinition("Backend", "Web Frameworks", ["backend development", "back-end", "server-side development"]),
    SkillDefinition("React", "Web Frameworks", ["react.js", "reactjs", "react native"]),
    SkillDefinition("Node.js", "Web Frameworks", ["nodejs", "node js", "node"]),
    SkillDefinition("FastAPI", "Web Frameworks", ["fast-api"]),
    SkillDefinition("Flask", "Web Frameworks", []),
    SkillDefinition("Django", "Web Frameworks", []),
    SkillDefinition("Spring Boot", "Web Frameworks", ["spring", "spring framework", "spring-boot"]),
    SkillDefinition(".NET", "Web Frameworks", [".net core", "dotnet", "asp.net", "asp.net core", ".net 6", ".net 8"]),
    SkillDefinition("Angular", "Web Frameworks", ["angularjs", "angular 2+"]),
    SkillDefinition("Vue.js", "Web Frameworks", ["vue", "vuejs"]),
    SkillDefinition("Next.js", "Web Frameworks", ["nextjs"]),
    SkillDefinition("Express.js", "Web Frameworks", ["expressjs", "express"]),
    SkillDefinition("HTML/CSS", "Web Frameworks", ["html", "css", "html5", "css3", "sass", "tailwind", "bootstrap"]),
    SkillDefinition("GraphQL", "Web Frameworks", ["apollo graphql"]),
    SkillDefinition("REST API", "Web Frameworks", ["restful api", "rest apis", "rest", "web api"]),

    # AI, ML & Data Science
    SkillDefinition("Machine Learning", "AI & Data", ["ml", "statistical learning", "predictive modeling"]),
    SkillDefinition("Deep Learning", "AI & Data", ["neural networks", "dl", "ann", "cnn", "rnn"]),
    SkillDefinition("PyTorch", "AI & Data", ["torch"]),
    SkillDefinition("TensorFlow", "AI & Data", ["tf", "keras"]),
    SkillDefinition("Scikit-Learn", "AI & Data", ["sklearn", "scikit learn"]),
    SkillDefinition("Pandas", "AI & Data", []),
    SkillDefinition("NumPy", "AI & Data", []),
    SkillDefinition("NLP", "AI & Data", ["natural language processing", "text mining"]),
    SkillDefinition("Computer Vision", "AI & Data", ["cv", "opencv", "image processing"]),
    SkillDefinition("LLMs", "AI & Data", ["large language models", "prompt engineering", "transformers", "huggingface", "langchain"]),
    SkillDefinition("Spark", "AI & Data", ["apache spark", "pyspark"]),
    SkillDefinition("Hadoop", "AI & Data", ["apache hadoop", "mapreduce"]),
    SkillDefinition("Kafka", "AI & Data", ["apache kafka", "kafka streaming"]),
    SkillDefinition("Airflow", "AI & Data", ["apache airflow"]),
    SkillDefinition("Tableau", "AI & Data", ["tableau desktop"]),
    SkillDefinition("Power BI", "AI & Data", ["powerbi", "power-bi"]),

    # QA & Testing
    SkillDefinition("Testing", "Testing & QA", ["software testing", "test automation", "qa testing", "quality assurance"]),
    SkillDefinition("Selenium", "Testing & QA", ["selenium webdriver"]),
    SkillDefinition("Playwright", "Testing & QA", []),
    SkillDefinition("Cypress", "Testing & QA", []),
    SkillDefinition("JUnit", "Testing & QA", []),
    SkillDefinition("PyTest", "Testing & QA", ["pytest"]),
    SkillDefinition("Postman", "Testing & QA", ["postman api"]),
    SkillDefinition("JMeter", "Testing & QA", ["apache jmeter"]),

    # Security & Mobile
    SkillDefinition("Android", "Mobile & Systems", ["android sdk", "android development"]),
    SkillDefinition("iOS", "Mobile & Systems", ["swiftui", "ios development"]),
    SkillDefinition("Cybersecurity", "Security", ["infosec", "network security", "penetration testing", "vulnerability assessment"]),
]

# Quick lookup by canonical name (lowercase)
SKILL_CATALOG_BY_NAME: Dict[str, SkillDefinition] = {
    s.canonical_name.lower(): s for s in RAW_SKILLS_CATALOG
}

def is_blacklisted_term(term: str) -> bool:
    """Returns True if the term is an unqualified stopword or non-skill word."""
    norm = term.strip().lower()
    return norm in NON_SKILL_BLACKLIST


def find_skills_in_text(text: str) -> List[Tuple[str, str, int, int]]:
    """
    Finds all canonical skills present in the given text using boundary-aware regexes.
    Returns:
        List of tuples: (canonical_name, matched_text, start_index, end_index)
    """
    if not text:
        return []

    # Exclude Java matching if it's explicitly JavaScript
    found = []
    
    for skill_def in RAW_SKILLS_CATALOG:
        for match in skill_def.regex.finditer(text):
            matched_str = match.group(0)
            start, end = match.start(), match.end()

            # Guard against Java matching inside JavaScript
            if skill_def.canonical_name == "Java":
                # Check if followed immediately by Script
                rest = text[end:end+10].lower()
                if rest.startswith("script"):
                    continue
                # Check if preceded by script or similar
                prefix = text[max(0, start-10):start].lower()
                if "script" in prefix:
                    continue

            # Verify matched string is not an explicit non-skill stop term
            if is_blacklisted_term(matched_str):
                continue

            found.append((skill_def.canonical_name, matched_str, start, end))

    # Deduplicate overlapping matches by prioritizing the longer or more specific one
    # E.g. JavaScript over Java; Scikit-Learn over Learn; etc.
    found.sort(key=lambda x: (x[2], -(x[3] - x[2])))
    non_overlapping = []
    last_end = -1

    for item in found:
        name, matched_str, start, end = item
        if start >= last_end:
            non_overlapping.append(item)
            last_end = end
        else:
            # Overlap: keep the longer span if it already exists or replaces
            pass

    return non_overlapping
