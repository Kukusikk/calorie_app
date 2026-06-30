import React, { useState, useEffect } from 'react';
import config from './config';

function App() {
  const [message, setMessage] = useState('Loading...');
  const [error, setError] = useState(null);

  useEffect(() => {
    const url = `${config.backendApiUrl}/api/health`;

    // Запрос к нашему API
    fetch(url)
      .then(response => {
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        return response.json();
      })
      .then(data => {
        setMessage(data.message);
      })
      .catch(err => {
        setError(err.message);
        setMessage('Failed to connect to backend');
      });
  }, []);

  return (
    <div className="app-container">
      <h1>🥗 Calorie Calculator</h1>
      <div className="health-status">
        <h2>Backend Health Check</h2>
        {error ? (
          <p className="error">❌ {error}</p>
        ) : (
          <p className="success">✅ {message}</p>
        )}
      </div>
      <p className="hint">This is the first iteration — backend and frontend are connected!</p>
    </div>
  );
}

export default App;