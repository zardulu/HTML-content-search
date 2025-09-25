import { useState } from 'react';
import axios from 'axios';
import './App.css';

const API_BASE_URL = 'http://localhost:8000';

function App() {
  const [url, setUrl] = useState('https://smarter.codes');
  const [query, setQuery] = useState('AI');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [expandedResults, setExpandedResults] = useState(new Set());

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!url || !query) {
      setError('Please fill in both URL and search query');
      return;
    }

    setLoading(true);
    setError('');
    setResults([]);
    setExpandedResults(new Set());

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

  const toggleExpanded = async (index) => {
    const newExpanded = new Set(expandedResults);
    if (newExpanded.has(index)) {
      newExpanded.delete(index);
    } else {
      newExpanded.add(index);
    }
    setExpandedResults(newExpanded);
  };

  const formatHtmlForDisplay = (htmlContext) => {
    if (!htmlContext) return [];
    
    try {
      // Clean up the HTML and format it nicely
      let formattedHtml = htmlContext;
      
      // Add line breaks after closing tags for better readability
      formattedHtml = formattedHtml.replace(/></g, '>\n<');
      
      // Split into lines and clean up
      const lines = formattedHtml.split('\n').map(line => line.trim()).filter(line => line);
      
      // Add proper indentation
      let indentLevel = 0;
      return lines.map(line => {
        // Decrease indent for closing tags
        if (line.startsWith('</')) {
          indentLevel = Math.max(0, indentLevel - 1);
        }
        
        const indentedLine = '  '.repeat(indentLevel) + line;
        
        // Increase indent for opening tags (but not self-closing)
        if (line.startsWith('<') && !line.startsWith('</') && !line.endsWith('/>') && !line.includes('</')) {
          indentLevel++;
        }
        
        return indentedLine;
      });
    } catch (error) {
      console.error('Error formatting HTML:', error);
      return [htmlContext]; // Return as-is if formatting fails
    }
  };

  const highlightSearchTerms = (htmlLine, searchQuery) => {
    if (!searchQuery) return htmlLine;
    
    const terms = searchQuery.toLowerCase().split(' ');
    let highlighted = htmlLine;
    
    terms.forEach(term => {
      if (term.length > 2) { // Only highlight terms longer than 2 characters
        const regex = new RegExp(`(${term})`, 'gi');
        highlighted = highlighted.replace(regex, '<mark>$1</mark>');
      }
    });
    
    return highlighted;
  };



  return (
    <div className="App">
      <div className="container">
        <header className="header">
          <h1>Website Content Search</h1>
          <p>Search through website content with precision</p>
        </header>

        <div className="search-section">
          <div className="url-input-container">
            <div className="url-icon">🌐</div>
            <input
              type="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://smarter.codes"
              className="url-input"
            />
          </div>

          <div className="search-input-container">
            <div className="search-icon">🔍</div>
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="AI"
              className="search-input"
            />
            <button 
              onClick={handleSubmit} 
              disabled={loading}
              className="search-button"
            >
              Search
            </button>
          </div>
        </div>

        {error && (
          <div className="error-message">
            <p>{error}</p>
          </div>
        )}

        {loading && (
          <div className="loading-section">
            <div className="loading-spinner">
              <div className="spinner"></div>
            </div>
            <p>Analyzing website content...</p>
          </div>
        )}

        {results.length > 0 && (
          <div className="results-section">
            <h2>Search Results</h2>
            <div className="results-list">
              {results.map((result, index) => (
                <div key={index} className="result-item">
                  <div className="result-header">
                    <div className="result-title">
                      {result.content.length > 120 ? 
                        result.content.substring(0, 120) + '...' : 
                        result.content}
                    </div>
                    <div className="match-percentage">
                      {Math.round(result.score * 100)}% match
                    </div>
                  </div>
                  


                  <div className="result-actions">
                    <button 
                      className="view-html-button"
                      onClick={() => toggleExpanded(index)}
                    >
                      <span className="dropdown-arrow">
                        {expandedResults.has(index) ? '▲' : '▼'}
                      </span>
                      View HTML
                    </button>
                  </div>

                  {expandedResults.has(index) && (
                    <div className="html-preview">
                      {result.html_context ? (
                        <div className="html-code">
                          <div className="html-header">
                            <span className="html-label">HTML Context</span>
                            <span className="content-info">{result.token_count} tokens</span>
                          </div>
                          <div className="html-content-area">
                            {formatHtmlForDisplay(result.html_context).map((line, lineIndex) => (
                              <div key={lineIndex} className="html-line">
                                <span className="line-number">{lineIndex + 1}</span>
                                <span 
                                  className="html-content"
                                  dangerouslySetInnerHTML={{
                                    __html: highlightSearchTerms(
                                      line.replace(/</g, '&lt;').replace(/>/g, '&gt;'),
                                      query
                                    )
                                  }}
                                />
                              </div>
                            ))}
                          </div>
                        </div>
                      ) : (
                        <div className="html-code">
                          <div className="html-header">
                            <span className="html-label">Generated HTML</span>
                          </div>
                          <div className="html-content-area">
                            <div className="html-line">
                              <span className="line-number">1</span>
                              <span className="html-content">&lt;div class="content-match"&gt;</span>
                            </div>
                            <div className="html-line">
                              <span className="line-number">2</span>
                              <span className="html-content">  &lt;p&gt;{result.content.substring(0, 100)}...&lt;/p&gt;</span>
                            </div>
                            <div className="html-line">
                              <span className="line-number">3</span>
                              <span className="html-content">&lt;/div&gt;</span>
                            </div>
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;