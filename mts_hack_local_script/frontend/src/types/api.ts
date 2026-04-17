export interface ChatMessageRequest {
  session_id: string;
  prompt: string;
  mode: 'plan' | 'build' | 'quick';
  context?: {
    project_path?: string;
    use_local_md?: boolean;
    pipeline_level?: 'full' | 'simplified';
  };
}

export interface ChatMessageResponse {
  message_id: string;
  status: 'thinking' | 'generating' | 'validating' | 'complete';
  content: string;
  code?: string;
  timestamp: string;
}

export interface ReviewRequest {
  code: string;
  original_prompt: string;
  project_path?: string;
}

export interface ReviewResponse {
  report: {
    overall_score: number;
    levels: {
      security: { issues: number; level: string };
      dependencies: { valid: boolean; issues: string[] };
      bugs: { detected: number; details: string[] };
      types: { warnings: number; details: string[] };
      completeness: { match: number; missing: string[] };
    };
    recommendations: string[];
    can_proceed: boolean;
  };
}

export interface ConfigSetRequest {
  param: 'temperature' | 'top_p' | 'update_local_md_after_build' | 'pipeline_level';
  value: string | number | boolean;
}

export interface ConfigSetResponse {
  success: boolean;
  config: Record<string, unknown>;
}

export interface Project {
  id: string;
  path: string;
  name: string;
  local_md_exists: boolean;
  last_updated: string;
}

export interface ProjectsResponse {
  projects: Project[];
}