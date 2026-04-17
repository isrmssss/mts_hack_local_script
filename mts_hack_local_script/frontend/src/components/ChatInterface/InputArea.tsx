import React, { useState, KeyboardEvent } from 'react';
import { useChatStore } from '../../store/chatStore';
import { useConfigStore } from '../../store/configStore';
import { api } from '../../services/api';

const InputArea: React.FC = () => {
  const [input, setInput] = useState('');
  const { isLoading, sessionId, setLoading, setStatus } = useChatStore();
  const { pipeline_level } = useConfigStore();

  const handleSubmit = async () => {
    if (!input.trim() || isLoading || !sessionId) return;

    const userMessage = input;
    setInput('');

    try {
      setLoading(true);
      setStatus('Sending message...');

      await api.sendMessage({
        session_id: sessionId,
        prompt: userMessage,
        mode: 'plan',
        context: {
          pipeline_level
        }
      });
    } catch (err) {
      console.error('Failed to send message:', err);
      setStatus(`Error: ${err}`);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="border-t border-gray-700 p-4 bg-gray-800">
      <div className="flex gap-2">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={sessionId ? "Type your prompt..." : "Select a session first"}
          disabled={isLoading || !sessionId}
          className="flex-1 bg-gray-700 text-white rounded-lg p-3 resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
          rows={3}
        />
        <button
          onClick={handleSubmit}
          disabled={!input.trim() || isLoading || !sessionId}
          className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white rounded-lg px-6 py-2 font-medium transition-colors"
        >
          {isLoading ? 'Sending...' : 'Send'}
        </button>
      </div>
      <div className="text-xs text-gray-500 mt-2">
        Press Enter to send, Shift+Enter for new line
      </div>
    </div>
  );
};

export default InputArea;