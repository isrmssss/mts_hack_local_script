export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  code?: string;
  timestamp: string;
}

export interface ChatSession {
  id: string;
  title: string;
  messages: ChatMessage[];
  created_at: string;
  updated_at: string;
}

export interface Plan {
  plan_id: string;
  tasks: Task[];
  total_tasks: number;
  estimated_total_tokens: number;
  complexity: 'simple' | 'medium' | 'complex';
}

export interface Task {
  id: string;
  description: string;
  dependencies: string[];
  estimated_tokens: number;
  risk_level: 'low' | 'medium' | 'high';
}

export interface Question {
  id: string;
  text: string;
  options?: string[];
  require_text_input?: boolean;
}

export interface WebSocketEvent {
  type: 'text' | 'code' | 'question' | 'status' | 'error';
  data: unknown;
  timestamp: string;
}