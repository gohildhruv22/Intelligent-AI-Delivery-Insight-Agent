import { create } from 'zustand';
import { apiService } from '../services/api';

const useChatStore = create((set, get) => ({
  messages: [],
  isLoading: false,
  sessionId: null,
  currentInsights: [],
  currentKPIs: null,
  currentProjects: [],
  error: null,

  sendMessage: async (query) => {
    const { sessionId } = get();

    // Add user message
    set((state) => ({
      messages: [
        ...state.messages,
        { role: 'user', content: query, timestamp: new Date().toISOString() },
      ],
      isLoading: true,
      error: null,
    }));

    try {
      const response = await apiService.sendQuery(query, sessionId, 'manager');

      // Add assistant response
      set((state) => ({
        messages: [
          ...state.messages,
          {
            role: 'assistant',
            content: response.answer,
            timestamp: response.timestamp || new Date().toISOString(),
          },
        ],
        isLoading: false,
        sessionId: response.session_id,
        currentInsights: response.insights || state.currentInsights,
        currentKPIs: response.kpi_summary || state.currentKPIs,
        currentProjects: response.projects || state.currentProjects,
      }));
    } catch (err) {
      set((state) => ({
        messages: [
          ...state.messages,
          {
            role: 'assistant',
            content: 'Sorry, I encountered an error processing your request. Please make sure the backend server is running and try again.',
            timestamp: new Date().toISOString(),
          },
        ],
        isLoading: false,
        error: err.message,
      }));
    }
  },

  clearChat: () => {
    set({
      messages: [],
      sessionId: null,
      currentInsights: [],
      currentKPIs: null,
      currentProjects: [],
      error: null,
    });
  },
}));

export default useChatStore;
