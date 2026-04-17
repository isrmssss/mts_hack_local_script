import React, { useState } from 'react';
import { useChatStore } from '../../store/chatStore';
import { api } from '../../services/api';

const QuestionDialog: React.FC = () => {
  const { currentQuestion, sessionId, setLoading, setQuestion } = useChatStore();
  const [textAnswer, setTextAnswer] = useState('');
  const [submitting, setSubmitting] = useState(false);

  if (!currentQuestion) return null;

  const handleOptionClick = async (option: string) => {
    if (sessionId && !submitting) {
      setSubmitting(true);
      try {
        setLoading(true);
        await api.sendMessage({
          session_id: sessionId,
          prompt: `Answer: ${option}`,
          mode: 'plan'
        });
        setQuestion(null);
      } catch (err) {
        console.error('Failed to send answer:', err);
      } finally {
        setSubmitting(false);
        setLoading(false);
      }
    }
  };

  const handleTextSubmit = async () => {
    if (textAnswer.trim() && sessionId && !submitting) {
      setSubmitting(true);
      try {
        setLoading(true);
        await api.sendMessage({
          session_id: sessionId,
          prompt: `Answer: ${textAnswer}`,
          mode: 'plan'
        });
        setTextAnswer('');
        setQuestion(null);
      } catch (err) {
        console.error('Failed to send answer:', err);
      } finally {
        setSubmitting(false);
        setLoading(false);
      }
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-gray-800 rounded-lg p-6 max-w-md w-full mx-4">
        <h3 className="text-lg font-semibold text-white mb-4">
          Clarification Needed
        </h3>
        <p className="text-gray-300 mb-4">{currentQuestion.text}</p>
        
        {currentQuestion.options ? (
          <div className="space-y-2">
            {currentQuestion.options.map((option, index) => (
              <button
                key={index}
                onClick={() => handleOptionClick(option)}
                className="w-full text-left px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded transition-colors"
              >
                {option}
              </button>
            ))}
          </div>
        ) : currentQuestion.require_text_input ? (
          <div className="space-y-2">
            <input
              type="text"
              value={textAnswer}
              onChange={(e) => setTextAnswer(e.target.value)}
              className="w-full px-4 py-2 bg-gray-700 text-white rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Type your answer..."
              onKeyDown={(e) => e.key === 'Enter' && handleTextSubmit()}
            />
            <button
              onClick={handleTextSubmit}
              disabled={!textAnswer.trim()}
              className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white py-2 rounded transition-colors"
            >
              Submit
            </button>
          </div>
        ) : null}
      </div>
    </div>
  );
};

export default QuestionDialog;