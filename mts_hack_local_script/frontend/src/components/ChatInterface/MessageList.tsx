import React from 'react';
import { useChatStore } from '../../store/chatStore';
import { ChatMessage } from '../../types/chat';
import CodeViewer from './CodeViewer';

const MessageList: React.FC = () => {
  const { messages } = useChatStore();

  if (messages.length === 0) {
    return (
      <div className="flex items-center justify-center h-full text-gray-400">
        <p>No messages yet. Start a conversation!</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4 p-4 overflow-y-auto">
      {messages.map((message: ChatMessage) => (
        <div
          key={message.id}
          className={`flex ${
            message.role === 'user' ? 'justify-end' : 'justify-start'
          }`}
        >
          <div
            className={`max-w-[80%] rounded-lg p-3 ${
              message.role === 'user'
                ? 'bg-blue-600 text-white'
                : 'bg-gray-700 text-gray-100'
            }`}
          >
            <div className="whitespace-pre-wrap">{message.content}</div>
            {message.code && (
              <div className="mt-3">
                <CodeViewer code={message.code} />
              </div>
            )}
            <div className="text-xs text-gray-400 mt-2">
              {new Date(message.timestamp).toLocaleTimeString()}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default MessageList;