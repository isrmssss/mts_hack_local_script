import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useChatStore } from '../../store/chatStore';
import { api } from '../../services/api';
import { ChatSession } from '../../types/chat';

const ProjectBrowser: React.FC = () => {
  const navigate = useNavigate();
  const { sessionId, setSessionId } = useChatStore();
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadSessions = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.getSessions();
      setSessions(response.sessions as ChatSession[]);
    } catch (err) {
      console.error('Failed to load sessions:', err);
      setError('Failed to load sessions');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSessions();
  }, []);

  const handleNewChat = async () => {
    setError(null);
    try {
      setLoading(true);
      const response = await api.createSession();
      setSessionId(response.session_id);
      navigate(`/chat/${response.session_id}`);
      loadSessions();
    } catch (err) {
      console.error('Failed to create session:', err);
      setError('Failed to create session. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectSession = (id: string) => {
    setSessionId(id);
    navigate(`/chat/${id}`);
  };

  return (
    <div className="flex flex-col h-full">
      {error && (
        <div className="bg-red-600 text-white text-sm p-2 rounded mb-2">
          {error}
        </div>
      )}
      <button
        onClick={handleNewChat}
        disabled={loading}
        className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white py-2 px-4 rounded-lg mb-4 transition-colors"
      >
        {loading ? 'Loading...' : 'New Chat'}
      </button>
      
      <div className="flex-1">
        <h3 className="text-sm font-semibold text-gray-400 mb-2">Recent Sessions</h3>
        <div className="space-y-2">
          {sessions.length === 0 ? (
            <div className="text-gray-500 text-sm p-2">
              No sessions yet. Start a new chat!
            </div>
          ) : (
            sessions.map((session) => (
              <div
                key={session.id}
                onClick={() => handleSelectSession(session.id)}
                className={`p-2 rounded cursor-pointer text-sm transition-colors ${
                  session.id === sessionId
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-700 hover:bg-gray-600 text-gray-200'
                }`}
              >
                <div className="font-medium truncate">
                  {session.title || 'Untitled'}
                </div>
                <div className="text-xs text-gray-400">
                  {new Date(session.updated_at).toLocaleDateString()}
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default ProjectBrowser;