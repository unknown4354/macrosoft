import { useEffect, useRef, useState } from 'react';
import { getKnowledgeGraph } from '../services/api';

const NODE_COLORS = {
  document: '#4f46e5',
  entity: '#10b981',
  metadata: '#f59e0b',
  unknown: '#6b7280',
};

export default function KnowledgeGraphView({ refreshTrigger }) {
  const canvasRef = useRef(null);
  const [graphData, setGraphData] = useState(null);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);

  const fetchGraph = async () => {
    setLoading(true);
    try {
      const data = await getKnowledgeGraph();
      setGraphData(data);
      setStats(data.stats);
    } catch (err) {
      console.error('Failed to fetch knowledge graph:', err);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchGraph();
  }, [refreshTrigger]);

  useEffect(() => {
    if (!graphData || !canvasRef.current) return;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    const width = canvas.width = canvas.parentElement.clientWidth;
    const height = canvas.height = 400;

    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = '#0f172a';
    ctx.fillRect(0, 0, width, height);

    const nodes = graphData.nodes;
    const edges = graphData.edges;

    if (nodes.length === 0) {
      ctx.fillStyle = '#94a3b8';
      ctx.font = '16px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('No knowledge graph data yet. Ingest some documents to build the graph.', width / 2, height / 2);
      return;
    }

    const positions = {};
    const angleStep = (2 * Math.PI) / nodes.length;
    const cx = width / 2;
    const cy = height / 2;
    const radius = Math.min(width, height) * 0.35;
    nodes.forEach((node, i) => {
      const jitter = (Math.random() - 0.5) * 30;
      positions[node.id] = {
        x: cx + (radius + jitter) * Math.cos(angleStep * i),
        y: cy + (radius + jitter) * Math.sin(angleStep * i),
      };
    });

    edges.forEach((edge) => {
      const src = positions[edge.source];
      const tgt = positions[edge.target];
      if (!src || !tgt) return;
      ctx.beginPath();
      ctx.moveTo(src.x, src.y);
      ctx.lineTo(tgt.x, tgt.y);
      ctx.strokeStyle = '#334155';
      ctx.lineWidth = 1;
      ctx.stroke();
    });

    nodes.forEach((node) => {
      const pos = positions[node.id];
      const color = NODE_COLORS[node.type] || NODE_COLORS.unknown;
      const r = node.type === 'document' ? 8 : 5;

      ctx.beginPath();
      ctx.arc(pos.x, pos.y, r, 0, 2 * Math.PI);
      ctx.fillStyle = color;
      ctx.fill();
      ctx.strokeStyle = '#fff';
      ctx.lineWidth = 1;
      ctx.stroke();

      if (node.type === 'document' || nodes.length < 30) {
        ctx.fillStyle = '#e2e8f0';
        ctx.font = '10px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(node.label.substring(0, 15), pos.x, pos.y + r + 12);
      }
    });
  }, [graphData]);

  return (
    <div className="kg-section">
      <div className="kg-header">
        <h3>Knowledge Graph</h3>
        <button onClick={fetchGraph} disabled={loading} className="btn-secondary">
          {loading ? 'Loading...' : 'Refresh'}
        </button>
      </div>
      <div className="kg-canvas-container">
        <canvas ref={canvasRef} />
      </div>
      {stats && (
        <div className="kg-stats">
          <span>Nodes: {stats.total_nodes}</span>
          <span>Edges: {stats.total_edges}</span>
          {stats.node_types && Object.entries(stats.node_types).map(([type, count]) => (
            <span key={type} className="stat-badge" style={{ borderColor: NODE_COLORS[type] || '#6b7280' }}>
              {type}: {count}
            </span>
          ))}
        </div>
      )}
      <div className="kg-legend">
        {Object.entries(NODE_COLORS).map(([type, color]) => (
          <span key={type} className="legend-item">
            <span className="legend-dot" style={{ backgroundColor: color }} />
            {type}
          </span>
        ))}
      </div>
    </div>
  );
}
