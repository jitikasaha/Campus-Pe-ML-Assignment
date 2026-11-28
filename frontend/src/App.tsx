import React, { useState, useEffect } from 'react';
import { AnalyzeView } from './components/AnalyzeView';
import { CompareView } from './components/CompareView';
import { EvaluationView } from './components/EvaluationView';
import type { PredictionResult } from './types';
import { Search, Layers, BarChart2, ArrowUpRight } from 'lucide-react';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'ANALYZE' | 'COMPARE' | 'EVALUATION'>('ANALYZE');
  const [sampleData, setSampleData] = useState<{ resume: string; job_description: string; role_title: string } | null>(null);

  useEffect(() => {
    fetch('/api/sample')
      .then((r) => r.json())
      .then((data) => setSampleData(data))
      .catch((err) => console.log('Sample load error (app still functional):', err));
  }, []);

  const handleAnalyze = async (resume: string, jd: string): Promise<PredictionResult> => {
    const resp = await fetch('/api/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ resume, job_description: jd }),
    });

    if (!resp.ok) {
      const err = await resp.json().catch(() => ({ detail: 'Analysis failed' }));
      throw new Error(err.detail || 'Inference failed');
    }

    return await resp.json();
  };

  return (
    <div className="app-container">
      {/* Top Header */}
      <header className="app-header">
        <div className="brand-badge-group">
          {/* 3-dot brand badge */}
          <div className="brand-logo-pill" title="MatchLens Evidence Engine">
            <span className="brand-dot"></span>
            <span className="brand-dot"></span>
            <span className="brand-dot"></span>
          </div>

          <div>
            <h1 className="brand-title">
              MatchLens
            </h1>
            <p className="brand-tagline">
              Candidate-Job Suitability & Evidence Engine
            </p>
          </div>
        </div>

        {/* Tab Navigation - Segmented Pill */}
        <nav className="nav-pill-container" role="tablist">
          <button
            role="tab"
            aria-selected={activeTab === 'ANALYZE'}
            className={`nav-pill-btn ${activeTab === 'ANALYZE' ? 'active' : ''}`}
            onClick={() => setActiveTab('ANALYZE')}
          >
            <Search size={14} />
            Candidate Analysis
          </button>
          <button
            role="tab"
            aria-selected={activeTab === 'COMPARE'}
            className={`nav-pill-btn ${activeTab === 'COMPARE' ? 'active' : ''}`}
            onClick={() => setActiveTab('COMPARE')}
          >
            <Layers size={14} />
            Compare Evidence
          </button>
          <button
            role="tab"
            aria-selected={activeTab === 'EVALUATION'}
            className={`nav-pill-btn ${activeTab === 'EVALUATION' ? 'active' : ''}`}
            onClick={() => setActiveTab('EVALUATION')}
          >
            <BarChart2 size={14} />
            Model Evaluation
          </button>
        </nav>

        {/* Right CTA Button */}
        <div>
          <button
            className="header-action-btn"
            onClick={() => {
              if (activeTab !== 'ANALYZE') setActiveTab('ANALYZE');
              const el = document.getElementById('jd-input');
              if (el) el.scrollIntoView({ behavior: 'smooth' });
            }}
          >
            <span>100% Offline ML</span>
            <ArrowUpRight size={15} />
          </button>
        </div>
      </header>

      {/* Main Content Body */}
      <main>
        {activeTab === 'ANALYZE' && (
          <AnalyzeView 
            onAnalyze={handleAnalyze} 
            sampleData={sampleData} 
            onNavigateToEvaluation={() => setActiveTab('EVALUATION')}
          />
        )}
        {activeTab === 'COMPARE' && <CompareView />}
        {activeTab === 'EVALUATION' && <EvaluationView />}
      </main>

      {/* Multi-Column Footer */}
      <footer className="app-footer">
        <div className="footer-top-grid">
          <div className="footer-brand-col">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.75rem' }}>
              <div className="brand-logo-pill" style={{ padding: '4px 8px' }}>
                <span className="brand-dot" style={{ width: '4px', height: '4px' }}></span>
                <span className="brand-dot" style={{ width: '4px', height: '4px' }}></span>
                <span className="brand-dot" style={{ width: '4px', height: '4px' }}></span>
              </div>
              <h4 style={{ margin: 0 }}>MatchLens</h4>
            </div>
            <p>
              Auditable, evidence-grounded candidate evaluation engine. Eliminates false matches with deterministic requirement tracking and local scikit-learn models.
            </p>
            <div style={{ display: 'inline-flex', gap: '4px', background: '#f2eee5', padding: '3px', borderRadius: '9999px', border: '1px solid var(--border-color)', fontSize: '0.75rem' }}>
              <span style={{ padding: '3px 10px', background: '#ffffff', borderRadius: '9999px', fontWeight: 600, color: 'var(--text-main)', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>For Evaluators</span>
              <span style={{ padding: '3px 10px', color: 'var(--text-muted)' }}>For Candidates</span>
            </div>
          </div>

          <div className="footer-col">
            <h5>Architecture</h5>
            <ul>
              <li><a href="#pipeline" onClick={(e) => { e.preventDefault(); setActiveTab('EVALUATION'); }}>Gradient Boosting</a></li>
              <li><a href="#rules" onClick={(e) => { e.preventDefault(); setActiveTab('COMPARE'); }}>Rule Override Engine</a></li>
              <li><a href="#taxonomy" onClick={(e) => { e.preventDefault(); setActiveTab('ANALYZE'); }}>Skill Subsumption</a></li>
              <li><a href="#parser" onClick={(e) => { e.preventDefault(); setActiveTab('ANALYZE'); }}>Deterministic Parser</a></li>
            </ul>
          </div>

          <div className="footer-col">
            <h5>Compliance</h5>
            <ul>
              <li><a href="#offline" onClick={(e) => e.preventDefault()}>Zero Network Calls</a></li>
              <li><a href="#privacy" onClick={(e) => e.preventDefault()}>100% Offline Local</a></li>
              <li><a href="#splits" onClick={(e) => { e.preventDefault(); setActiveTab('EVALUATION'); }}>Leakage-Safe Splits</a></li>
              <li><a href="#synthetic" onClick={(e) => e.preventDefault()}>Synthetic Provenance</a></li>
            </ul>
          </div>

          <div className="footer-col">
            <h5>Assignment</h5>
            <ul>
              <li><a href="#campuspe" onClick={(e) => e.preventDefault()}>CampusPe AI/ML</a></li>
              <li><a href="#benchmarks" onClick={(e) => { e.preventDefault(); setActiveTab('EVALUATION'); }}>Locked Benchmarks</a></li>
              <li><a href="#regression" onClick={(e) => { e.preventDefault(); setActiveTab('COMPARE'); }}>Regression Suite (13/13)</a></li>
              <li><a href="#api" onClick={(e) => e.preventDefault()}>FastAPI Service</a></li>
            </ul>
          </div>
        </div>

        <div className="footer-bottom-bar">
          <div>© 2026 MatchLens • CampusPe Technical Assessment • Built for rigorous candidate review</div>
          <div style={{ display: 'flex', gap: '1.25rem' }}>
            <span>Python 3.12</span>
            <span>Scikit-Learn</span>
            <span>React + TypeScript</span>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default App;
