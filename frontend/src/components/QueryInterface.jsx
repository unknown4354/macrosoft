import { useState } from 'react';
import { queryRAG } from '../services/api';

const MODALITY_OPTIONS = [
  { value: 'text', label: 'Text', icon: '📝' },
  { value: 'pdf', label: 'PDF', icon: '📄' },
  { value: 'image', label: 'Images', icon: '🖼️' },
  { value: 'audio', label: 'Audio', icon: '🎵' },
  { value: 'document', label: 'Documents', icon: '📑' },
];

export default function QueryInterface({ onQueryResult }) {
  const [query, setQuery] = useState('');
  const [modalities, setModalities] = useState(['text', 'pdf', 'image']);
  const [topK, setTopK] = useState(5);
  const [useReranker, setUseReranker] = useState(true);
  const [useKG, setUseKG] = useState(true);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const toggleModality = (mod) => {
    setModalities((prev) =>
      prev.includes(mod) ? prev.filter((m) => m !== mod) : [...prev, mod]
    );
  };

  const handleQuery = async () => {
    if (!query.trim() || modalities.length === 0) return;
    setLoading(true);
    setError(null);
    try {
      const res = await queryRAG(query, modalities, topK, useReranker, useKG);
      setResult(res);
      if (onQueryResult) onQueryResult(res);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    }
    setLoading(false);
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleQuery();
    }
  };

  return (
    <div className="query-section">
      <div className="query-input-group">
        <textarea
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question about your ingested documents..."
          rows={3}
          className="query-input"
        />
        <button onClick={handleQuery} disabled={loading || !query.trim()} className="btn-primary query-btn">
          {loading ? '🔍 Searching...' : '🔍 Query'}
        </button>
      </div>

      <div className="query-options">
        <div className="modality-selector">
          <label>Search in:</label>
          <div className="modality-chips">
            {MODALITY_OPTIONS.map((opt) => (
              <button
                key={opt.value}
                className={`chip ${modalities.includes(opt.value) ? 'active' : ''}`}
                onClick={() => toggleModality(opt.value)}
              >
                {opt.icon} {opt.label}
              </button>
            ))}
          </div>
        </div>
        <div className="query-controls">
          <label>
            Top-K: <input type="number" min={1} max={20} value={topK} onChange={(e) => setTopK(Number(e.target.value))} />
          </label>
          <label className="toggle-label">
            <input type="checkbox" checked={useReranker} onChange={() => setUseReranker(!useReranker)} />
            Reranker
          </label>
          <label className="toggle-label">
            <input type="checkbox" checked={useKG} onChange={() => setUseKG(!useKG)} />
            Knowledge Graph
          </label>
        </div>
      </div>

      {error && <div className="error-box">Error: {error}</div>}

      {result && (
        <div className="result-section">
          <div className="answer-box">
            <h3>Answer</h3>
            <div className="answer-content">{result.answer}</div>
            <div className="modalities-used">
              Modalities: {result.modalities_used.map((m) => (
                <span key={m} className="mod-badge">{m}</span>
              ))}
            </div>
          </div>

          {result.sources && result.sources.length > 0 && (
            <div className="sources-box">
              <h3>Sources ({result.sources.length})</h3>
              {result.sources.map((s, i) => (
                <div key={i} className="source-card">
                  <div className="source-header">
                    <span className="source-mod">{s.modality}</span>
                    <span className="source-name">{s.source}</span>
                    <span className="source-score">Score: {s.score}</span>
                  </div>
                  <p className="source-preview">{s.preview}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
