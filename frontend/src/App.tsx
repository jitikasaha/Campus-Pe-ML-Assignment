import React, { useState, useEffect } from 'react';
import { AnalyzeView } from './components/AnalyzeView';
import { CompareView } from './components/CompareView';
import { EvaluationView } from './components/EvaluationView';
import type { PredictionResult } from './types';
import { Search, Layers, BarChart2 } from 'lucide-react';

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
        <div>
          <h1 className="brand-title">MatchLens</h1>
          <p className="brand-tagline">
            Intelligent Candidate-Job Suitability & Evidence Engine • Local Offline Inference
          </p>
        </div>

        {/* Tab Navigation */}
        <nav className="nav-tabs" role="tablist">
          <button
            role="tab"
            aria-selected={activeTab === 'ANALYZE'}
            className={`nav-tab-btn ${activeTab === 'ANALYZE' ? 'active' : ''}`}
            onClick={() => setActiveTab('ANALYZE')}
          >
            <Search size={15} style={{ marginRight: '6px', verticalAlign: 'text-bottom' }} />
            Candidate Analysis
          </button>
          <button
            role="tab"
            aria-selected={activeTab === 'COMPARE'}
            className={`nav-tab-btn ${activeTab === 'COMPARE' ? 'active' : ''}`}
            onClick={() => setActiveTab('COMPARE')}
          >
            <Layers size={15} style={{ marginRight: '6px', verticalAlign: 'text-bottom' }} />
            Compare Evidence View
          </button>
          <button
            role="tab"
            aria-selected={activeTab === 'EVALUATION'}
            className={`nav-tab-btn ${activeTab === 'EVALUATION' ? 'active' : ''}`}
            onClick={() => setActiveTab('EVALUATION')}
          >
            <BarChart2 size={15} style={{ marginRight: '6px', verticalAlign: 'text-bottom' }} />
            Model Evaluation & Benchmarks
          </button>
        </nav>
      </header>

      {/* Main Content Body */}
      <main>
        {activeTab === 'ANALYZE' && (
          <AnalyzeView onAnalyze={handleAnalyze} sampleData={sampleData} />
        )}
        {activeTab === 'COMPARE' && <CompareView />}
        {activeTab === 'EVALUATION' && <EvaluationView />}
      </main>

      <footer style={{ marginTop: 'auto', paddingTop: '2rem', borderTop: '1px solid var(--border-color)', fontSize: '0.8rem', color: 'var(--text-muted)', display: 'flex', justifyContent: 'space-between' }}>
        <span>MatchLens v1.0.0 • CampusPe Technical Assessment</span>
        <span>Runs 100% locally offline • No external API calls</span>
      </footer>
    </div>
  );
};

export default App;
