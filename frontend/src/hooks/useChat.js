import { useState, useCallback } from 'react';
import { sendQuery } from '../services/api';

export function useChat() {
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      sender: 'assistant',
      text: "Welcome to the NOC AI Assistant. Ask me questions about devices, active alerts, config logs, or interface telemetry.",
      timestamp: new Date(),
    }
  ]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const sendMessage = useCallback(async (text, apiKey) => {
    if (!text.trim()) return;

    const userMessage = {
      id: `msg-${Date.now()}-user`,
      sender: 'user',
      text: text.trim(),
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);
    setError(null);

    try {
      const response = await sendQuery(text.trim(), apiKey);
      
      const assistantMessage = {
        id: `msg-${Date.now()}-assistant`,
        sender: 'assistant',
        text: response.answer,
        data: response.data || [],
        intent: response.intent,
        timing: response.timing,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      const errMsg = err.message || 'An error occurred while connecting to the assistant.';
      setError(errMsg);
      
      setMessages((prev) => [
        ...prev,
        {
          id: `msg-${Date.now()}-error`,
          sender: 'assistant',
          text: `⚠️ **Error**: ${errMsg}`,
          isError: true,
          timestamp: new Date(),
        }
      ]);
    } finally {
      setLoading(false);
    }
  }, []);

  const clearChat = useCallback(() => {
    setMessages([
      {
        id: 'welcome',
        sender: 'assistant',
        text: "Welcome back to the NOC AI Assistant. Ask me questions about devices, active alerts, config logs, or interface telemetry.",
        timestamp: new Date(),
      }
    ]);
    setError(null);
  }, []);

  return {
    messages,
    loading,
    error,
    sendMessage,
    clearChat,
  };
}
