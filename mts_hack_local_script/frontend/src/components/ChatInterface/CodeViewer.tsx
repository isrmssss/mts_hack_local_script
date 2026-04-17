import React, { useState } from 'react';

interface CodeViewerProps {
  code: string;
}

const CodeViewer: React.FC<CodeViewerProps> = ({ code }) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  const extractLuaCode = (text: string): string => {
    const luaMatch = text.match(/lua\{([\s\S]*?)\}lua/);
    if (luaMatch) {
      return luaMatch[1];
    }
    return text;
  };

  const displayCode = extractLuaCode(code);

  return (
    <div className="bg-gray-900 rounded-md p-3 font-mono text-sm">
      <div className="flex justify-end mb-2">
        <button
          onClick={handleCopy}
          className="text-gray-400 hover:text-white text-xs px-2 py-1 rounded border border-gray-600 hover:border-gray-400 transition-colors"
        >
          {copied ? 'Copied!' : 'Copy'}
        </button>
      </div>
      <pre className="overflow-x-auto">
        <code className="text-green-400">{displayCode}</code>
      </pre>
    </div>
  );
};

export default CodeViewer;