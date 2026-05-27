import React from 'react';
import { MessageList } from './MessageList';
import { ChatInput } from './ChatInput';
import { SuggestedQueries } from './SuggestedQueries';
import { Trash2 } from 'lucide-react';

export function ChatContainer({ messages, loading, onSendMessage, onClearChat }) {
  // Show suggestions if only the welcome message is present
  const showSuggestions = messages.length <= 1;

  return (
    <div className="flex-grow flex flex-col min-h-0 bg-[#0B0F19]">
      {/* Thread Controls Header */}
      <div className="px-6 py-2 border-b border-noc-border/40 bg-slate-900/10 flex items-center justify-between flex-shrink-0">
        <span className="text-[10px] text-noc-muted font-mono uppercase tracking-wider">
          Active Thread
        </span>
        {messages.length > 1 && (
          <button
            onClick={onClearChat}
            className="flex items-center gap-1.5 text-[10px] text-noc-muted hover:text-noc-danger transition-colors py-1 px-2 hover:bg-noc-danger/5 rounded-md"
            title="Clear Chat Thread"
          >
            <Trash2 size={12} />
            <span>Clear History</span>
          </button>
        )}
      </div>

      {/* Message List */}
      <div className="flex-grow overflow-hidden flex flex-col min-h-0">
        <MessageList messages={messages} loading={loading} />
      </div>

      {/* Suggested Queries chip list */}
      {showSuggestions && (
        <div className="px-6 py-4 border-t border-noc-border/20 bg-slate-950/20">
          <SuggestedQueries onSelectQuery={onSendMessage} />
        </div>
      )}

      {/* Message Input Box */}
      <div className="flex-shrink-0">
        <ChatInput onSendMessage={onSendMessage} disabled={loading} />
      </div>
    </div>
  );
}
