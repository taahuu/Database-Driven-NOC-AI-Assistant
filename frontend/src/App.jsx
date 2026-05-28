import React, { useEffect, useState } from 'react';
import { Header } from './components/Header';
import { ChatContainer } from './components/ChatContainer';
import { useAuth } from './hooks/useAuth';
import { useChat } from './hooks/useChat';
import { fetchIntents } from './services/api';
import { Database, ShieldAlert, Cpu, ListCollapse } from 'lucide-react';

export default function App() {
  const { apiKey, setApiKey, isDefaultKey } = useAuth();
  const { messages, loading, sendMessage, clearChat } = useChat();
  
  const [intentsList, setIntentsList] = useState([]);
  const [loadingIntents, setLoadingIntents] = useState(false);

  // Load supported intent metadata on mount
  useEffect(() => {
    async function loadIntents() {
      setLoadingIntents(true);
      try {
        const data = await fetchIntents();
        setIntentsList(data.intents || []);
      } catch (err) {
        console.error('Failed to load metadata:', err);
      } finally {
        setLoadingIntents(false);
      }
    }
    loadIntents();
  }, []);

  const handleSendMessage = (text) => {
    sendMessage(text, apiKey);
  };

  return (
    <div className="h-screen w-screen flex flex-col overflow-hidden bg-[#0B0F19] text-slate-100">
      {/* Top Navbar */}
      <Header apiKey={apiKey} setApiKey={setApiKey} isDefaultKey={isDefaultKey} />

      {/* Main Split Panel Dashboard */}
      <div className="flex-grow flex min-h-0">
        
        {/* Left Side Panel: Whitelisted Intents Directory */}
        <aside className="hidden lg:flex flex-col w-80 border-r border-noc-border/40 bg-slate-900/20 flex-shrink-0 min-h-0">
          <div className="p-4 border-b border-noc-border/40 bg-slate-900/40">
            <h2 className="text-xs font-bold text-slate-200 tracking-wider uppercase flex items-center gap-2">
              <Database size={14} className="text-noc-primary" />
              Supported Queries
            </h2>
            <p className="text-[10px] text-noc-muted mt-1 leading-normal">
              Below are the predefined query categories supported by the NOC validation parser.
            </p>
          </div>
          
          <div className="flex-grow overflow-y-auto p-4 space-y-3">
            {loadingIntents ? (
              <div className="text-xs text-noc-muted italic">Loading metadata...</div>
            ) : intentsList.length > 0 ? (
              intentsList.map((intent, idx) => {
                const sampleQuery = {
                  device_inventory: "Show all devices",
                  device_status: "Show all down devices",
                  package_status: "Show package status",
                  package_issues: "Show package issues",
                  ping_status: "Show ping status",
                  ping_issues: "Show ping issues",
                  network_metrics: "Show network metrics for router R1",
                  active_alerts: "Show active critical alerts",
                  alert_summary: "Show alert summary"
                }[intent.name] || "Show devices";

                return (
                  <button
                    key={idx}
                    onClick={() => handleSendMessage(sampleQuery)}
                    className="w-full text-left glass-card p-3 rounded-xl border border-noc-border/30 hover:border-noc-primary/30 hover:bg-noc-primary/5 transition-all duration-150 flex flex-col focus:outline-none focus:ring-1 focus:ring-noc-primary/20"
                  >
                    <div className="w-full flex items-center justify-between">
                      <h3 className="text-xs font-bold text-slate-200 flex items-center gap-1.5">
                        <span className="w-1.5 h-1.5 rounded-full bg-noc-primary"></span>
                        {intent.name.replace(/_/g, ' ')}
                      </h3>
                      <span className="text-[8px] text-noc-primary font-semibold uppercase tracking-wider bg-noc-primary/10 px-1.5 py-0.5 rounded border border-noc-primary/20 hover:bg-noc-primary/20 transition-colors">
                        Try It
                      </span>
                    </div>
                    <p className="text-[10px] text-noc-muted mt-1 leading-normal">
                      {intent.description}
                    </p>
                    
                    {/* List filters if present */}
                    {intent.allowed_filters && Object.keys(intent.allowed_filters).length > 0 && (
                      <div className="mt-2 flex flex-wrap gap-1">
                        {Object.keys(intent.allowed_filters).map((f) => (
                          <span key={f} className="text-[8px] font-mono bg-slate-950/80 text-noc-muted px-1.5 py-0.5 rounded border border-noc-border/20">
                            {f}
                          </span>
                        ))}
                      </div>
                    )}
                  </button>
                );
              })
            ) : (
              <div className="text-xs text-noc-muted italic">No metadata found.</div>
            )}
          </div>
          
          <div className="p-4 border-t border-noc-border/40 bg-slate-950/40 flex items-center gap-2.5">
            <Cpu size={14} className="text-noc-success animate-pulse-slow" />
            <span className="text-[9px] font-semibold text-noc-muted uppercase tracking-wider">
              System: Gemini 3.5 Flash
            </span>
          </div>
        </aside>

        {/* Right Side Panel: Main Chat Container */}
        <main className="flex-grow flex flex-col min-h-0">
          <ChatContainer
            messages={messages}
            loading={loading}
            onSendMessage={handleSendMessage}
            onClearChat={clearChat}
          />
        </main>

      </div>
    </div>
  );
}
