export type PipelineLevel = 'full' | 'simplified' | 'quick';
export type ModelName = 'llama3.2:3b' | 'llama2' | 'mistral';

export interface AppConfig {
  temperature: number; // 0.0 - 1.0
  top_p: number; // 0.0 - 1.0
  top_k: number; // 0 - 100
  pipeline_level: PipelineLevel;
  update_local_md: boolean;
  model: ModelName;
  review_enabled: boolean;
  max_prompt_length: number;
  code_execution_timeout: number;
  log_level: 'DEBUG' | 'INFO' | 'WARNING' | 'ERROR';
}

export interface ConfigResponse {
  success: boolean;
  config?: Partial<AppConfig>;
  error?: string;
}

export interface ConfigUpdateRequest {
  param: keyof AppConfig;
  value: unknown;
}

export const DEFAULT_CONFIG: AppConfig = {
  temperature: 0.7,
  top_p: 0.9,
  top_k: 40,
  pipeline_level: 'full',
  update_local_md: false,
  model: 'llama3.2:3b',
  review_enabled: true,
  max_prompt_length: 5000,
  code_execution_timeout: 1,
  log_level: 'INFO'
};

export const PIPELINE_LEVELS: PipelineLevel[] = ['full', 'simplified', 'quick'];
export const MODELS: ModelName[] = ['llama3.2:3b', 'llama2', 'mistral'];
export const LOG_LEVELS = ['DEBUG', 'INFO', 'WARNING', 'ERROR'] as const;

export type LogLevel = typeof LOG_LEVELS[number];