import { create } from 'zustand';
import { api } from '../services/api';
import { storage, AppConfig } from '../services/storage';

interface ConfigState {
  temperature: number;
  top_p: number;
  pipeline_level: 'full' | 'simplified';
  update_local_md: boolean;
  model: string;
  isLoading: boolean;
  error: string | null;

  setTemperature: (value: number) => void;
  setTopP: (value: number) => void;
  setPipelineLevel: (level: 'full' | 'simplified') => void;
  setUpdateLocalMd: (value: boolean) => void;
  setModel: (model: string) => void;
  loadConfig: () => Promise<void>;
  saveConfig: () => Promise<void>;
}

const DEFAULT_CONFIG: AppConfig = {
  temperature: 0.7,
  top_p: 0.9,
  pipeline_level: 'full',
  update_local_md: false,
  model: 'llama3.2:3b'
};

export const useConfigStore = create<ConfigState>((set, get) => ({
  ...DEFAULT_CONFIG,
  isLoading: false,
  error: null,

  setTemperature: (value) => {
    set({ temperature: value });
    get().saveConfig();
  },

  setTopP: (value) => {
    set({ top_p: value });
    get().saveConfig();
  },

  setPipelineLevel: (level) => {
    set({ pipeline_level: level });
    get().saveConfig();
  },

  setUpdateLocalMd: (value) => {
    set({ update_local_md: value });
    get().saveConfig();
  },

  setModel: (model) => {
    set({ model });
    get().saveConfig();
  },

  loadConfig: async () => {
    set({ isLoading: true, error: null });
    try {
      const stored = storage.getConfig();
      if (stored) {
        set({ ...stored });
      } else {
        const response = await api.getConfig();
        if (response.config) {
          const cfg = response.config as Record<string, unknown>;
          set({
            temperature: (cfg.LLM_TEMPERATURE as number) ?? DEFAULT_CONFIG.temperature,
            top_p: (cfg.LLM_TOP_P as number) ?? DEFAULT_CONFIG.top_p,
            pipeline_level: (cfg.PIPELINE_LEVEL as 'full' | 'simplified') ?? DEFAULT_CONFIG.pipeline_level,
            model: (cfg.OLLAMA_MODEL as string) ?? DEFAULT_CONFIG.model,
            update_local_md: (cfg.AUTO_UPDATE_LOCAL_MD as boolean) ?? DEFAULT_CONFIG.update_local_md
          });
        }
      }
    } catch (err) {
      set({ error: String(err) });
    } finally {
      set({ isLoading: false });
    }
  },

  saveConfig: async () => {
    const { temperature, top_p, pipeline_level, update_local_md } = get();
    storage.setConfig({ ...get() } as AppConfig);
    try {
      await api.setConfig({ param: 'temperature', value: temperature });
      await api.setConfig({ param: 'top_p', value: top_p });
      await api.setConfig({ param: 'pipeline_level', value: pipeline_level });
      await api.setConfig({ param: 'update_local_md_after_build', value: update_local_md });
    } catch (err) {
      console.error('Failed to save config:', err);
    }
  }
}));

export default useConfigStore;