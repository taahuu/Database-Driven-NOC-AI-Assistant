import React from 'react';

export function TypingIndicator() {
  return (
    <div className="flex items-start gap-4 animate-fade-in">
      <div className="flex-shrink-0 w-8 h-8 rounded-lg bg-gradient-to-tr from-noc-primary to-noc-secondary flex items-center justify-center font-bold text-xs text-white shadow-md">
        AI
      </div>
      <div className="flex-grow max-w-3xl glass-card border border-noc-border/80 rounded-2xl py-3 px-4 shadow-lg">
        <div className="flex items-center gap-3">
          <div className="flex gap-1.5 items-center">
            <span className="w-2.5 h-2.5 bg-noc-primary rounded-full dot-bounce-1"></span>
            <span className="w-2.5 h-2.5 bg-noc-primary rounded-full dot-bounce-2"></span>
            <span className="w-2.5 h-2.5 bg-noc-primary rounded-full dot-bounce-3"></span>
          </div>
          <span className="text-xs text-noc-muted italic">
            Parsing intent, querying read-only database, and formatting telemetry...
          </span>
        </div>
      </div>
    </div>
  );
}
