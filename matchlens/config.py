"""Configuration constants and paths for MatchLens."""
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
PLOTS_DIR = BASE_DIR / "plots"
DOCS_DIR = BASE_DIR / "docs"

MODEL_ARTIFACT_PATH = MODELS_DIR / "matchlens_model.joblib"
MODEL_METADATA_PATH = MODELS_DIR / "model_metadata.json"
BENCHMARK_RESULTS_PATH = DATA_DIR / "benchmark_results.json"

# Suitability Labels
SUITABLE = "Suitable"
PARTIALLY_SUITABLE = "Partially Suitable"
UNSUITABLE = "Unsuitable"
SUITABILITY_LABELS = [UNSUITABLE, PARTIALLY_SUITABLE, SUITABLE]

# Requirement Priorities
PRIORITY_MANDATORY = "Mandatory"
PRIORITY_PREFERRED = "Preferred"
PRIORITY_UNSPECIFIED = "Unspecified"

# Requirement Types
TYPE_SKILL = "Named Skill"
TYPE_EXPERIENCE = "Experience"
TYPE_QUALIFICATION = "Qualification"
TYPE_LOCATION = "Location"
TYPE_OTHER = "Other Condition"

# Assessment Statuses
STATUS_MET = "Met"
STATUS_CONFIRMED_SHORTFALL = "Confirmed Shortfall"
STATUS_UNVERIFIED = "Unverified"
STATUS_NOT_MET = "Not Met"
STATUS_PARTIALLY_MET = "Partially Met"

# Vocabulary Metadata
SKILL_VOCAB_VERSION = "2026.1.0"

# Stop Words / Non-Skill blacklist (These must NEVER be populated as skills)
NON_SKILL_BLACKLIST = {
    "bengaluru", "bangalore", "mumbai", "delhi", "hyderabad", "pune", "chennai", "remote", "hybrid", "onsite",
    "hands-on", "hands on", "strong", "experience", "preferred", "fast-paced", "fast paced",
    "team player", "passionate", "good", "excellent", "work", "responsibilities", "skills",
    "requirements", "qualification", "qualifications", "candidate", "role", "job", "opportunity",
    "hiring", "looking for", "location", "years", "month", "months", "demonstrated", "proven",
    "ability", "track record", "solid", "deep", "understanding", "knowledge", "communication",
    "problem solving", "critical thinking", "self starter", "proactive", "flexible", "collaborative"
}

