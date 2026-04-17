const STORAGE_PREFIX = 'localscript_';

export const storage = {
  get<T>(key: string, defaultValue?: T): T | null {
    try {
      const item = localStorage.getItem(STORAGE_PREFIX + key);
      if (item === null) return defaultValue ?? null;
      return JSON.parse(item) as T;
    } catch {
      return defaultValue ?? null;
    }
  },

  set<T>(key: string, value: T): void {
    try {
      localStorage.setItem(STORAGE_PREFIX + key, JSON.stringify(value));
    } catch (err) {
      console.error('Storage set error:', err);
    }
  },

  remove(key: string): void {
    localStorage.removeItem(STORAGE_PREFIX + key);
  },

  clear(): void {
    const keysToRemove: string[] = [];
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      if (key?.startsWith(STORAGE_PREFIX)) {
        keysToRemove.push(key);
      }
    }
    keysToRemove.forEach(key => localStorage.removeItem(key));
  },

  getSessionId(): string | null {
    return this.get<string>('session_id');
  },

  setSessionId(sessionId: string): void {
    this.set('session_id', sessionId);
  },

  getConfig(): AppConfig | null {
    return this.get<AppConfig>('config');
  },

  setConfig(config: AppConfig): void {
    this.set('config', config);
  }
};

export interface AppConfig {
  temperature: number;
  top_p: number;
  pipeline_level: 'full' | 'simplified';
  update_local_md: boolean;
  model: string;
}

export default storage;