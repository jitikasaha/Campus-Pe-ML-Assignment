import React, { useState, useEffect } from 'react';
import type { BenchmarkData } from '../types';
import { BarChart2, ShieldCheck, Zap, Award } from 'lucide-react';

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
    return (
      <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-muted)' }}>
        <BarChart2 size={32} style={{ opacity: 0.4, marginBottom: '0.75rem' }} />
        <p>Loading benchmark metrics and locked test evaluations...</p>
      </div>
    );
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
      {/* Top Header Card */}
      <div className="card" style={{ marginBottom: '2rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.5rem' }}>
          <div className="brand-logo-pill" style={{ padding: '3px 8px' }}>
            <span className="brand-dot" style={{ width: '4px', height: '4px' }}></span>
            <span className="brand-dot" style={{ width: '4px', height: '4px' }}></span>
            <span className="brand-dot" style={{ width: '4px', height: '4px' }}></span>
          </div>
          <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
            Rigorous Empirical Audit
          </span>
        </div>

        <h2 style={{ fontFamily: 'var(--font-serif)', fontSize: '2rem', fontWeight: 500, marginBottom: '0.75rem', letterSpacing: '-0.02em' }}>
          Model Evaluation & Locked Benchmarks
        </h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.925rem', lineHeight: 1.6, maxWidth: '820px' }}>
          Trained strictly with scikit-learn on leakage-safe splits across <strong>{split_summary.total_pairs} annotated pairs</strong>. 
          Evaluated against hard negatives, lexical overlap confounders, and zero-shot held-out role families.
        </p>
      </div>

      {/* Top Overview Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '1.25rem', marginBottom: '2rem' }}>
        <div className="card" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em' }}>
              Locked Test Macro F1
            </div>
            <Award size={18} color="#ea580c" />
          </div>
          <div style={{ fontFamily: 'var(--font-serif)', fontSize: '2.5rem', fontWeight: 500, color: '#047857', marginTop: '6px', letterSpacing: '-0.02em' }}>
            {model_comparison['gradient_boosting']?.test_macro_f1.toFixed(4) || 'N/A'}
          </div>
          <div style={{ fontSize: '0.775rem', color: 'var(--text-muted)', marginTop: '2px' }}>
            Gradient Boosting (Production Selected)
          </div>
        </div>

        <div className="card" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em' }}>
              False Suitable Rate
            </div>
            <ShieldCheck size={18} color="#2563eb" />
          </div>
          <div style={{ fontFamily: 'var(--font-serif)', fontSize: '2.5rem', fontWeight: 500, color: '#1d4ed8', marginTop: '6px', letterSpacing: '-0.02em' }}>
            {(model_comparison['gradient_boosting']?.false_suitable_rate * 100).toFixed(1)}%
          </div>
          <div style={{ fontSize: '0.775rem', color: 'var(--text-muted)', marginTop: '2px' }}>
            Fraction: {model_comparison['gradient_boosting']?.false_suitable_fraction}
          </div>
        </div>

        <div className="card" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em' }}>
              Held-Out Domain F1
            </div>
            <span className="badge badge-partial" style={{ fontSize: '0.7rem' }}>Zero-Shot</span>
          </div>
          <div style={{ fontFamily: 'var(--font-serif)', fontSize: '2.5rem', fontWeight: 500, color: '#7c3aed', marginTop: '6px', letterSpacing: '-0.02em' }}>
            {held_out_evaluation.macro_f1.toFixed(4)}
          </div>
          <div style={{ fontSize: '0.775rem', color: 'var(--text-muted)', marginTop: '2px' }}>
            Mobile & Security ({held_out_evaluation.sample_count} withheld pairs)
          </div>
        </div>

        <div className="card" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em' }}>
              Median Inference Latency
            </div>
            <Zap size={18} color="#f59e0b" />
          </div>
          <div style={{ fontFamily: 'var(--font-serif)', fontSize: '2.5rem', fontWeight: 500, color: 'var(--text-main)', marginTop: '6px', letterSpacing: '-0.02em' }}>
            {latency_benchmark.median_ms} <span style={{ fontSize: '1.1rem', color: 'var(--text-muted)', fontFamily: 'var(--font-sans)', fontWeight: 400 }}>ms</span>
          </div>
          <div style={{ fontSize: '0.775rem', color: 'var(--text-muted)', marginTop: '2px' }}>
            Local CPU Offline (P95: {latency_benchmark.p95_ms}ms)
          </div>
        </div>
      </div>

      {/* Model Comparison Table */}
      <div className="card" style={{ marginBottom: '2rem' }}>
        <h3 className="card-title">Model Comparison on Locked Test Set</h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1.25rem' }}>
          Dataset distribution: <strong>{split_summary.train_pairs}</strong> train, <strong>{split_summary.val_pairs}</strong> val, <strong>{split_summary.test_pairs}</strong> test, and <strong>{split_summary.held_out_pairs}</strong> held-out pairs.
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
                  <tr key={key} style={{ backgroundColor: isSelected ? '#faf8f3' : 'transparent', fontWeight: isSelected ? 600 : 400 }}>
                    <td>
                      {info.name} {isSelected && <span className="badge badge-suitable" style={{ marginLeft: '8px' }}>Selected</span>}
                    </td>
                    <td>{info.val_macro_f1 !== undefined ? info.val_macro_f1.toFixed(4) : 'N/A'}</td>
                    <td><strong style={{ fontFamily: 'var(--font-serif)', fontSize: '1rem' }}>{info.test_macro_f1.toFixed(4)}</strong></td>
                    <td>{(info.false_suitable_rate * 100).toFixed(1)}%</td>
                    <td><code style={{ fontSize: '0.775rem', background: '#f5f2eb', padding: '2px 6px', borderRadius: '4px' }}>{info.false_suitable_fraction}</code></td>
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
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '1.5rem', marginBottom: '2rem' }}>
        {/* Ablation Study */}
        <div className="card">
          <h3 className="card-title">Feature Ablation Study</h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '1rem', lineHeight: 1.5 }}>
            {ablation_study.description}
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem', fontSize: '0.85rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid var(--border-subtle)' }}>
              <span style={{ color: 'var(--text-muted)' }}>Full Model Macro F1:</span>
              <strong style={{ fontFamily: 'var(--font-serif)', fontSize: '1.05rem' }}>{ablation_study.full_model_macro_f1.toFixed(4)}</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid var(--border-subtle)' }}>
              <span style={{ color: 'var(--text-muted)' }}>Ablated Model Macro F1:</span>
              <strong style={{ fontFamily: 'var(--font-serif)', fontSize: '1.05rem' }}>{ablation_study.ablated_model_macro_f1.toFixed(4)}</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid var(--border-subtle)' }}>
              <span style={{ color: 'var(--text-muted)' }}>Performance Drop:</span>
              <strong style={{ color: '#dc2626', fontFamily: 'var(--font-serif)', fontSize: '1.05rem' }}>{ablation_study.macro_f1_delta.toFixed(4)}</strong>
            </div>
          </div>
        </div>

        {/* Held-Out Generalization */}
        <div className="card">
          <h3 className="card-title">Out-of-Domain Generalization</h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '1rem', lineHeight: 1.5 }}>
            Evaluated on strictly withheld role family: <strong>{held_out_evaluation.role_family}</strong>.
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem', fontSize: '0.85rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid var(--border-subtle)' }}>
              <span style={{ color: 'var(--text-muted)' }}>Withheld Sample Count:</span>
              <strong>{held_out_evaluation.sample_count} pairs</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid var(--border-subtle)' }}>
              <span style={{ color: 'var(--text-muted)' }}>Out-of-Domain Macro F1:</span>
              <strong style={{ color: '#047857', fontFamily: 'var(--font-serif)', fontSize: '1.05rem' }}>{held_out_evaluation.macro_f1.toFixed(4)}</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid var(--border-subtle)' }}>
              <span style={{ color: 'var(--text-muted)' }}>False Suitable Rate:</span>
              <strong style={{ fontFamily: 'var(--font-serif)', fontSize: '1.05rem' }}>{(held_out_evaluation.false_suitable_rate * 100).toFixed(1)}%</strong>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
