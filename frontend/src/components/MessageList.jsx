import React, { useEffect, useRef } from 'react';
import { AssistantMessage } from './AssistantMessage';
import { TypingIndicator } from './TypingIndicator';

export function MessageList({ messages, loading }) {
  const bottomRef = useRef(null);

  // Automatically scroll to bottom when messages or loading state changes
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  return (
    <div className="flex-grow overflow-y-auto px-6 py-6 space-y-6">
      {messages.map((message) => {
        if (message.sender === 'user') {
          return (
            <div key={message.id} className="flex items-start gap-4 justify-end animate-fade-in">
              <div className="flex flex-col items-end max-w-xl">
                <div className="bg-noc-primary text-white border border-noc-primary/20 rounded-2xl py-3 px-4 shadow-md">
                  <p className="text-sm font-medium leading-relaxed">{message.text}</p>
                </div>
                <span className="text-[10px] text-noc-muted mt-1 px-1">
                  {message.timestamp.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' })}
                </span>
              </div>
            </div>
          );
        } else {
          return (
            <AssistantMessage key={message.id} message={message} />
          );
        }
      })}

      {loading && (
        <TypingIndicator />
      )}

      {/* Invisible anchor to scroll to */}
      <div ref={bottomRef} />
    </div>
  );
}
