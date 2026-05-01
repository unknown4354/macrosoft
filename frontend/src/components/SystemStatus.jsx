import { useEffect, useState } from 'react';
import { getHealth } from '../services/api';

export default function SystemStatus() {
  const [health, setHealth] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    const check = async () => {
      try {
        const data = await getHealth();
        setHealth(data);
        setError(null);
      } catch {
        setError('Backend not reachable');
      }
    };
    check();
    const interval = setInterval(check, 30000);
    return () => clearInterval(interval);
  }, []);

  if (error) {
    return (
      <div className="status-bar offline">
        <span className="status-dot offline" /> Backend Offline — Start the backend server
      </div>
    );
  }

  if (!health) return null;

  return (
    <div className="status-bar online">
      <span className="status-dot online" /> System Online
      <span className="status-stats">
        Text: {health.collections.text_documents} |
        Images: {health.collections.image_documents} |
        Audio: {health.collections.audio_documents} |
        KG Nodes: {health.knowledge_graph_stats.total_nodes}
      </span>
    </div>
  );
}
