from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
from bs4 import BeautifulSoup
import weaviate
from sentence_transformers import SentenceTransformer
import tiktoken
import re
from typing import List, Dict
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="HTML Content Search API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
try:
    client = weaviate.Client("http://localhost:8080")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    tokenizer = tiktoken.get_encoding("cl100k_base")
    logger.info("Successfully initialized Weaviate client and sentence transformer")
except Exception as e:
    logger.error(f"Failed to initialize components: {e}")
    client = None
    model = None
    tokenizer = None

class SearchRequest(BaseModel):
    url: str
    query: str

class SearchResult(BaseModel):
    content: str
    score: float
    token_count: int

def create_schema():
    """Create Weaviate schema for HTML chunks"""
    try:
        # Delete existing schema if it exists
        try:
            client.schema.delete_class("HtmlChunk")
        except:
            pass
        
        schema = {
            "class": "HtmlChunk",
            "description": "HTML content chunks for semantic search",
            "properties": [
                {
                    "name": "content",
                    "dataType": ["text"],
                    "description": "The HTML content chunk"
                },
                {
                    "name": "url",
                    "dataType": ["string"],
                    "description": "Source URL"
                },
                {
                    "name": "token_count",
                    "dataType": ["int"],
                    "description": "Number of tokens in the chunk"
                }
            ]
        }
        
        client.schema.create_class(schema)
        logger.info("Created Weaviate schema")
    except Exception as e:
        logger.error(f"Error creating schema: {e}")

def fetch_html_content(url: str) -> str:
    """Fetch HTML content from URL"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        logger.error(f"Error fetching URL {url}: {e}")
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {str(e)}")

def clean_html_content(html: str) -> str:
    """Clean HTML content and extract text"""
    try:
        soup = BeautifulSoup(html, 'html5lib')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Get text content
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    except Exception as e:
        logger.error(f"Error cleaning HTML: {e}")
        return ""

def tokenize_content(content: str, max_tokens: int = 500) -> List[str]:
    """Split content into chunks of max_tokens"""
    try:
        # Split into sentences first
        sentences = re.split(r'[.!?]+', content)
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # Check if adding this sentence would exceed token limit
            test_chunk = current_chunk + " " + sentence if current_chunk else sentence
            token_count = len(tokenizer.encode(test_chunk))
            
            if token_count <= max_tokens:
                current_chunk = test_chunk
            else:
                # Save current chunk if it has content
                if current_chunk:
                    chunks.append(current_chunk)
                
                # Start new chunk with current sentence
                # If single sentence is too long, truncate it
                if len(tokenizer.encode(sentence)) > max_tokens:
                    tokens = tokenizer.encode(sentence)[:max_tokens]
                    sentence = tokenizer.decode(tokens)
                
                current_chunk = sentence
        
        # Add the last chunk
        if current_chunk:
            chunks.append(current_chunk)
        
        return chunks
    except Exception as e:
        logger.error(f"Error tokenizing content: {e}")
        return []

def index_chunks(chunks: List[str], url: str):
    """Index chunks in Weaviate"""
    try:
        # Create schema
        create_schema()
        
        # Index chunks
        with client.batch as batch:
            for i, chunk in enumerate(chunks):
                token_count = len(tokenizer.encode(chunk))
                embedding = model.encode(chunk).tolist()
                
                batch.add_data_object(
                    data_object={
                        "content": chunk,
                        "url": url,
                        "token_count": token_count
                    },
                    class_name="HtmlChunk",
                    vector=embedding
                )
        
        logger.info(f"Indexed {len(chunks)} chunks")
    except Exception as e:
        logger.error(f"Error indexing chunks: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to index content: {str(e)}")

def search_chunks(query: str, limit: int = 10) -> List[SearchResult]:
    """Search for relevant chunks"""
    try:
        query_embedding = model.encode(query).tolist()
        
        result = client.query.get("HtmlChunk", ["content", "token_count"]) \
            .with_near_vector({"vector": query_embedding}) \
            .with_additional(["distance"]) \
            .with_limit(limit) \
            .do()
        
        search_results = []
        if result.get("data", {}).get("Get", {}).get("HtmlChunk"):
            for item in result["data"]["Get"]["HtmlChunk"]:
                # Convert distance to similarity score (lower distance = higher similarity)
                distance = item["_additional"]["distance"]
                score = max(0, 1 - distance)  # Convert to 0-1 similarity score
                
                search_results.append(SearchResult(
                    content=item["content"],
                    score=round(score, 4),
                    token_count=item["token_count"]
                ))
        
        return search_results
    except Exception as e:
        logger.error(f"Error searching chunks: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.get("/")
async def root():
    return {"message": "HTML Content Search API"}

@app.get("/health")
async def health_check():
    try:
        if client and client.is_ready():
            return {"status": "healthy", "weaviate": "connected"}
        else:
            return {"status": "unhealthy", "weaviate": "disconnected"}
    except:
        return {"status": "unhealthy", "weaviate": "error"}

@app.post("/search", response_model=List[SearchResult])
async def search_content(request: SearchRequest):
    """Main search endpoint"""
    if not client or not model or not tokenizer:
        raise HTTPException(status_code=500, detail="Service components not initialized")
    
    try:
        # Fetch and clean HTML content
        logger.info(f"Fetching content from: {request.url}")
        html_content = fetch_html_content(request.url)
        clean_content = clean_html_content(html_content)
        
        if not clean_content:
            raise HTTPException(status_code=400, detail="No content found at the provided URL")
        
        # Tokenize content into chunks
        chunks = tokenize_content(clean_content)
        logger.info(f"Created {len(chunks)} chunks")
        
        if not chunks:
            raise HTTPException(status_code=400, detail="Failed to create content chunks")
        
        # Index chunks in Weaviate
        index_chunks(chunks, request.url)
        
        # Search for relevant chunks
        results = search_chunks(request.query)
        
        logger.info(f"Found {len(results)} results for query: {request.query}")
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)