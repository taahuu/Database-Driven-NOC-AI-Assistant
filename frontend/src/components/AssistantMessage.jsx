import React from 'react';
import { Clock, Tag } from 'lucide-react';
import { DataTable } from './DataTable';

function parseMarkdown(text) {
  if (!text) return '';
  
  // HTML Escape helper
  let html = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
  
  // Bold markers
  html = html.replace(/\*\*(.*?)\*\*/g, '<strong class="font-bold text-white">$1</strong>');
  
  // Headers
  html = html.replace(/^### (.*?)$/gm, '<h4 class="text-sm font-bold text-white mt-3 mb-1">$1</h4>');
  html = html.replace(/^## (.*?)$/gm, '<h3 class="text-base font-bold text-white mt-4 mb-2">$1</h3>');
  html = html.replace(/^# (.*?)$/gm, '<h2 class="text-lg font-bold text-white mt-5 mb-3">$1</h2>');

  // Bullet Lists (convert lines starting with - or * into li)
  html = html.replace(/^\s*[\*\-]\s+(.*?)$/gm, '<li class="ml-5 list-disc text-slate-200 py-0.5">$1</li>');
  
  // Newlines to breaks
  html = html.replace(/\n/g, '<br />');

  return (
    <div 
      className="text-sm text-slate-300 leading-relaxed space-y-1.5" 
      dangerouslySetInnerHTML={{ __html: html }} 
    />
  );
}

export function AssistantMessage({ message }) {
  const { text, data, intent, timing, isError } = message;

  return (
    <div className="flex items-start gap-4">
      {/* Bot Icon */}
      <div className="flex-shrink-0 w-8 h-8 rounded-lg bg-gradient-to-tr from-noc-primary to-noc-secondary flex items-center justify-center font-bold text-xs text-white shadow-md shadow-noc-primary/10">
        AI
      </div>

      <div className="flex-grow max-w-3xl">
        {/* Chat Text Bubble */}
        <div className={`glass-card border rounded-2xl py-3 px-4 shadow-lg ${
          isError ? 'border-noc-danger/30 bg-noc-danger/5' : 'border-noc-border/80'
        }`}>
          {parseMarkdown(text)}

          {/* Performance Timing stats & Intent labels */}
          {timing && (
            <div className="mt-4 pt-2.5 border-t border-noc-border/30 flex flex-wrap items-center justify-between gap-2 text-[10px] text-noc-muted">
              {/* Intent Info */}
              {intent && (
                <div className="flex items-center gap-1 bg-slate-900/60 py-0.5 px-2 rounded-full border border-noc-border/40">
                  <Tag size={10} />
                  <span>
                    Intent: <strong className="text-slate-300 font-mono">{intent.intent}</strong>
                  </span>
                </div>
              )}

              {/* Timing Stats */}
              <div className="flex items-center gap-1.5 bg-slate-900/60 py-0.5 px-2 rounded-full border border-noc-border/40">
                <Clock size={10} />
                <span>
                  LLM1: <strong className="text-slate-300">{timing.intent_extraction_ms}ms</strong>
                </span>
                <span className="text-slate-600">|</span>
                <span>
                  DB: <strong className="text-slate-300">{timing.query_execution_ms}ms</strong>
                </span>
                <span className="text-slate-600">|</span>
                <span>
                  LLM2: <strong className="text-slate-300">{timing.response_formatting_ms}ms</strong>
                </span>
                <span className="text-slate-600">|</span>
                <span>
                  Total: <strong className="text-noc-primary font-bold">{timing.total_ms}ms</strong>
                </span>
              </div>
            </div>
          )}
        </div>

        {/* Collapsible raw database values */}
        {data && data.length > 0 && (
          <DataTable data={data} />
        )}
      </div>
    </div>
  );
}
