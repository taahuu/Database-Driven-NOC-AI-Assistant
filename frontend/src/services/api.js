/**
 * API Service wrapper for making requests to the FastAPI backend.
 */

export async function sendQuery(question, apiKey) {
  const headers = {
    'Content-Type': 'application/json',
  };
  
  if (apiKey) {
    headers['X-API-Key'] = apiKey;
  }
  
  try {
    const response = await fetch('/api/v1/query', {
      method: 'POST',
      headers,
      body: JSON.stringify({ question }),
    });
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: 'An unexpected network error occurred.' }));
      throw new Error(errorData.detail || `Server error: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('API Query Error:', error);
    throw error;
  }
}

export async function fetchIntents() {
  try {
    const response = await fetch('/api/v1/intents');
    if (!response.ok) {
      throw new Error('Failed to load whitelisted intent definitions.');
    }
    return await response.json();
  } catch (error) {
    console.error('API Intents Error:', error);
    throw error;
  }
}
