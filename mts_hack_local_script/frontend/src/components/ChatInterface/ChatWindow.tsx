import React from 'react';
import MessageList from './MessageList';
import InputArea from './InputArea';
import QuestionDialog from './QuestionDialog';
import { useChatStore } from '../../store/chatStore';

const ThinkingDots: React.FC = () => (
  <div className="flex gap-1">
    <span className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
    <span className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
    <span className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
  </div>
);

const StatusBar: React.FC<{ status: string; isLoading: boolean }> = ({ status, isLoading }) => {
  const isWorking = status && (status.includes('...') || status.includes('Processing'));
  const isError = status && status.toLowerCase().startsWith('error');

  return (
    <div className="px-4 py-2 bg-gray-800 border-t border-gray-700">
      <div className="flex items-center gap-3">
        {isLoading && <ThinkingDots />}
        {status && (
          <span className={`text-sm ${isError ? 'text-red-400' : isWorking ? 'text-blue-400' : 'text-gray-400'}`}>
            {status}
          </span>
        )}
        {!status && !isLoading && (
          <span className="text-sm text-gray-600">Ready</span>
        )}
      </div>
    </div>
  );
};

const ChatWindow: React.FC = () => {
  const { currentQuestion, status, isLoading } = useChatStore();

  return (
    <div className="flex flex-col h-full bg-gray-900">
      <div className="flex-1 overflow-hidden">
        <MessageList />
      </div>
      
      <StatusBar status={status} isLoading={isLoading} />
      
      <InputArea />
      
      {currentQuestion && <QuestionDialog />}
    </div>
  );
};

export default ChatWindow;