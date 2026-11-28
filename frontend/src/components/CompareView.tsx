import React, { useState, useEffect } from 'react';
import type { CompareResultItem } from '../types';
import { Layers, CheckCircle2, AlertOctagon, HelpCircle } from 'lucide-react';

export const CompareView: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<CompareResultItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  const defaultJD = (
    "Role: Senior SQL Database Engineer. Location: Bengaluru.\n" +
    "Requirements:\n" +
    "- Minimum 3 years of hands-on SQL experience is required.\n" +
    "- Experience with PostgreSQL or MySQL is mandatory.\n" +
    "- Bachelor's degree in Computer Science or related quantitative field."
  );

  const baseResume = (
    "Candidate: Sameer Sen | Bengaluru\n" +
    "Education: Bachelor's Degree in Computer Science, 2021.\n" +
    "Skills: SQL, PostgreSQL, Python."
  );

  const variants = [
    {
      id: "var_1",
      label: "Variant 1: Duration Missing",
      experience_sentence: "Worked on complex SQL queries and database reports in PostgreSQL."
    },
    {
      id: "var_2",
      label: "Variant 2: Explicit Shortfall",
      experience_sentence: "Built SQL dashboards and schemas for 18 months in production."
    },
    {
      id: "var_3",
      label: "Variant 3: Meeting Requirement",
      experience_sentence: "Senior Engineer with 4 years of hands-on SQL database development."
    }
  ];

  const runLiveComparison = async () => {
    setLoading(true);
    setError(null);
    try {
      const resp = await fetch('/api/compare', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          job_description: defaultJD,
          base_resume: baseResume,
          variants: variants
        })
      });

      if (!resp.ok) {
        throw new Error('Failed to run live comparison');
      }

      const data = await resp.json();
      setResults(data.results);
    } catch (err: any) {
      setError(err.message || 'Error running comparison pipeline');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runLiveComparison();
  }, []);

  return (
    <div>
      {/* Overview Top Card */}
      <div className="card" style={{ marginBottom: '2rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.5rem' }}>
          <div className="brand-logo-pill" style={{ padding: '3px 8px' }}>
            <span className="brand-dot" style={{ width: '4px', height: '4px' }}></span>
            <span className="brand-dot" style={{ width: '4px', height: '4px' }}></span>
            <span className="brand-dot" style={{ width: '4px', height: '4px' }}></span>
          </div>
          <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
            Live Pipeline Regression
          </span>
        </div>

        <h2 style={{ fontFamily: 'var(--font-serif)', fontSize: '2rem', fontWeight: 500, marginBottom: '0.75rem', letterSpacing: '-0.02em' }}>
          Compare Evidence View: 3 Experience Variants
        </h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.925rem', marginBottom: '1.25rem', lineHeight: 1.6, maxWidth: '800px' }}>
          This view evaluates the <strong>exact same candidate profile and job description</strong> across three
          variants of a single experience sentence. Every result is computed <strong>live through the local prediction
          pipeline</strong>—demonstrating our strict distinction between unverified tenure and confirmed shortfalls.
        </p>

        <div style={{ background: '#f5f2eb', border: '1px solid var(--border-color)', padding: '1rem 1.25rem', borderRadius: '12px', fontSize: '0.875rem' }}>
          <span style={{ fontWeight: 600, color: 'var(--text-main)' }}>Target Job Requirement: </span>
          <em style={{ color: '#44403c' }}>"Minimum 3 years of hands-on SQL experience is required."</em>
        </div>
      </div>

      {error && (
        <div className="alert alert-error">
          {error}
        </div>
      )}

      {loading ? (
        <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-muted)' }}>
          <Layers size={32} style={{ opacity: 0.4, marginBottom: '0.75rem' }} />
          <p>Running local prediction pipeline across all 3 variants...</p>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
          {results.map((item, idx) => {
            const isMet = item.experience_status === 'Met';
            const isShortfall = item.experience_status === 'Confirmed Shortfall';

            const statusClass = isMet
              ? 'status-met'
              : isShortfall
              ? 'status-shortfall'
              : 'status-unverified';

            const badgeClass =
              item.suitability === 'Suitable'
                ? 'badge-suitable'
                : item.suitability === 'Partially Suitable'
                ? 'badge-partial'
                : 'badge-unsuitable';

            return (
              <div key={idx} className="card" style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                  <span style={{ fontFamily: 'var(--font-serif)', fontWeight: 500, fontSize: '1.2rem', color: 'var(--text-main)' }}>
                    {item.label}
                  </span>
                  <span className={`badge ${badgeClass}`}>{item.suitability}</span>
                </div>

                {/* Injected Sentence Box */}
                <div style={{ background: '#fdfcf9', border: '1px solid var(--border-color)', borderRadius: '10px', padding: '0.85rem 1rem', marginBottom: '1.25rem', fontSize: '0.85rem' }}>
                  <div style={{ fontSize: '0.725rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em', marginBottom: '4px' }}>
                    Injected Resume Sentence:
                  </div>
                  <div style={{ fontStyle: 'italic', color: 'var(--text-main)', lineHeight: 1.5 }}>
                    "{item.experience_sentence}"
                  </div>
                </div>

                {/* Status Indicator */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.65rem 0', borderBottom: '1px solid var(--border-subtle)', marginBottom: '0.5rem' }}>
                  <span style={{ fontSize: '0.825rem', color: 'var(--text-muted)' }}>Experience Status:</span>
                  <span className={`status-badge ${statusClass}`} style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                    {isMet ? <CheckCircle2 size={12} /> : isShortfall ? <AlertOctagon size={12} /> : <HelpCircle size={12} />}
                    {item.experience_status}
                  </span>
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.65rem 0', borderBottom: '1px solid var(--border-subtle)', marginBottom: '1rem' }}>
                  <span style={{ fontSize: '0.825rem', color: 'var(--text-muted)' }}>Calculated Match Score:</span>
                  <span style={{ fontFamily: 'var(--font-serif)', fontWeight: 500, fontSize: '1.35rem', color: 'var(--text-main)' }}>
                    {item.matching_score} <span style={{ fontSize: '0.9rem', color: 'var(--text-muted)', fontFamily: 'var(--font-sans)' }}>/ 100</span>
                  </span>
                </div>

                {/* Grounding Reason */}
                <div style={{ fontSize: '0.825rem', color: 'var(--text-main)', marginTop: 'auto', paddingTop: '0.75rem', lineHeight: 1.5 }}>
                  <strong style={{ color: 'var(--text-main)' }}>Pipeline Assessment:</strong> {item.experience_reason}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
