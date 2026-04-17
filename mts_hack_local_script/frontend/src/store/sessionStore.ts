import { create } from 'zustand';
import { api } from '../services/api';
import { storage } from '../services/storage';

interface SessionInfo {
  id: string;
  project_path: string;
  created_at: string;
}

interface SessionState {
  sessions: SessionInfo[];
  currentSessionId: string | null;
  isLoading: boolean;
  error: string | null;

  loadSessions: () => Promise<void>;
  createSession: (projectPath?: string) => Promise<string>;
  setCurrentSession: (sessionId: string) => void;
  deleteSession: (sessionId: string) => Promise<void>;
}

export const useSessionStore = create<SessionState>((set) => ({
  sessions: [],
  currentSessionId: null,
  isLoading: false,
  error: null,

  loadSessions: async () => {
    set({ isLoading: true, error: null });
    try {
      const response = await api.getSessions();
      set({ sessions: response.sessions as SessionInfo[] });
    } catch (err) {
      set({ error: String(err) });
    } finally {
      set({ isLoading: false });
    }
  },

  createSession: async (projectPath?: string) => {
    try {
      const response = await api.createSession(projectPath);
      const sessionId = response.session_id;
      storage.setSessionId(sessionId);
      set((state) => ({
        sessions: [...state.sessions, { id: sessionId, project_path: projectPath || '', created_at: new Date().toISOString() }],
        currentSessionId: sessionId
      }));
      return sessionId;
    } catch (err) {
      set({ error: String(err) });
      throw err;
    }
  },

  setCurrentSession: (sessionId: string) => {
    storage.setSessionId(sessionId);
    set({ currentSessionId: sessionId });
  },

  deleteSession: async (sessionId: string) => {
    try {
      set((state) => ({
        sessions: state.sessions.filter(s => s.id !== sessionId),
        currentSessionId: state.currentSessionId === sessionId ? null : state.currentSessionId
      }));
      if (sessionId === storage.getSessionId()) {
        storage.remove('session_id');
      }
    } catch (err) {
      set({ error: String(err) });
    }
  }
}));

export default useSessionStore;