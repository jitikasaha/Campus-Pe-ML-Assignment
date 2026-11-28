import React, { useState } from 'react';
import { Upload, FileText, AlertTriangle, Sparkles, ArrowUpRight, Check } from 'lucide-react';
import type { PredictionResult } from '../types';

interface AnalyzeViewProps {
  onAnalyze: (resume: string, jd: string) => Promise<PredictionResult>;
  sampleData: { resume: string; job_description: string; role_title: string } | null;
  onNavigateToEvaluation?: () => void;
}

export const AnalyzeView: React.FC<AnalyzeViewProps> = ({ 
  onAnalyze, 
  sampleData,
  onNavigateToEvaluation 
}) => {
  const [jobDescription, setJobDescription] = useState('');
  const [resumeText, setResumeText] = useState('');
  const [uploadWarning, setUploadWarning] = useState<string | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [filterType, setFilterType] = useState<'TECHNICAL' | 'ALL' | 'MANDATORY' | 'NEEDS_REVIEW'>('TECHNICAL');

  const handleLoadSample = () => {
    if (sampleData) {
      setJobDescription(sampleData.job_description);
      setResumeText(sampleData.resume);
      setUploadWarning(null);
      setErrorMsg(null);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setErrorMsg('Please upload a valid .pdf file.');
      return;
    }

    setIsUploading(true);
    setUploadWarning(null);
    setErrorMsg(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const resp = await fetch('/api/upload-pdf', {
        method: 'POST',
        body: formData,
      });

      if (!resp.ok) {
        const errJson = await resp.json().catch(() => ({ detail: 'Failed to upload PDF' }));
        throw new Error(errJson.detail || 'Failed to upload PDF');
      }

      const data = await resp.json();
      setResumeText(data.text);
      if (data.is_scanned_or_empty) {
        setUploadWarning(data.warning || 'Scanned or image-only PDF detected without extractable text layer. Please use text paste mode or an OCR-processed PDF.');
      }
    } catch (err: any) {
      setErrorMsg(err.message || 'Error parsing PDF. Please paste plain text directly.');
    } finally {
      setIsUploading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!jobDescription.trim() || !resumeText.trim()) {
      setErrorMsg('Please provide both a Job Description and a Candidate Resume.');
      return;
    }

    setErrorMsg(null);
    setIsAnalyzing(true);
    try {
      const pred = await onAnalyze(resumeText, jobDescription);
      setResult(pred);
    } catch (err: any) {
      setErrorMsg(err.message || 'Analysis failed. Both inputs have been preserved.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const scrollToInput = () => {
    const el = document.getElementById('jd-input');
    if (el) el.scrollIntoView({ behavior: 'smooth' });
  };

  const filteredRequirements = result?.requirements.filter((req) => {
    if (filterType === 'TECHNICAL') {
      return req.req_type === 'Named Skill' || req.req_type === 'Experience' || req.req_type === 'Qualification';
    }
    if (filterType === 'MANDATORY') return req.priority === 'Mandatory';
    if (filterType === 'NEEDS_REVIEW') {
      return req.status === 'Confirmed Shortfall' || req.status === 'Unverified' || req.status === 'Not Met';
    }
    return true;
  });

  return (
    <div>
      {/* HERO SECTION */}
      <section className="hero-section">
        <div>
          <div className="hero-badge">
            <span className="hero-badge-dot"></span>
            <span>100% Offline Local ML • CampusPe Assessment</span>
          </div>

          <h2 className="hero-title">
            Your candidate evaluation has an <em>evidence engine</em> now.
          </h2>

          <p className="hero-subtitle">
            Deterministic requirement extraction, strict experience & skill grounding, 
            and local scikit-learn models that evaluate what actually matters—without 
            external API latency, leakage, or unverified hallucinations.
          </p>

          <div className="hero-actions">
            <button className="pill-btn-dark" onClick={scrollToInput}>
              <span>Analyze Candidate</span>
              <ArrowUpRight size={16} />
            </button>

            {onNavigateToEvaluation && (
              <button className="pill-btn-outline" onClick={onNavigateToEvaluation}>
                <span>View Model Benchmarks</span>
              </button>
            )}
          </div>
        </div>

        {/* Hero Illustration / Art Card */}
        <div className="hero-art-card">
          <div className="hero-art-badge">
            Evidence Engine v1.0
          </div>

          {/* SVG Artwork depicting Recruiter & Candidate at Match Table with Watercolor Glow */}
          <svg
            viewBox="0 0 460 280"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            style={{ width: '100%', height: 'auto', maxHeight: '260px' }}
          >
            {/* Soft Warm Watercolor Glow */}
            <ellipse cx="230" cy="140" rx="190" ry="110" fill="#fef3c7" opacity="0.65" />
            <ellipse cx="210" cy="130" rx="140" ry="80" fill="#fed7aa" opacity="0.45" />

            {/* Conference / Meeting Table */}
            <path
              d="M70 195 L390 195 L415 225 L45 225 Z"
              fill="#ece7dc"
              stroke="#d6cfc2"
              strokeWidth="1.5"
            />
            {/* Table Legs */}
            <line x1="110" y1="225" x2="105" y2="265" stroke="#a8a29e" strokeWidth="4" strokeLinecap="round" />
            <line x1="350" y1="225" x2="355" y2="265" stroke="#a8a29e" strokeWidth="4" strokeLinecap="round" />

            {/* Recruiter (Left Figure) */}
            <g transform="translate(10, 0)">
              {/* Head */}
              <circle cx="120" cy="100" r="24" fill="#292524" />
              {/* Body */}
              <path
                d="M85 195 C85 145 155 145 155 195 Z"
                fill="#3f3f46"
              />
              {/* Laptop on desk */}
              <rect x="145" y="172" width="46" height="23" rx="2" fill="#71717a" stroke="#27272a" strokeWidth="1" />
              <path d="M140 195 L196 195 L192 192 L144 192 Z" fill="#a1a1aa" />
            </g>

            {/* Candidate (Right Figure) */}
            <g transform="translate(-10, 0)">
              {/* Head */}
              <circle cx="340" cy="100" r="24" fill="#d97706" />
              {/* Body */}
              <path
                d="M305 195 C305 145 375 145 375 195 Z"
                fill="#52525b"
              />
              {/* Resume / Portfolio Sheet on desk */}
              <rect x="270" y="180" width="36" height="28" rx="2" fill="#ffffff" stroke="#cbd5e1" strokeWidth="1" />
              <line x1="275" y1="187" x2="295" y2="187" stroke="#94a3b8" strokeWidth="1.5" />
              <line x1="275" y1="193" x2="300" y2="193" stroke="#94a3b8" strokeWidth="1.5" />
              <line x1="275" y1="199" x2="290" y2="199" stroke="#94a3b8" strokeWidth="1.5" />
            </g>

            {/* Central Evaluation / Match Card Floating between them */}
            <g transform="translate(180, 75)">
              <rect
                x="0"
                y="0"
                width="100"
                height="115"
                rx="10"
                fill="#ffffff"
                stroke="#e2e8f0"
                strokeWidth="1.5"
                filter="drop-shadow(0 8px 16px rgba(0,0,0,0.06))"
              />
              {/* Top Card Badge */}
              <rect x="15" y="12" width="70" height="14" rx="7" fill="#ecfdf5" />
              <text x="50" y="22" textAnchor="middle" fill="#047857" fontSize="8" fontWeight="700" fontFamily="sans-serif">
                MATCH 94%
              </text>

              {/* Requirement Check Rows */}
              <circle cx="22" cy="42" r="6" fill="#ecfdf5" stroke="#10b981" strokeWidth="1.5" />
              <path d="M19 42 L21 44 L25 40" stroke="#059669" strokeWidth="1.5" strokeLinecap="round" />
              <rect x="34" y="39" width="50" height="6" rx="3" fill="#e2e8f0" />

              <circle cx="22" cy="62" r="6" fill="#ecfdf5" stroke="#10b981" strokeWidth="1.5" />
              <path d="M19 62 L21 64 L25 60" stroke="#059669" strokeWidth="1.5" strokeLinecap="round" />
              <rect x="34" y="59" width="44" height="6" rx="3" fill="#e2e8f0" />

              <circle cx="22" cy="82" r="6" fill="#fef3c7" stroke="#f59e0b" strokeWidth="1.5" />
              <circle cx="22" cy="82" r="2" fill="#d97706" />
              <rect x="34" y="79" width="38" height="6" rx="3" fill="#e2e8f0" />

              {/* Bottom Stamp */}
              <text x="50" y="105" textAnchor="middle" fill="#94a3b8" fontSize="6.5" fontWeight="600" fontFamily="sans-serif">
                GROUNDED EVIDENCE
              </text>
            </g>

            {/* Sparkles / Accents */}
            <circle cx="170" cy="50" r="3" fill="#ea580c" opacity="0.7" />
            <circle cx="295" cy="45" r="2.5" fill="#10b981" opacity="0.7" />
            <circle cx="230" cy="40" r="2" fill="#f59e0b" opacity="0.6" />
          </svg>
        </div>
      </section>

      {/* TWO PANE ANALYSIS WORKSPACE */}
      <div className="two-pane-grid">
        {/* LEFT PANE: INPUTS */}
        <div className="card">
          <div className="card-title">
            <span>Job & Candidate Input</span>
            {sampleData && (
              <button
                type="button"
                onClick={handleLoadSample}
                className="btn btn-secondary"
                style={{ fontSize: '0.775rem', padding: '5px 12px' }}
              >
                <Sparkles size={14} color="#ea580c" /> 
                <span>Load Sample</span>
              </button>
            )}
          </div>

          {errorMsg && (
            <div className="alert alert-error" role="alert">
              {errorMsg}
            </div>
          )}

          <form onSubmit={handleSubmit}>
            {/* Job Description Textarea */}
            <div className="form-group">
              <label className="form-label" htmlFor="jd-input">
                Job Description (Plain Text Requirements)
              </label>
              <textarea
                id="jd-input"
                className="form-textarea"
                rows={7}
                placeholder="Paste Job Description with required technical skills, mandatory experience tenure, and degree qualifications..."
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                required
              />
            </div>

            {/* PDF Upload Dropzone */}
            <div className="form-group">
              <label className="form-label">Upload Resume (PDF File)</label>
              <div className="pdf-dropzone">
                <input
                  type="file"
                  id="pdf-upload-input"
                  accept=".pdf"
                  style={{ display: 'none' }}
                  onChange={handleFileUpload}
                />
                <label
                  htmlFor="pdf-upload-input"
                  style={{ 
                    cursor: 'pointer', 
                    display: 'inline-flex', 
                    alignItems: 'center', 
                    gap: '8px', 
                    color: 'var(--text-main)', 
                    fontWeight: 600,
                    fontSize: '0.875rem' 
                  }}
                >
                  <Upload size={18} color="#ea580c" /> 
                  <span>Choose PDF file or drag & drop</span>
                </label>
                {isUploading && (
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '6px' }}>
                    Extracting text from PDF (PyPDF / pdfplumber)...
                  </p>
                )}
              </div>

              {uploadWarning && (
                <div className="alert alert-warning" style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '0.75rem' }}>
                  <AlertTriangle size={18} />
                  <div>
                    <strong>Notice:</strong> {uploadWarning}
                  </div>
                </div>
              )}
            </div>

            {/* Editable Resume Text Preview */}
            <div className="form-group">
              <label className="form-label" htmlFor="resume-input">
                Candidate Resume (Editable Text Preview / Paste)
              </label>
              <textarea
                id="resume-input"
                className="form-textarea"
                rows={9}
                placeholder="Extracted PDF text or pasted resume content..."
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
                required
              />
            </div>

            <button
              type="submit"
              className="btn btn-primary"
              style={{ width: '100%', padding: '0.85rem' }}
              disabled={isAnalyzing || isUploading}
            >
              {isAnalyzing ? (
                <span>Evaluating Evidence & Running Models...</span>
              ) : (
                <>
                  <span>Analyze Candidate Suitability</span>
                  <ArrowUpRight size={16} />
                </>
              )}
            </button>
          </form>
        </div>

        {/* RIGHT PANE: RESULTS & EVIDENCE */}
        <div>
          {result ? (
            <div>
              {/* Top Score Banner Card */}
              <div className="card" style={{ marginBottom: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <div style={{ fontSize: '0.775rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600, letterSpacing: '0.04em' }}>
                      Overall Match Score
                    </div>
                    <div className="metric-box" style={{ marginTop: '4px' }}>
                      <span className="metric-val">{result.matching_score}</span>
                      <span className="metric-denom">/ 100</span>
                    </div>
                  </div>

                  <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: '0.775rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600, letterSpacing: '0.04em', marginBottom: '6px' }}>
                      Assessed Verdict
                    </div>
                    <span
                      className={`badge ${
                        result.suitability === 'Suitable'
                          ? 'badge-suitable'
                          : result.suitability === 'Partially Suitable'
                          ? 'badge-partial'
                          : 'badge-unsuitable'
                      }`}
                      style={{ fontSize: '0.95rem', padding: '6px 16px' }}
                    >
                      {result.suitability}
                    </span>
                  </div>
                </div>

                {/* Policy Override Notice if Triggered */}
                {result.override_applied && (
                  <div className="alert alert-warning" style={{ marginTop: '1.25rem', marginBottom: 0 }}>
                    <strong>Policy Override Applied:</strong> {result.override_reason}
                  </div>
                )}

                {/* Grounded Explanation */}
                <div style={{ marginTop: '1.25rem', paddingTop: '1rem', borderTop: '1px solid var(--border-color)', fontSize: '0.875rem' }}>
                  <div style={{ fontWeight: 600, color: 'var(--text-main)', marginBottom: '4px' }}>
                    Evidence-Grounded Verdict Explanation:
                  </div>
                  <p style={{ color: 'var(--text-muted)', lineHeight: 1.6 }}>
                    {result.explanation}
                  </p>
                </div>
              </div>

              {/* Matched Skills Card */}
              <div className="card" style={{ marginBottom: '1.5rem' }}>
                <div className="card-title">
                  <span>Matched Skills (Affirmative Evidence Verified)</span>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontFamily: 'var(--font-sans)', fontWeight: 500 }}>
                    {result.matched_skills.length} verified
                  </span>
                </div>

                {result.matched_skills.length > 0 ? (
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                    {result.matched_skills.map((skillItem, i) => (
                      <div key={i} className="skill-pill" title={`Evidence: ${skillItem.resume_evidence}`}>
                        <Check size={14} color="#059669" strokeWidth={2.5} />
                        <strong>{skillItem.skill}</strong>
                        {skillItem.matched_via && skillItem.matched_via !== skillItem.skill && (
                          <span style={{ fontSize: '0.72rem', color: '#047857', background: '#d1fae5', padding: '1px 6px', borderRadius: '9999px', marginLeft: '2px' }}>
                            via {skillItem.matched_via}
                          </span>
                        )}
                        <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                          ({skillItem.category})
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                    No concrete named skills satisfied all three affirmative evidence conditions.
                  </p>
                )}
              </div>

              {/* Requirement Evidence Table Card */}
              <div className="card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.75rem' }}>
                  <span className="card-title" style={{ margin: 0 }}>Requirement Evidence Table</span>
                  
                  {/* Filter Controls */}
                  <div className="nav-pill-container" style={{ padding: '3px' }}>
                    <button
                      type="button"
                      className={`nav-pill-btn ${filterType === 'TECHNICAL' ? 'active' : ''}`}
                      style={{ fontSize: '0.775rem', padding: '4px 12px' }}
                      onClick={() => setFilterType('TECHNICAL')}
                    >
                      Technical
                    </button>
                    <button
                      type="button"
                      className={`nav-pill-btn ${filterType === 'MANDATORY' ? 'active' : ''}`}
                      style={{ fontSize: '0.775rem', padding: '4px 12px' }}
                      onClick={() => setFilterType('MANDATORY')}
                    >
                      Mandatory
                    </button>
                    <button
                      type="button"
                      className={`nav-pill-btn ${filterType === 'NEEDS_REVIEW' ? 'active' : ''}`}
                      style={{ fontSize: '0.775rem', padding: '4px 12px' }}
                      onClick={() => setFilterType('NEEDS_REVIEW')}
                    >
                      Needs Review
                    </button>
                    <button
                      type="button"
                      className={`nav-pill-btn ${filterType === 'ALL' ? 'active' : ''}`}
                      style={{ fontSize: '0.775rem', padding: '4px 12px' }}
                      onClick={() => setFilterType('ALL')}
                    >
                      All ({result.requirements.length})
                    </button>
                  </div>
                </div>

                {filteredRequirements && filteredRequirements.length > 0 ? (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
                    {filteredRequirements.map((req, idx) => {
                      const statusClass =
                        req.status === 'Met'
                          ? 'status-met'
                          : req.status === 'Confirmed Shortfall'
                          ? 'status-shortfall'
                          : req.status === 'Unverified'
                          ? 'status-unverified'
                          : 'status-notmet';

                      return (
                        <div
                          key={idx}
                          style={{
                            border: '1px solid var(--border-color)',
                            borderRadius: '12px',
                            padding: '1rem',
                            backgroundColor: req.status === 'Met' ? '#ffffff' : '#faf8f3',
                            transition: 'border-color 0.15s ease',
                          }}
                        >
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.75rem', marginBottom: '8px' }}>
                            <div>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                                <span style={{ fontSize: '0.725rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                                  {req.req_type} • {req.priority}
                                </span>
                                {((req.matched_items && req.matched_items.length > 0) || (req.missing_items && req.missing_items.length > 0)) && (
                                  <span style={{ fontSize: '0.72rem', fontWeight: 600, background: '#f5f2eb', border: '1px solid var(--border-color)', color: 'var(--text-main)', padding: '2px 8px', borderRadius: '9999px' }}>
                                    Target: {(req.matched_items && req.matched_items.length > 0 ? req.matched_items : req.missing_items).join(', ')}
                                  </span>
                                )}
                              </div>
                              <div style={{ fontWeight: 600, fontSize: '0.9rem', color: 'var(--text-main)', marginTop: '4px' }}>
                                "{req.requirement_text}"
                              </div>
                            </div>
                            <span className={`status-badge ${statusClass}`}>
                              {req.status}
                            </span>
                          </div>

                          <div style={{ fontSize: '0.825rem', color: 'var(--text-main)', margin: '6px 0' }}>
                            <strong>Assessment:</strong> {req.reason}
                          </div>

                          {req.resume_evidence && req.resume_evidence.length > 0 && (
                            <div style={{ marginTop: '8px', fontSize: '0.8rem', background: '#f5f2eb', border: '1px solid var(--border-color)', padding: '8px 10px', borderRadius: '8px' }}>
                              <span style={{ fontWeight: 600, color: 'var(--text-muted)' }}>Quoted Resume Evidence:</span>
                              {req.resume_evidence.map((ev, evIdx) => (
                                <div key={evIdx} style={{ fontStyle: 'italic', color: 'var(--text-main)', marginTop: '3px' }}>
                                  "{ev}"
                                </div>
                              ))}
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                ) : (
                  <div style={{ textAlign: 'center', padding: '2.5rem 1rem', color: 'var(--text-muted)' }}>
                    No requirements match the selected filter.
                  </div>
                )}
              </div>
            </div>
          ) : (
            /* Empty State Card */
            <div
              className="card"
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                padding: '4.5rem 2rem',
                textAlign: 'center',
                color: 'var(--text-muted)',
              }}
            >
              <div style={{ width: '56px', height: '56px', borderRadius: '50%', background: '#f5f2eb', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '1.25rem' }}>
                <FileText size={28} color="#a8a29e" />
              </div>
              <h3 style={{ fontFamily: 'var(--font-serif)', fontSize: '1.35rem', color: 'var(--text-main)', marginBottom: '0.5rem', fontWeight: 500 }}>
                No Candidate Evaluated Yet
              </h3>
              <p style={{ fontSize: '0.875rem', maxWidth: '380px', marginBottom: '1.5rem', lineHeight: 1.6 }}>
                Paste a Job Description and Candidate Resume, or click 'Load Sample' on the left to inspect evidence grounding and ML scoring.
              </p>
              <button 
                type="button" 
                onClick={handleLoadSample}
                className="btn btn-secondary"
                style={{ fontSize: '0.85rem' }}
              >
                <Sparkles size={14} color="#ea580c" />
                <span>Try Sample Candidate</span>
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
