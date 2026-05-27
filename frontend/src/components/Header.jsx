import React, { useState } from 'react';
import { Shield, Key, RefreshCw, Layers } from 'lucide-react';

export function Header({ apiKey, setApiKey, isDefaultKey }) {
  const [showConfig, setShowConfig] = useState(false);
  const [keyInput, setKeyInput] = useState(apiKey);

  const handleSave = (e) => {
    e.preventDefault();
    setApiKey(keyInput);
    setShowConfig(false);
  };

  return (
    <header className="glass-panel border-b border-noc-border px-6 py-4 flex flex-col md:flex-row md:items-center justify-between gap-4 z-10">
      <div className="flex items-center gap-3">
        <div className="p-2.5 bg-gradient-to-tr from-noc-primary to-noc-secondary rounded-xl text-white shadow-lg shadow-noc-primary/20 animate-pulse-slow">
          <Layers size={22} />
        </div>
        <div>
          <h1 className="text-xl font-bold tracking-tight text-white flex items-center gap-2">
            NOC AI Assistant
            <span className="text-xs font-normal py-0.5 px-2 bg-noc-primary/20 text-noc-primary border border-noc-primary/30 rounded-full">
              MVP
            </span>
          </h1>
          <p className="text-xs text-noc-muted">Network Operations Center Telemetry & Analytics</p>
        </div>
      </div>

      <div className="flex items-center gap-4">
        {/* Status Indicators */}
        <div className="flex items-center gap-2 text-xs bg-slate-900/60 py-1.5 px-3 rounded-lg border border-noc-border">
          <span className="w-2 h-2 rounded-full bg-noc-success animate-ping"></span>
          <span className="text-slate-300">API Connection Active</span>
        </div>

        {/* API Key configuration menu */}
        <div className="relative">
          <button
            onClick={() => setShowConfig(!showConfig)}
            className={`flex items-center gap-2 text-xs py-1.5 px-3 rounded-lg border transition-all ${
              isDefaultKey
                ? 'bg-amber-500/10 text-amber-400 border-amber-500/30 hover:bg-amber-500/20'
                : 'bg-noc-card text-slate-300 border-noc-border hover:bg-slate-700'
            }`}
          >
            <Key size={14} />
            <span>{isDefaultKey ? 'Configure Key (Dev Mode)' : 'API Key Configured'}</span>
          </button>

          {showConfig && (
            <div className="absolute right-0 mt-2 w-80 glass-panel rounded-xl shadow-2xl p-4 z-50 border border-noc-border">
              <h3 className="text-sm font-semibold text-white mb-2 flex items-center gap-2">
                <Shield size={16} className="text-noc-primary" />
                API Authorization
              </h3>
              <p className="text-xs text-noc-muted mb-4">
                Enter your developer onboarding header key (<code className="text-slate-200">X-API-Key</code>).
              </p>
              <form onSubmit={handleSave} className="space-y-3">
                <input
                  type="text"
                  value={keyInput}
                  onChange={(e) => setKeyInput(e.target.value)}
                  placeholder="X-API-Key"
                  className="w-full bg-slate-950 border border-noc-border rounded-lg py-2 px-3 text-xs text-slate-200 focus:outline-none focus:border-noc-primary"
                />
                <div className="flex justify-end gap-2 text-xs pt-1">
                  <button
                    type="button"
                    onClick={() => setShowConfig(false)}
                    className="py-1 px-3 bg-transparent text-noc-muted hover:text-white"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="py-1.5 px-4 bg-noc-primary hover:bg-blue-600 text-white font-medium rounded-lg shadow-md shadow-noc-primary/20"
                  >
                    Save Key
                  </button>
                </div>
              </form>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
