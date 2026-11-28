import React, { useState, useEffect } from 'react';
import type { CompareResultItem } from '../types';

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
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <h2 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '0.5rem' }}>
          Compare Evidence View: 3 Experience Variants
        </h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '1rem', lineHeight: 1.5 }}>
          This view evaluates the <strong>exact same candidate profile and job description</strong> across three
          variants of a single experience sentence. Every result is computed <strong>live through the local prediction
          pipeline</strong>—demonstrating our strict distinction between unverified tenure and confirmed shortfalls.
        </p>

        <div style={{ background: 'var(--bg-subtle)', padding: '0.85rem', borderRadius: '8px', fontSize: '0.85rem' }}>
          <strong>Job Requirement</strong>: <em>"Minimum 3 years of hands-on SQL experience is required."</em>
        </div>
      </div>

      {error && (
        <div className="alert alert-error">
          {error}
        </div>
      )}

      {loading ? (
        <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
          Running pipeline across all 3 variants...
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.25rem' }}>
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
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                  <span style={{ fontWeight: 700, fontSize: '0.95rem' }}>{item.label}</span>
                  <span className={`badge ${badgeClass}`}>{item.suitability}</span>
                </div>

                {/* Injected Sentence Box */}
                <div style={{ background: 'var(--bg-subtle)', border: '1px solid var(--border-color)', borderRadius: '6px', padding: '0.75rem', marginBottom: '0.85rem', fontSize: '0.85rem' }}>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', marginBottom: '2px' }}>
                    Injected Experience Sentence:
                  </div>
                  <div style={{ fontStyle: 'italic', color: 'var(--text-main)' }}>
                    "{item.experience_sentence}"
                  </div>
                </div>

                {/* Status Indicator */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.5rem 0', borderBottom: '1px solid var(--border-color)', marginBottom: '0.75rem' }}>
                  <span style={{ fontSize: '0.825rem', color: 'var(--text-muted)' }}>Experience Status:</span>
                  <span className={`status-badge ${statusClass}`}>{item.experience_status}</span>
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.5rem 0', borderBottom: '1px solid var(--border-color)', marginBottom: '0.75rem' }}>
                  <span style={{ fontSize: '0.825rem', color: 'var(--text-muted)' }}>Calculated Match Score:</span>
                  <span style={{ fontWeight: 700, fontSize: '1.1rem' }}>{item.matching_score}/100</span>
                </div>

                {/* Grounding Reason */}
                <div style={{ fontSize: '0.825rem', color: 'var(--text-main)', marginTop: 'auto', paddingTop: '0.5rem' }}>
                  <strong>Pipeline Reason:</strong> {item.experience_reason}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
