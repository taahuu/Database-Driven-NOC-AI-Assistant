import { useState, useEffect } from 'react';

const STORAGE_KEY = 'noc_api_key';
const DEFAULT_KEY = 'noc-dev-secret-key-12345'; // Matching settings.X_API_KEY for dev onboarding

export function useAuth() {
  const [apiKey, setApiKey] = useState(() => {
    // Attempt to load from storage
    return localStorage.getItem(STORAGE_KEY) || DEFAULT_KEY;
  });

  const saveApiKey = (newKey) => {
    const trimmed = newKey.trim();
    setApiKey(trimmed);
    localStorage.setItem(STORAGE_KEY, trimmed);
  };

  const resetApiKey = () => {
    setApiKey(DEFAULT_KEY);
    localStorage.removeItem(STORAGE_KEY);
  };

  return {
    apiKey,
    setApiKey: saveApiKey,
    resetApiKey,
    isDefaultKey: apiKey === DEFAULT_KEY,
  };
}
