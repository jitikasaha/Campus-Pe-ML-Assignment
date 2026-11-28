"""Feature extraction pipeline transforming resume-JD pairs into numeric ML feature vectors."""
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from ..requirements.extractor import extract_requirements_from_jd
from ..evidence.assessor import assess_candidate_evidence
from ..config import (
    PRIORITY_MANDATORY,
    PRIORITY_PREFERRED,
    STATUS_MET,
    STATUS_CONFIRMED_SHORTFALL,
    STATUS_UNVERIFIED,
    STATUS_NOT_MET,
    TYPE_EXPERIENCE,
    TYPE_QUALIFICATION
)

FEATURE_NAMES = [
    "mandatory_coverage",        # Ratio of mandatory requirements met
    "preferred_coverage",        # Ratio of preferred requirements met
    "mandatory_shortfall_count", # Count of confirmed mandatory shortfalls
    "mandatory_unverified_count",# Count of unverified mandatory requirements
    "experience_years_ratio",    # Candidate tenure / required tenure
    "qualification_match",       # 1.0 met, 0.5 in-progress, 0.0 missing
    "coursework_only_flag",      # 1.0 if only academic coursework
    "negated_skills_count",      # Count of negated requirements
    "matched_skills_count",      # Number of matched skills
    "tfidf_cosine_sim",          # TF-IDF cosine similarity
]

FEATURE_NAMES_ABLATED = [
    # Ablation: Removing mandatory requirement evidence features
    "preferred_coverage",
    "experience_years_ratio",
    "qualification_match",
    "coursework_only_flag",
    "matched_skills_count",
    "tfidf_cosine_sim",
]


class FeatureExtractor:
    """
    Extracts structured, interpretable evidence features and document similarity.
    Fits TF-IDF vectorizer strictly on training data to prevent leakage.
    """
    def __init__(self, vectorizer: Optional[TfidfVectorizer] = None):
        self.vectorizer = vectorizer or TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=500,
            stop_words="english"
        )
        self.is_fitted = False

    def fit(self, training_resumes: List[str], training_jds: List[str]):
        """Fits TF-IDF vectorizer only on training texts."""
        corpus = training_resumes + training_jds
        self.vectorizer.fit(corpus)
        self.is_fitted = True

    def extract_single_pair(
        self,
        resume_text: str,
        jd_text: str
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Extracts feature vector for a single (resume, JD) pair.
        Returns:
            feature_vector (1D np.ndarray of shape [num_features])
            assessment_result_dict
        """
        requirements = extract_requirements_from_jd(jd_text)
        assessment = assess_candidate_evidence(requirements, resume_text, jd_text)

        # 1. Mandatory & Preferred requirement stats
        mand_reqs = [r for r in assessment.individual_assessments if r.priority == PRIORITY_MANDATORY]
        pref_reqs = [r for r in assessment.individual_assessments if r.priority == PRIORITY_PREFERRED]

        mand_met = sum(1 for r in mand_reqs if r.status == STATUS_MET)
        mand_shortfall = sum(1 for r in mand_reqs if r.status == STATUS_CONFIRMED_SHORTFALL)
        mand_unverified = sum(1 for r in mand_reqs if r.status == STATUS_UNVERIFIED)

        pref_met = sum(1 for r in pref_reqs if r.status == STATUS_MET)

        mand_cov = (mand_met / len(mand_reqs)) if mand_reqs else 1.0
        pref_cov = (pref_met / len(pref_reqs)) if pref_reqs else 0.5

        # 2. Experience stats
        exp_reqs = [r for r in assessment.individual_assessments if r.req_type == TYPE_EXPERIENCE]
        if exp_reqs:
            req_yrs = exp_reqs[0].duration_found_years or 0.0
            # Calculate ratio against first experience requirement
            for r in requirements:
                if r.req_type == TYPE_EXPERIENCE and r.min_years:
                    exp_ratio = min(2.0, (assessment.experience_assessment.get("overall_years") or 0.0) / r.min_years)
                    break
            else:
                exp_ratio = 1.0
        else:
            exp_ratio = 1.0

        # 3. Qualification match
        qual_reqs = [r for r in assessment.individual_assessments if r.req_type == TYPE_QUALIFICATION]
        if qual_reqs:
            q_status = qual_reqs[0].status
            if q_status == STATUS_MET:
                qual_match = 1.0
            elif q_status in [STATUS_CONFIRMED_SHORTFALL, STATUS_UNVERIFIED]:
                qual_match = 0.5
            else:
                qual_match = 0.0
        else:
            qual_match = 1.0

        # 4. Negations and Coursework flags
        negated_count = 0
        coursework_flag = 0.0
        for r in assessment.individual_assessments:
            for quote in r.resume_evidence:
                if "no professional" in quote.lower() or "not experienced" in quote.lower():
                    negated_count += 1
                if "coursework" in quote.lower() or "introductory" in quote.lower():
                    coursework_flag = 1.0

        # 5. Matched skills count
        matched_count = len(assessment.matched_skills)

        # 6. TF-IDF Cosine Similarity
        if self.is_fitted:
            v_res = self.vectorizer.transform([resume_text])
            v_jd = self.vectorizer.transform([jd_text])
            cos_sim = float(cosine_similarity(v_res, v_jd)[0][0])
        else:
            cos_sim = 0.0

        features = np.array([
            mand_cov,
            pref_cov,
            float(mand_shortfall),
            float(mand_unverified),
            float(exp_ratio),
            float(qual_match),
            float(coursework_flag),
            float(negated_count),
            float(matched_count),
            float(cos_sim)
        ], dtype=np.float32)

        return features, assessment.to_dict()

    def transform_dataset(
        self,
        dataset: List[Dict[str, Any]],
        ablate_mandatory: bool = False
    ) -> Tuple[np.ndarray, np.ndarray, List[Dict[str, Any]]]:
        """
        Transforms list of dataset records into feature matrix X and target vector y.
        """
        X_list = []
        y_list = []
        details_list = []

        label_map = {"Unsuitable": 0, "Partially Suitable": 1, "Suitable": 2}

        for record in dataset:
            feats, details = self.extract_single_pair(
                record["resume"],
                record["job_description"]
            )
            if ablate_mandatory:
                # Remove mandatory coverage features: indices 0, 2, 3, 7
                # Keep indices: 1, 4, 5, 6, 8, 9
                feats = feats[[1, 4, 5, 6, 8, 9]]

            X_list.append(feats)
            y_list.append(label_map[record["label"]])
            details_list.append(details)

        return np.array(X_list, dtype=np.float32), np.array(y_list, dtype=np.int64), details_list

