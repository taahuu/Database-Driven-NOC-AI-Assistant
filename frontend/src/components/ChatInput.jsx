import React, { useState } from 'react';
import { Send, CornerDownLeft } from 'lucide-react';

export function ChatInput({ onSendMessage, disabled }) {
  const [question, setQuestion] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!question.trim() || disabled) return;
    onSendMessage(question);
    setQuestion('');
  };

  const handleKeyDown = (e) => {
    // Submit on Enter key (without Shift)
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="border-t border-noc-border/60 bg-slate-900/30 px-6 py-4">
      <form onSubmit={handleSubmit} className="relative flex items-center bg-slate-950 border border-noc-border focus-within:border-noc-primary/80 rounded-xl overflow-hidden shadow-inner transition-colors duration-150">
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          placeholder="Ask a network question (e.g. 'Show active critical alerts')"
          rows={1}
          className="w-full bg-transparent text-slate-100 text-sm py-3 px-4 resize-none focus:outline-none placeholder-noc-muted disabled:opacity-50 min-h-[44px] max-h-[120px]"
        />
        
        <div className="flex items-center gap-3 pr-4 flex-shrink-0">
          <span className="hidden sm:flex items-center gap-1 text-[10px] text-noc-muted font-medium bg-slate-900 border border-noc-border/60 py-0.5 px-2 rounded-md">
            <span>Enter</span>
            <CornerDownLeft size={10} />
          </span>
          <button
            type="submit"
            disabled={disabled || !question.trim()}
            className="p-1.5 rounded-lg bg-noc-primary hover:bg-blue-600 disabled:bg-slate-800 text-white disabled:text-slate-500 transition-colors shadow-md hover:shadow-noc-primary/20"
          >
            <Send size={15} />
          </button>
        </div>
      </form>
    </div>
  );
}
