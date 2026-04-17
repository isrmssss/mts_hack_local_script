import React, { useEffect } from 'react';
import { useConfigStore } from '../store/configStore';

const SettingsPage: React.FC = () => {
  const {
    temperature,
    top_p,
    pipeline_level,
    update_local_md,
    model,
    setTemperature,
    setTopP,
    setPipelineLevel,
    setUpdateLocalMd,
    loadConfig,
    isLoading,
    error
  } = useConfigStore();

  useEffect(() => {
    loadConfig();
  }, [loadConfig]);

  if (isLoading) {
    return (
      <div className="p-8 flex items-center justify-center">
        <div className="text-gray-400">Loading configuration...</div>
      </div>
    );
  }

  return (
    <div className="p-8 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">Settings</h1>
      
      {error && (
        <div className="mb-4 p-3 bg-red-900 bg-opacity-50 text-red-300 rounded-lg">
          {error}
        </div>
      )}
      
      <div className="space-y-6">
        <div className="bg-gray-800 p-4 rounded-lg">
          <h2 className="text-lg font-semibold mb-4">LLM Parameters</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">
                Temperature: {temperature}
              </label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.1"
                value={temperature}
                onChange={(e) => setTemperature(parseFloat(e.target.value))}
                className="w-full"
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">
                Top P: {top_p}
              </label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.1"
                value={top_p}
                onChange={(e) => setTopP(parseFloat(e.target.value))}
                className="w-full"
              />
            </div>
          </div>
        </div>
        
        <div className="bg-gray-800 p-4 rounded-lg">
          <h2 className="text-lg font-semibold mb-4">Pipeline Options</h2>
          <div className="space-y-3">
            <label className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={update_local_md}
                onChange={(e) => setUpdateLocalMd(e.target.checked)}
                className="w-4 h-4"
              />
              <span>Update local.md after build</span>
            </label>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Pipeline Level</label>
              <select
                value={pipeline_level}
                onChange={(e) => setPipelineLevel(e.target.value as 'full' | 'simplified')}
                className="w-full bg-gray-700 text-white p-2 rounded"
              >
                <option value="full">Full</option>
                <option value="simplified">Simplified</option>
              </select>
            </div>
          </div>
        </div>
        
        <div className="bg-gray-800 p-4 rounded-lg">
          <h2 className="text-lg font-semibold mb-4">Model Selection</h2>
          <select
            value={model}
            onChange={(e) => useConfigStore.getState().setModel(e.target.value)}
            className="w-full bg-gray-700 text-white p-2 rounded"
          >
            <option value="llama3.2:3b">llama3.2:3b</option>
          </select>
          <p className="text-sm text-gray-500 mt-2">
            Context: 4096 tokens | Max predict: 256 tokens
          </p>
        </div>
      </div>
    </div>
  );
};

export default SettingsPage;