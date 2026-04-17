import React from 'react';
import { Link } from 'react-router-dom';

const Dashboard: React.FC = () => {
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">Welcome to LocalScript</h1>
      <p className="text-gray-400 mb-8">
        Local AI Agent for Lua code generation. Generate correct Lua code from natural language descriptions.
      </p>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Link
          to="/chat"
          className="bg-gray-800 p-6 rounded-lg hover:bg-gray-700 transition-colors"
        >
          <h2 className="text-xl font-semibold mb-2">Start Chat</h2>
          <p className="text-gray-400">Begin a new conversation to generate Lua code</p>
        </Link>
        
        <Link
          to="/settings"
          className="bg-gray-800 p-6 rounded-lg hover:bg-gray-700 transition-colors"
        >
          <h2 className="text-xl font-semibold mb-2">Settings</h2>
          <p className="text-gray-400">Configure model parameters and pipeline options</p>
        </Link>
        
        <div className="bg-gray-800 p-6 rounded-lg">
          <h2 className="text-xl font-semibold mb-2">System Status</h2>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-400">Backend:</span>
              <span className="text-green-400">Ready</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Model:</span>
              <span className="text-blue-400">llama3.2:3b</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">VRAM:</span>
              <span className="text-yellow-400">8 GB max</span>
            </div>
          </div>
        </div>
      </div>
      
      <div className="mt-8 p-4 bg-gray-800 rounded-lg">
        <h3 className="font-semibold mb-2">Quick Start</h3>
        <ol className="list-decimal list-inside text-gray-400 space-y-1">
          <li>Go to Chat and start a new session</li>
          <li>Describe what Lua code you need</li>
          <li>Get Plan, Build, or Quick response based on your mode</li>
          <li>Review and copy the generated code</li>
        </ol>
      </div>
    </div>
  );
};

export default Dashboard;