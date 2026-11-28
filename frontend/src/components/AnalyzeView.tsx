import React, { useState } from 'react';
import { Upload, FileText, CheckCircle, AlertTriangle, Sparkles } from 'lucide-react';
import type { PredictionResult } from '../types';

interface AnalyzeViewProps {
  onAnalyze: (resume: string, jd: string) => Promise<PredictionResult>;
  sampleData: { resume: string; job_description: string; role_title: string } | null;
}

export const AnalyzeView: React.FC<AnalyzeViewProps> = ({ onAnalyze, sampleData }) => {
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
    <div className="two-pane-grid">
      {/* LEFT PANE: INPUTS */}
      <div className="card">
        <div className="card-title">
          <span>1. Job & Candidate Input</span>
          {sampleData && (
            <button
              type="button"
              onClick={handleLoadSample}
              className="btn btn-secondary"
              style={{ fontSize: '0.75rem', padding: '4px 10px' }}
            >
              <Sparkles size={14} /> Load Python Sample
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
              Job Description (Plain Text)
            </label>
            <textarea
              id="jd-input"
              className="form-textarea"
              rows={8}
              placeholder="Paste Job Description with technical requirements, experience, and qualifications..."
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              required
            />
          </div>

          {/* PDF Upload Area */}
          <div className="form-group">
            <label className="form-label">Upload Resume (PDF)</label>
            <div
              style={{
                border: '2px dashed var(--border-color)',
                borderRadius: '8px',
                padding: '1rem',
                textAlign: 'center',
                backgroundColor: 'var(--bg-subtle)',
                marginBottom: '0.5rem',
              }}
            >
              <input
                type="file"
                id="pdf-upload-input"
                accept=".pdf"
                style={{ display: 'none' }}
                onChange={handleFileUpload}
              />
              <label
                htmlFor="pdf-upload-input"
                style={{ cursor: 'pointer', display: 'inline-flex', alignItems: 'center', gap: '6px', color: 'var(--brand-primary)', fontWeight: 500 }}
              >
                <Upload size={16} /> Choose PDF or drag here
              </label>
              {isUploading && <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '4px' }}>Extracting text from PDF...</p>}
            </div>

            {uploadWarning && (
              <div className="alert alert-warning" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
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
              rows={10}
              placeholder="Extracted PDF text or pasted plain-text resume..."
              value={resumeText}
              onChange={(e) => setResumeText(e.target.value)}
              required
            />
          </div>

          <button
            type="submit"
            className="btn btn-primary"
            style={{ width: '100%', padding: '0.75rem' }}
            disabled={isAnalyzing || isUploading}
          >
            {isAnalyzing ? 'Evaluating Evidence & Scoring...' : 'Analyze Candidate Suitability'}
          </button>
        </form>
      </div>

      {/* RIGHT PANE: RESULTS & EVIDENCE */}
      <div>
        {result ? (
          <div>
            {/* Top Score Banner */}
            <div className="card" style={{ marginBottom: '1.25rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600 }}>
                    Match Score
                  </div>
                  <div className="metric-box">
                    <span className="metric-val">{result.matching_score}</span>
                    <span className="metric-denom">/ 100</span>
                  </div>
                </div>

                <div style={{ textAlign: 'right' }}>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 600, marginBottom: '4px' }}>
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
                    style={{ fontSize: '0.95rem', padding: '6px 14px' }}
                  >
                    {result.suitability}
                  </span>
                </div>
              </div>

              {/* Policy Override Notice if Triggered */}
              {result.override_applied && (
                <div className="alert alert-warning" style={{ marginTop: '1rem', marginBottom: 0 }}>
                  <strong>Policy Override Applied:</strong> {result.override_reason}
                </div>
              )}

              {/* Grounded Explanation */}
              <div style={{ marginTop: '1rem', paddingTop: '0.75rem', borderTop: '1px solid var(--border-color)', fontSize: '0.9rem' }}>
                <strong>Evidence-Grounded Verdict Explanation:</strong>
                <p style={{ marginTop: '4px', color: 'var(--text-main)', lineHeight: 1.5 }}>
                  {result.explanation}
                </p>
              </div>
            </div>

            {/* Matched Skills */}
            <div className="card" style={{ marginBottom: '1.25rem' }}>
              <div className="card-title">
                <span>Matched Skills (Affirmative Evidence Verified)</span>
                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  {result.matched_skills.length} verified
                </span>
              </div>

              {result.matched_skills.length > 0 ? (
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                  {result.matched_skills.map((skillItem, i) => (
                    <div key={i} className="skill-pill" title={`Evidence: ${skillItem.resume_evidence}`}>
                      <CheckCircle size={14} color="#059669" />
                      <strong>{skillItem.skill}</strong>
                      {skillItem.matched_via && skillItem.matched_via !== skillItem.skill && (
                        <span style={{ fontSize: '0.72rem', color: '#047857', background: '#d1fae5', padding: '1px 5px', borderRadius: '4px', marginLeft: '4px' }}>
                          via {skillItem.matched_via}
                        </span>
                      )}
                      <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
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

            {/* Requirement Evidence Table */}
            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                <span className="card-title" style={{ margin: 0 }}>Requirement Evidence Table</span>
                
                {/* Filter Controls */}
                <div style={{ display: 'flex', gap: '4px', background: 'var(--bg-subtle)', padding: '2px', borderRadius: '6px' }}>
                  <button
                    type="button"
                    className={`nav-tab-btn ${filterType === 'TECHNICAL' ? 'active' : ''}`}
                    style={{ fontSize: '0.75rem', padding: '3px 8px' }}
                    onClick={() => setFilterType('TECHNICAL')}
                  >
                    Technical Only
                  </button>
                  <button
                    type="button"
                    className={`nav-tab-btn ${filterType === 'MANDATORY' ? 'active' : ''}`}
                    style={{ fontSize: '0.75rem', padding: '3px 8px' }}
                    onClick={() => setFilterType('MANDATORY')}
                  >
                    Mandatory
                  </button>
                  <button
                    type="button"
                    className={`nav-tab-btn ${filterType === 'NEEDS_REVIEW' ? 'active' : ''}`}
                    style={{ fontSize: '0.75rem', padding: '3px 8px' }}
                    onClick={() => setFilterType('NEEDS_REVIEW')}
                  >
                    Needs Review
                  </button>
                  <button
                    type="button"
                    className={`nav-tab-btn ${filterType === 'ALL' ? 'active' : ''}`}
                    style={{ fontSize: '0.75rem', padding: '3px 8px' }}
                    onClick={() => setFilterType('ALL')}
                  >
                    All ({result.requirements.length})
                  </button>
                </div>
              </div>

              {filteredRequirements && filteredRequirements.length > 0 ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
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
                          borderRadius: '8px',
                          padding: '0.85rem',
                          backgroundColor: req.status === 'Met' ? 'var(--bg-surface)' : 'var(--bg-primary)',
                        }}
                      >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.5rem', marginBottom: '6px' }}>
                          <div>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                              <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                                {req.req_type} • {req.priority}
                              </span>
                              {((req.matched_items && req.matched_items.length > 0) || (req.missing_items && req.missing_items.length > 0)) && (
                                <span style={{ fontSize: '0.72rem', fontWeight: 600, background: 'var(--bg-subtle)', border: '1px solid var(--border-color)', color: 'var(--text-main)', padding: '1px 6px', borderRadius: '4px' }}>
                                  Target: {(req.matched_items && req.matched_items.length > 0 ? req.matched_items : req.missing_items).join(', ')}
                                </span>
                              )}
                            </div>
                            <div style={{ fontWeight: 600, fontSize: '0.875rem', color: 'var(--text-main)', marginTop: '2px' }}>
                              "{req.requirement_text}"
                            </div>
                          </div>
                          <span className={`status-badge ${statusClass}`}>
                            {req.status}
                          </span>
                        </div>

                        <div style={{ fontSize: '0.825rem', color: 'var(--text-main)', margin: '4px 0' }}>
                          <strong>Assessment:</strong> {req.reason}
                        </div>

                        {req.resume_evidence && req.resume_evidence.length > 0 && (
                          <div style={{ marginTop: '6px', fontSize: '0.8rem', background: 'var(--bg-subtle)', padding: '6px 8px', borderRadius: '4px' }}>
                            <span style={{ fontWeight: 600, color: 'var(--text-muted)' }}>Quoted Resume Evidence:</span>
                            {req.resume_evidence.map((ev, evIdx) => (
                              <div key={evIdx} style={{ fontStyle: 'italic', color: 'var(--text-main)', marginTop: '2px' }}>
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
                <div style={{ textAlign: 'center', padding: '2rem 1rem', color: 'var(--text-muted)' }}>
                  No requirements match the selected filter.
                </div>
              )}
            </div>
          </div>
        ) : (
          /* Empty State */
          <div
            className="card"
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '4rem 2rem',
              textAlign: 'center',
              color: 'var(--text-muted)',
            }}
          >
            <FileText size={48} style={{ opacity: 0.4, marginBottom: '1rem' }} />
            <h3 style={{ fontSize: '1.1rem', color: 'var(--text-main)', marginBottom: '0.5rem' }}>
              No Candidate Evaluated Yet
            </h3>
            <p style={{ fontSize: '0.875rem', maxWidth: '360px', marginBottom: '1.25rem' }}>
              Paste a Job Description and Candidate Resume, or click 'Load Python Sample' on the left to inspect evidence grounding and ML scoring.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};
