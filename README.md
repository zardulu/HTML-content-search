# HTML Content Search Application

A single-page application that allows users to input a website URL and search query, returning the top 10 most relevant HTML content chunks using semantic search.

## Features

- **Frontend**: React-based SPA with clean, responsive UI
- **Backend**: FastAPI server with HTML parsing and semantic search
- **Vector Database**: Weaviate for semantic search and content indexing
- **Search**: Semantic similarity search using sentence transformers
- **HTML Viewer**: Interactive HTML content viewer with expandable results
- **Real-time Search**: Live search results with match percentage scoring

## Prerequisites

- Node.js (v16 or higher)
- Python 3.8+
- Docker and Docker Compose (for Weaviate)

## Setup Instructions

### Quick Start (Recommended)
```bash
# Make sure Docker is running, then:
./start.sh
```

This script will automatically:
- Start Weaviate vector database
- Set up Python virtual environment and install dependencies
- Start the backend API server
- Install npm dependencies and start the frontend

### Manual Setup

#### 1. Start Weaviate Vector Database
```bash
docker-compose up -d
```

#### 2. Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

#### 3. Frontend Setup (in a new terminal)
```bash
cd frontend
npm install
npm start
```

### Verify Setup
```bash
python3 test_setup.py
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Weaviate: http://localhost:8080

## Usage

1. Enter a website URL in the first input field (e.g., https://smarter.codes)
2. Enter your search query in the second input field (e.g., "AI")
3. Click "Search" to get the top 10 most relevant content chunks
4. Results will display with:
   - Content preview and match percentage
   - Path information showing where the content was found
   - "View HTML" button to expand and see raw HTML content
   - Navigation controls for browsing through HTML sections

## Architecture

- **Frontend**: React with Axios for API calls
- **Backend**: FastAPI with BeautifulSoup for HTML parsing
- **Tokenization**: tiktoken for accurate token counting
- **Vector DB**: Weaviate with sentence-transformers for embeddings
- **Search**: Semantic similarity search with relevance scoring

## API Endpoints

- `POST /search`: Main search endpoint
  - Body: `{"url": "string", "query": "string"}`
  - Returns: Top 10 matching content chunks with scores
- `GET /fetch-html`: Fetch raw HTML content
  - Query: `url` parameter
  - Returns: Raw HTML content for viewing