import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { ingestFile, ingestText } from '../services/api';

const ACCEPTED_TYPES = {
  'application/pdf': ['.pdf'],
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
  'text/plain': ['.txt', '.md', '.csv'],
  'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp'],
  'audio/*': ['.wav', '.mp3', '.flac', '.ogg'],
};

export default function FileUpload({ onIngestComplete }) {
  const [uploading, setUploading] = useState(false);
  const [results, setResults] = useState([]);
  const [textInput, setTextInput] = useState('');
  const [activeTab, setActiveTab] = useState('file');

  const onDrop = useCallback(async (acceptedFiles) => {
    setUploading(true);
    const newResults = [];
    for (const file of acceptedFiles) {
      try {
        const result = await ingestFile(file);
        newResults.push({ file: file.name, status: 'success', ...result });
      } catch (err) {
        newResults.push({ file: file.name, status: 'error', message: err.response?.data?.detail || err.message });
      }
    }
    setResults(newResults);
    setUploading(false);
    if (onIngestComplete) onIngestComplete();
  }, [onIngestComplete]);

  const handleTextSubmit = async () => {
    if (!textInput.trim()) return;
    setUploading(true);
    try {
      const result = await ingestText(textInput);
      setResults([{ file: 'Text Input', status: 'success', ...result }]);
      setTextInput('');
    } catch (err) {
      setResults([{ file: 'Text Input', status: 'error', message: err.message }]);
    }
    setUploading(false);
    if (onIngestComplete) onIngestComplete();
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_TYPES,
    maxSize: 50 * 1024 * 1024,
  });

  return (
    <div className="upload-section">
      <div className="tab-bar">
        <button className={`tab ${activeTab === 'file' ? 'active' : ''}`} onClick={() => setActiveTab('file')}>
          Upload Files
        </button>
        <button className={`tab ${activeTab === 'text' ? 'active' : ''}`} onClick={() => setActiveTab('text')}>
          Paste Text
        </button>
      </div>

      {activeTab === 'file' ? (
        <div {...getRootProps()} className={`dropzone ${isDragActive ? 'active' : ''}`}>
          <input {...getInputProps()} />
          <div className="dropzone-content">
            <span className="dropzone-icon">📁</span>
            {isDragActive ? (
              <p>Drop files here...</p>
            ) : (
              <>
                <p>Drag & drop files here, or click to select</p>
                <span className="supported">PDF, DOCX, TXT, Images (PNG/JPG), Audio (WAV/MP3)</span>
              </>
            )}
          </div>
        </div>
      ) : (
        <div className="text-input-area">
          <textarea
            value={textInput}
            onChange={(e) => setTextInput(e.target.value)}
            placeholder="Paste or type text content to add to the knowledge base..."
            rows={6}
          />
          <button onClick={handleTextSubmit} disabled={uploading || !textInput.trim()} className="btn-primary">
            {uploading ? 'Processing...' : 'Ingest Text'}
          </button>
        </div>
      )}

      {uploading && <div className="loading-bar"><div className="loading-progress" /></div>}

      {results.length > 0 && (
        <div className="results-list">
          {results.map((r, i) => (
            <div key={i} className={`result-item ${r.status}`}>
              <span className="result-icon">{r.status === 'success' ? '✅' : '❌'}</span>
              <div>
                <strong>{r.file}</strong>
                {r.status === 'success' ? (
                  <span className="result-meta"> — {r.modality} | {r.chunks_created} chunks</span>
                ) : (
                  <span className="result-meta error"> — {r.message}</span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
