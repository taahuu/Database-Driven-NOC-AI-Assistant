import React from 'react';
import { HelpCircle, Network, AlertOctagon, Activity } from 'lucide-react';

const SUGGESTED_QUERIES = [
  {
    category: "Devices & Status",
    icon: <Network size={14} className="text-noc-success" />,
    queries: [
      { text: "Show all down devices", label: "Down Devices" },
      { text: "Show unavailable devices", label: "Unavailable Devices" },
      { text: "Show all devices at San Francisco Headquarters", label: "Devices in SF" },
    ]
  },
  {
    category: "Issues",
    icon: <AlertOctagon size={14} className="text-noc-danger" />,
    queries: [
      { text: "Show ping issues", label: "Ping Issues" },
      { text: "Show package issues", label: "Package Issues" },
      { text: "Show devices with packet loss above 10%", label: "High Packet Loss" },
    ]
  },
  {
    category: "Alerts & Metrics",
    icon: <Activity size={14} className="text-noc-primary" />,
    queries: [
      { text: "Show active critical alerts", label: "Critical Alerts" },
      { text: "Show network metrics for router R1", label: "R1 Metrics" },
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
