import React, { useState, useEffect } from 'react';
import type { BenchmarkData } from '../types';

export const EvaluationView: React.FC = () => {
  const [benchmark, setBenchmark] = useState<BenchmarkData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/api/benchmark')
      .then((r) => {
        if (!r.ok) throw new Error('Failed to load benchmark results');
        return r.json();
      })
      .then((data) => {
        setBenchmark(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>Loading benchmark metrics...</div>;
  }

  if (error || !benchmark) {
    return (
      <div className="alert alert-error">
        {error || 'Benchmark metrics unavailable. Ensure training has completed.'}
      </div>
    );
  }

  const { split_summary, model_comparison, ablation_study, held_out_evaluation, latency_benchmark } = benchmark;

  return (
    <div>
      {/* Top Overview Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
        <div className="card">
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>
            Locked Test Macro F1
          </div>
          <div style={{ fontSize: '1.75rem', fontWeight: 700, color: '#16a34a', marginTop: '4px' }}>
            {model_comparison['gradient_boosting']?.test_macro_f1.toFixed(4) || 'N/A'}
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Gradient Boosting (Selected)</div>
        </div>

        <div className="card">
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>
            False Suitable Rate
          </div>
          <div style={{ fontSize: '1.75rem', fontWeight: 700, color: '#2563eb', marginTop: '4px' }}>
            {(model_comparison['gradient_boosting']?.false_suitable_rate * 100).toFixed(1)}%
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
            Denominator: {model_comparison['gradient_boosting']?.false_suitable_fraction}
          </div>
        </div>

        <div className="card">
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>
            Held-Out Domain F1
          </div>
          <div style={{ fontSize: '1.75rem', fontWeight: 700, color: '#9333ea', marginTop: '4px' }}>
            {held_out_evaluation.macro_f1.toFixed(4)}
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Mobile & Security ({held_out_evaluation.sample_count} pairs)</div>
        </div>

        <div className="card">
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>
            Median Inference Latency
          </div>
          <div style={{ fontSize: '1.75rem', fontWeight: 700, color: '#0f172a', marginTop: '4px' }}>
            {latency_benchmark.median_ms} <span style={{ fontSize: '1rem', color: 'var(--text-muted)' }}>ms</span>
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Local CPU (Offline, 100 iters)</div>
        </div>
      </div>

      {/* Model Comparison Table */}
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <h3 className="card-title">Model Comparison (Locked Test Set)</h3>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
          Split size: <strong>{split_summary.train_pairs}</strong> train, <strong>{split_summary.val_pairs}</strong> val, <strong>{split_summary.test_pairs}</strong> test, and <strong>{split_summary.held_out_pairs}</strong> held-out.
        </p>

        <div style={{ overflowX: 'auto' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Model Architecture</th>
                <th>Val Macro F1</th>
                <th>Test Macro F1</th>
                <th>False Suitable Rate</th>
                <th>False Suitable Fraction</th>
                <th>Generalization Assessment</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(model_comparison).map(([key, info]) => {
                const isSelected = key === 'gradient_boosting';
                return (
                  <tr key={key} style={{ backgroundColor: isSelected ? 'var(--bg-subtle)' : 'transparent', fontWeight: isSelected ? 600 : 400 }}>
                    <td>
                      {info.name} {isSelected && <span className="badge badge-suitable" style={{ marginLeft: '6px' }}>Selected</span>}
                    </td>
                    <td>{info.val_macro_f1 !== undefined ? info.val_macro_f1.toFixed(4) : 'N/A'}</td>
                    <td><strong>{info.test_macro_f1.toFixed(4)}</strong></td>
                    <td>{(info.false_suitable_rate * 100).toFixed(1)}%</td>
                    <td><code>{info.false_suitable_fraction}</code></td>
                    <td style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                      {key === 'baseline' ? 'Fails on Hard Negatives with high text overlap' : isSelected ? 'Highest test accuracy with 0% False Suitable' : 'Competitive generalization'}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Two Column Grid for Ablation & Held-Out */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginBottom: '1.5rem' }}>
        {/* Ablation Study */}
        <div className="card">
          <h3 className="card-title">Feature Ablation Study</h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
            {ablation_study.description}
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', fontSize: '0.85rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border-color)' }}>
              <span>Full Model Macro F1:</span>
              <strong>{ablation_study.full_model_macro_f1.toFixed(4)}</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border-color)' }}>
              <span>Ablated Model Macro F1:</span>
              <strong>{ablation_study.ablated_model_macro_f1.toFixed(4)}</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border-color)' }}>
              <span>Performance Drop:</span>
              <strong style={{ color: '#dc2626' }}>{ablation_study.macro_f1_delta.toFixed(4)}</strong>
            </div>
          </div>
        </div>

        {/* Held-Out Generalization */}
        <div className="card">
          <h3 className="card-title">Out-of-Domain Generalization</h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
            Evaluated on strictly withheld role family: <strong>{held_out_evaluation.role_family}</strong>.
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', fontSize: '0.85rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border-color)' }}>
              <span>Withheld Sample Count:</span>
              <strong>{held_out_evaluation.sample_count} pairs</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border-color)' }}>
              <span>Out-of-Domain Macro F1:</span>
              <strong style={{ color: '#16a34a' }}>{held_out_evaluation.macro_f1.toFixed(4)}</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border-color)' }}>
              <span>False Suitable Rate:</span>
              <strong>{(held_out_evaluation.false_suitable_rate * 100).toFixed(1)}%</strong>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
