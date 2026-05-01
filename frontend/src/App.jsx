import { useState } from 'react';
import FileUpload from './components/FileUpload';
import QueryInterface from './components/QueryInterface';
import KnowledgeGraphView from './components/KnowledgeGraphView';
import SystemStatus from './components/SystemStatus';
import './App.css';

function App() {
  const [activeView, setActiveView] = useState('query');
  const [refreshKG, setRefreshKG] = useState(0);

  const handleIngestComplete = () => {
    setRefreshKG((prev) => prev + 1);
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <h1>Multi-Modal Graph RAG</h1>
          <p className="subtitle">Retrieval Augmented Generation with Knowledge Graph</p>
        </div>
        <nav className="nav-tabs">
          <button className={`nav-tab ${activeView === 'query' ? 'active' : ''}`} onClick={() => setActiveView('query')}>
            Query
          </button>
          <button className={`nav-tab ${activeView === 'ingest' ? 'active' : ''}`} onClick={() => setActiveView('ingest')}>
            Ingest
          </button>
          <button className={`nav-tab ${activeView === 'graph' ? 'active' : ''}`} onClick={() => setActiveView('graph')}>
            Knowledge Graph
          </button>
        </nav>
      </header>

      <SystemStatus />

      <main className="app-main">
        {activeView === 'ingest' && (
          <section className="section">
            <h2>Ingest Documents</h2>
            <p className="section-desc">Upload files or paste text to build your multi-modal knowledge base.</p>
            <FileUpload onIngestComplete={handleIngestComplete} />
          </section>
        )}

        {activeView === 'query' && (
          <section className="section">
            <h2>Query Knowledge Base</h2>
            <p className="section-desc">Ask questions across text, images, and audio sources.</p>
            <QueryInterface onQueryResult={() => setRefreshKG((p) => p + 1)} />
          </section>
        )}

        {activeView === 'graph' && (
          <section className="section">
            <h2>Knowledge Graph Explorer</h2>
            <p className="section-desc">Visualize entity relationships extracted from ingested documents.</p>
            <KnowledgeGraphView refreshTrigger={refreshKG} />
          </section>
        )}
      </main>

      <footer className="app-footer">
        <p>Multi-Modal Graph RAG System | Deep Learning & Computer Vision Project | RIT Bangalore 2026</p>
      </footer>
    </div>
  );
}

export default App;
