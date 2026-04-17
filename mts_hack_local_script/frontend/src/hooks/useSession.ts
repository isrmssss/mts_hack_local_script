import { useCallback, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useChatStore } from '../store/chatStore';
import { api } from '../services/api';
import { storage } from '../services/storage';

export const useSession = () => {
  const navigate = useNavigate();
  const { sessionId, setSessionId, clearMessages } = useChatStore();

  const createNewSession = useCallback(async () => {
    try {
      const response = await api.createSession();
      setSessionId(response.session_id);
      storage.setSessionId(response.session_id);
      clearMessages();
      navigate(`/chat/${response.session_id}`);
      return response.session_id;
    } catch (err) {
      console.error('Failed to create session:', err);
      throw err;
    }
  }, [navigate, setSessionId, clearMessages]);

  const selectSession = useCallback((id: string) => {
    setSessionId(id);
    storage.setSessionId(id);
    navigate(`/chat/${id}`);
  }, [navigate, setSessionId]);

  useEffect(() => {
    const storedSessionId = storage.getSessionId();
    if (storedSessionId && !sessionId) {
      setSessionId(storedSessionId);
    }
  }, [sessionId, setSessionId]);

  return {
    sessionId,
    createNewSession,
    selectSession,
  };
};

export default useSession;