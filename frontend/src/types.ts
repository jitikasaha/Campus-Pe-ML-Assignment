export interface MatchedSkill {
  skill: string;
  matched_via?: string;
  category: string;
  jd_snippet: string;
  resume_evidence: string;
}

export interface MissingMandatory {
  requirement_id: string;
  requirement_text: string;
  req_type: string;
  priority: string;
  status: string;
  reason: string;
}

export interface IndividualRequirement {
  requirement_id: string;
  requirement_text: string;
  req_type: string;
  priority: string;
  status: 'Met' | 'Confirmed Shortfall' | 'Unverified' | 'Not Met' | 'Partially Met';
  reason: string;
  matched_items: string[];
  missing_items: string[];
  jd_snippet: string;
  resume_evidence: string[];
  is_alternative_satisfied: boolean;
  duration_found_years: number | null;
  shortfall_years: number | null;
}

export interface PredictionResult {
  matching_score: number;
  suitability: 'Suitable' | 'Partially Suitable' | 'Unsuitable';
  matched_skills: MatchedSkill[];
  missing_mandatory_requirements: MissingMandatory[];
  experience_assessment: {
    overall_years: number | null;
    skill_durations: Record<string, number>;
    notes: string[];
  };
  qualification_assessment: {
    highest_degree: string | null;
    is_in_progress: boolean;
    degrees: Array<{ degree: string; snippet: string; is_in_progress: boolean }>;
  };
  requirements: IndividualRequirement[];
  explanation: string;
  override_applied: boolean;
  pre_override_verdict: string | null;
  override_reason: string | null;
  confidence_probabilities: Record<string, number>;
  document_similarity: number;
}

export interface CompareResultItem {
  variant_id: string;
  label: string;
  experience_sentence: string;
  experience_status: string;
  experience_reason: string;
  matching_score: number;
  suitability: string;
  explanation: string;
  override_applied: boolean;
  override_reason: string | null;
}

export interface BenchmarkData {
  split_summary: {
    train_pairs: number;
    val_pairs: number;
    test_pairs: number;
    held_out_pairs: number;
    total_pairs: number;
  };
  model_comparison: Record<string, {
    name: string;
    val_macro_f1?: number;
    test_macro_f1: number;
    false_suitable_rate: number;
    false_suitable_fraction: string;
    metrics: {
      macro_f1: number;
      confusion_matrix: number[][];
      per_class: Record<string, { precision: number; recall: number; f1: number }>;
    };
  }>;
  ablation_study: {
    description: string;
    full_model_macro_f1: number;
    ablated_model_macro_f1: number;
    macro_f1_delta: number;
    full_false_suitable_rate: number;
    ablated_false_suitable_rate: number;
  };
  held_out_evaluation: {
    role_family: string;
    sample_count: number;
    macro_f1: number;
    false_suitable_rate: number;
  };
  latency_benchmark: {
    median_ms: number;
    p95_ms: number;
    iterations: number;
    measurement_conditions: string;
  };
}

