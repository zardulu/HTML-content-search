import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

const API_BASE_URL = 'http://localhost:8000';

function App() {
  const [url, setUrl] = useState('');
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!url || !query) {
      setError('Please fill in both URL and search query');
      return;
    }

    setLoading(true);
    setError('');
    setResults([]);

    try {
      const response = await axios.post(`${API_BASE_URL}/search`, {
        url: url,
        query: query
      });

      setResults(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred while searching');
    } finally {
      setLoading(false);
    }
  };

  const truncateContent = (content, maxLength = 300) => {
    if (content.length <= maxLength) return content;
    return content.substring(0, maxLength) + '...';
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>HTML Content Search</h1>
        <p>Search for content within any website using semantic search</p>
      </header>

      <main className="App-main">
        <form onSubmit={handleSubmit} className="search-form">
          <div className="form-group">
            <label htmlFor="url">Website URL:</label>
            <input
              type="url"
              id="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://example.com"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="query">Search Query:</label>
            <input
              type="text"
              id="query"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Enter your search terms..."
              required
            />
          </div>

          <button type="submit" disabled={loading} className="search-button">
            {loading ? 'Searching...' : 'Search'}
          </button>
        </form>

        {error && (
          <div className="error-message">
            <p>{error}</p>
          </div>
        )}

        {results.length > 0 && (
          <div className="results-section">
            <h2>Search Results ({results.length} matches found)</h2>
            <div className="results-grid">
              {results.map((result, index) => (
                <div key={index} className="result-card">
                  <div className="result-header">
                    <span className="result-rank">#{index + 1}</span>
                    <span className="result-score">
                      Score: {(result.score * 100).toFixed(1)}%
                    </span>
                    <span className="token-count">
                      {result.token_count} tokens
                    </span>
                  </div>
                  <div className="result-content">
                    <p>{truncateContent(result.content)}</p>
                  </div>
                  {result.content.length > 300 && (
                    <button 
                      className="expand-button"
                      onClick={() => {
                        const card = document.querySelectorAll('.result-card')[index];
                        const content = card.querySelector('.result-content p');
                        const button = card.querySelector('.expand-button');
                        
                        if (content.textContent.endsWith('...')) {
                          content.textContent = result.content;
                          button.textContent = 'Show Less';
                        } else {
                          content.textContent = truncateContent(result.content);
                          button.textContent = 'Show More';
                        }
                      }}
                    >
                      Show More
                    </button>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {loading && (
          <div className="loading-spinner">
            <div className="spinner"></div>
            <p>Fetching and analyzing content...</p>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;