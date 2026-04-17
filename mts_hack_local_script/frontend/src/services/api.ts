import {
  ChatMessageRequest,
  ChatMessageResponse,
  ReviewRequest,
  ReviewResponse,
  ConfigSetRequest,
  ConfigSetResponse,
  ProjectsResponse
} from '../types/api';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function fetchWithAuth(url: string, options: RequestInit = {}) {
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  });
  
  if (!response.ok) {
    throw new Error(`API Error: ${response.status}`);
  }
  
  return response.json();
}

export const api = {
  async getConfig(): Promise<{ config: Record<string, unknown> }> {
    return fetchWithAuth(`${API_BASE}/api/config/get`);
  },

  async sendMessage(request: ChatMessageRequest): Promise<ChatMessageResponse> {
    return fetchWithAuth(`${API_BASE}/api/chat/message`, {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  async getChatHistory(sessionId: string): Promise<{ messages: unknown[] }> {
    return fetchWithAuth(`${API_BASE}/api/chat/history/${sessionId}`);
  },

  async clearChatHistory(sessionId: string): Promise<{ status: string }> {
    return fetchWithAuth(`${API_BASE}/api/chat/history/${sessionId}`, {
      method: 'DELETE',
    });
  },

  async reviewCode(request: ReviewRequest): Promise<ReviewResponse> {
    return fetchWithAuth(`${API_BASE}/api/review`, {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  async setConfig(request: ConfigSetRequest): Promise<ConfigSetResponse> {
    return fetchWithAuth(`${API_BASE}/api/config/set`, {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  async getProjects(): Promise<ProjectsResponse> {
    return fetchWithAuth(`${API_BASE}/api/projects`);
  },

  async createSession(projectPath?: string): Promise<{ session_id: string }> {
    return fetchWithAuth(`${API_BASE}/api/session/create`, {
      method: 'POST',
      body: JSON.stringify({ project_path: projectPath }),
    });
  },

  async getSessions(): Promise<{ sessions: unknown[] }> {
    return fetchWithAuth(`${API_BASE}/api/session/list`);
  },

  async generateCode(
    prompt: string,
    mode: string,
    context?: Record<string, unknown>
  ): Promise<{ code: string; status: string }> {
    return fetchWithAuth(`${API_BASE}/api/generate/code`, {
      method: 'POST',
      body: JSON.stringify({ prompt, mode, context }),
    });
  },
};

export default api;