import { create } from 'zustand';
import { apiService } from '../services/api';

const useProjectStore = create((set, get) => ({
  projects: [],
  sprints: [],
  timesheets: [],
  kpis: null,
  loading: false,
  error: null,

  fetchProjects: async () => {
    set({ loading: true });
    try {
      const data = await apiService.getProjects();
      set({ projects: data.projects || [], loading: false, error: null });
    } catch (err) {
      set({ error: err.message, loading: false });
    }
  },

  fetchSprints: async () => {
    try {
      const data = await apiService.getSprints();
      set({ sprints: data.sprints || [] });
    } catch (err) {
      set({ error: err.message });
    }
  },

  fetchTimesheets: async () => {
    try {
      const data = await apiService.getTimesheets();
      set({ timesheets: data.timesheets || [] });
    } catch (err) {
      set({ error: err.message });
    }
  },

  /** Single API round-trip: projects + sprints (avoids race conditions and duplicate proxy calls). */
  fetchDashboardData: async () => {
    set({ loading: true, error: null });
    try {
      const data = await apiService.getDashboardData();
      set({
        projects: data.projects || [],
        sprints: data.sprints || [],
        loading: false,
        error: null,
      });
    } catch (err) {
      set({
        loading: false,
        error: err?.message || 'Could not load dashboard data. Is the backend running on the port set in VITE_API_PROXY_TARGET?',
      });
    }
  },
}));

export default useProjectStore;
