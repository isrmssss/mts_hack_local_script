import { create } from 'zustand';
import { ChatMessage, Question } from '../types/chat';

interface ChatState {
  messages: ChatMessage[];
  isLoading: boolean;
  currentQuestion: Question | null;
  sessionId: string | null;
  status: string;
  
  addMessage: (message: ChatMessage) => void;
  updateLastMessage: (content: string, code?: string) => void;
  setLoading: (loading: boolean) => void;
  setQuestion: (question: Question | null) => void;
  setSessionId: (id: string) => void;
  setStatus: (status: string) => void;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [],
  isLoading: false,
  currentQuestion: null,
  sessionId: null,
  status: '',
  
  addMessage: (message) =>
    set((state) => ({
      messages: [...state.messages, message],
    })),
    
  updateLastMessage: (content, code) =>
    set((state) => {
      if (state.messages.length === 0) return state;
      const lastMessage = state.messages[state.messages.length - 1];
      if (lastMessage.role !== 'assistant') return state;
      
      const updatedMessages = [...state.messages];
      updatedMessages[state.messages.length - 1] = {
        ...lastMessage,
        content,
        code: code || lastMessage.code,
      };
      
      return { messages: updatedMessages };
    }),

  updateMessage: (messageId: string, updates: Partial<ChatMessage>) =>
    set((state) => ({
      messages: state.messages.map((msg) =>
        msg.id === messageId ? { ...msg, ...updates } : msg
      )
    })),
    
  setLoading: (loading) => set({ isLoading: loading }),
  
  setQuestion: (question) => set({ currentQuestion: question }),
  
  setSessionId: (id) => set({ sessionId: id }),
  
  setStatus: (status) => set({ status }),
  
  clearMessages: () => set({ messages: [], status: '' }),
}));

export default useChatStore;