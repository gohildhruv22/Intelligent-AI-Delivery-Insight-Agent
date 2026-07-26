const API_BASE = '/api';

async function parseErrorResponse(response) {
  try {
    const body = await response.json();
    if (body?.detail) {
      const d = body.detail;
      return typeof d === 'string' ? d : JSON.stringify(d);
    }
  } catch {
    /* ignore */
  }
  return `${response.status} ${response.statusText || ''}`.trim();
}

class ApiService {
  async sendQuery(query, sessionId = null, role = 'manager') {
    const response = await fetch(`${API_BASE}/query`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query,
        session_id: sessionId,
        role,
      }),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      throw new Error(error.detail || 'Query failed');
    }

    return response.json();
  }

  async sendQueryStream(query, sessionId = null, role = 'manager', onChunk) {
    const response = await fetch(`${API_BASE}/query/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query,
        session_id: sessionId,
        role,
      }),
    });

    if (!response.ok) {
      throw new Error('Stream request failed');
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6));
            onChunk(data);
          } catch (e) {
            // Skip malformed chunks
          }
        }
      }
    }
  }

  async getDashboardData() {
    const response = await fetch(`${API_BASE}/dashboard-data`);
    if (!response.ok) {
      throw new Error(await parseErrorResponse(response));
    }
    return response.json();
  }

  async getProjects() {
    const response = await fetch(`${API_BASE}/projects`);
    if (!response.ok) {
      throw new Error(`Projects: ${await parseErrorResponse(response)}`);
    }
    return response.json();
  }

  async getSprints() {
    const response = await fetch(`${API_BASE}/sprints`);
    if (!response.ok) {
      throw new Error(`Sprints: ${await parseErrorResponse(response)}`);
    }
    return response.json();
  }

  async getTimesheets() {
    const response = await fetch(`${API_BASE}/timesheets`);
    if (!response.ok) {
      throw new Error(`Timesheets: ${await parseErrorResponse(response)}`);
    }
    return response.json();
  }

  async getSessionHistory(sessionId) {
    const response = await fetch(`${API_BASE}/sessions/${sessionId}/history`);
    if (!response.ok) throw new Error('Failed to fetch history');
    return response.json();
  }

  async healthCheck() {
    const response = await fetch(`${API_BASE}/health`);
    return response.json();
  }
}

export const apiService = new ApiService();
