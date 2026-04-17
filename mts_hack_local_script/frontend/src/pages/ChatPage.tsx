import React, { useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { useChatStore } from '../store/chatStore';
import { useWebSocket } from '../hooks/useWebSocket';
import ChatWindow from '../components/ChatInterface/ChatWindow';
import ProjectBrowser from '../components/ProjectSelector/ProjectBrowser';

const ChatPage: React.FC = () => {
  const { sessionId } = useParams<{ sessionId: string }>();
  const { setSessionId, sessionId: storeSessionId } = useChatStore();
  const { connect } = useWebSocket();

  useEffect(() => {
    if (sessionId) {
      setSessionId(sessionId);
      connect(sessionId);
    }
  }, [sessionId, setSessionId, connect]);

  if (!storeSessionId && !sessionId) {
    return (
      <div className="flex h-full">
        <div className="w-64 border-r border-gray-700 p-4">
          <ProjectBrowser />
        </div>
        <div className="flex-1 flex items-center justify-center text-gray-400">
          <p>Select or create a session to start chatting</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-full">
      <div className="w-64 border-r border-gray-700 p-4">
        <ProjectBrowser />
      </div>
      <div className="flex-1">
        <ChatWindow />
      </div>
    </div>
  );
};

export default ChatPage;