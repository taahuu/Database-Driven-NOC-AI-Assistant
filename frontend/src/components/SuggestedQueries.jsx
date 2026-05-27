import React from 'react';
import { HelpCircle, Network, AlertOctagon, Activity, FileText } from 'lucide-react';

const SUGGESTED_QUERIES = [
  {
    category: "Status",
    icon: <Network size={14} className="text-noc-success" />,
    queries: [
      { text: "Show me all router devices that are down", label: "Down Routers" },
      { text: "List all devices in SFO-02 location", label: "SFO Inventory" },
    ]
  },
  {
    category: "Telemetry",
    icon: <Activity size={14} className="text-noc-primary" />,
    queries: [
      { text: "Which interfaces have packet loss greater than 5%?", label: "Interface Loss" },
      { text: "Show devices with memory usage greater than 80%", label: "High Memory Devs" },
      { text: "What is the current uptime of nyc-rt-01?", label: "Uptime nyc-rt-01" },
    ]
  },
  {
    category: "Alerts & Configs",
    icon: <AlertOctagon size={14} className="text-noc-danger" />,
    queries: [
      { text: "Show all active critical alerts", label: "Critical Alerts" },
      { text: "Provide a summary of active alerts", label: "Alert Summary" },
      { text: "List config changes made by admin", label: "Admin Changes" },
    ]
  }
];

export function SuggestedQueries({ onSelectQuery }) {
  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2 text-xs font-semibold text-noc-muted tracking-wider uppercase">
        <HelpCircle size={14} />
        <span>Suggested Queries</span>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {SUGGESTED_QUERIES.map((group, idx) => (
          <div key={idx} className="glass-card p-3 rounded-xl border border-noc-border/40 flex flex-col gap-2">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-300">
              {group.icon}
              <span>{group.category}</span>
            </div>
            <div className="flex flex-col gap-1.5 mt-1">
              {group.queries.map((q, qIdx) => (
                <button
                  key={qIdx}
                  onClick={() => onSelectQuery(q.text)}
                  className="text-left text-xs bg-slate-900/40 hover:bg-noc-primary/10 border border-noc-border hover:border-noc-primary/30 py-1.5 px-2.5 rounded-lg text-slate-300 hover:text-white transition-all duration-150"
                >
                  {q.label}
                </button>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
