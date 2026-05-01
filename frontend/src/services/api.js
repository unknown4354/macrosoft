import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 120000,
});

export const ingestFile = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('/api/ingest/file', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

export const ingestText = async (text, source = 'direct_input') => {
  const formData = new FormData();
  formData.append('text', text);
  formData.append('source', source);
  const response = await api.post('/api/ingest/text', formData);
  return response.data;
};

export const queryRAG = async (query, modalities = ['text'], topK = 5, useReranker = true, useKG = true) => {
  const response = await api.post('/api/query/', {
    query,
    modalities,
    top_k: topK,
    use_reranker: useReranker,
    use_knowledge_graph: useKG,
  });
  return response.data;
};

export const getKnowledgeGraph = async () => {
  const response = await api.get('/api/knowledge-graph');
  return response.data;
};

export const getHealth = async () => {
  const response = await api.get('/api/health');
  return response.data;
};

export default api;
