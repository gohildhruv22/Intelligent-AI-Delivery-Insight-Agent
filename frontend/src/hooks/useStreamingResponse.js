import { useState, useCallback } from 'react';
import { apiService } from '../services/api';

export function useStreamingResponse() {
  const [tokens, setTokens] = useState('');
  const [insights, setInsights] = useState([]);
  const [kpis, setKpis] = useState(null);
  const [projects, setProjects] = useState([]);
  const [isStreaming, setIsStreaming] = useState(false);

  const startStream = useCallback(async (query, sessionId, role) => {
    setTokens('');
    setIsStreaming(true);

    try {
      await apiService.sendQueryStream(query, sessionId, role, (chunk) => {
        switch (chunk.type) {
          case 'token':
            setTokens((prev) => prev + chunk.content);
            break;
          case 'insight':
            setInsights((prev) => [...prev, chunk.content]);
            break;
          case 'kpi':
            setKpis(chunk.content);
            break;
          case 'project':
            setProjects((prev) => [...prev, chunk.content]);
            break;
          case 'done':
            setIsStreaming(false);
            break;
          case 'error':
            console.error('Stream error:', chunk.content);
            setIsStreaming(false);
            break;
        }
      });
    } catch (err) {
      console.error('Streaming failed:', err);
      setIsStreaming(false);
    }
  }, []);

  const reset = useCallback(() => {
    setTokens('');
    setInsights([]);
    setKpis(null);
    setProjects([]);
    setIsStreaming(false);
  }, []);

  return { tokens, insights, kpis, projects, isStreaming, startStream, reset };
}
