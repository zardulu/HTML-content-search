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
    html_context: str = ""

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
                },
                {
                    "name": "html_context",
                    "dataType": ["text"],
                    "description": "HTML context around the content"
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

def extract_content_blocks(html: str) -> List[Dict]:
    """Extract content blocks with their HTML context and text content"""
    try:
        soup = BeautifulSoup(html, 'html5lib')
        
        # Remove unwanted elements
        for element in soup(["script", "style", "nav", "footer", "header", "aside", "noscript"]):
            element.decompose()
        
        content_blocks = []
        
        # Find content-rich elements (divs, sections, articles, main, p tags)
        content_elements = soup.find_all(['div', 'section', 'article', 'main', 'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        
        for element in content_elements:
            # Get the text content of this element
            text_content = element.get_text(strip=True)
            
            # Skip if too short or likely not meaningful content
            if len(text_content) < 50:
                continue
                
            # Skip if it's mostly navigation or metadata
            if any(keyword in text_content.lower() for keyword in ['cookie', 'privacy policy', 'terms of service', 'navigation', 'menu']):
                continue
            
            # Clean up the text
            cleaned_text = re.sub(r'\s+', ' ', text_content).strip()
            
            # Get the HTML context - find the most specific container
            html_context = str(element)
            
            # If the element is too large, try to find a more specific container
            if len(html_context) > 1000:
                # Look for child elements that might contain the core content
                for child in element.find_all(['div', 'p', 'section'], recursive=False):
                    child_text = child.get_text(strip=True)
                    if len(child_text) > 30 and child_text in cleaned_text:
                        html_context = str(child)
                        break
            
            content_blocks.append({
                'text': cleaned_text,
                'html': html_context,
                'element_tag': element.name,
                'element_classes': element.get('class', [])
            })
        
        return content_blocks
        
    except Exception as e:
        logger.error(f"Error extracting content blocks: {e}")
        return []

def create_content_chunks(content_blocks: List[Dict], max_tokens: int = 400) -> List[Dict]:
    """Create searchable chunks from content blocks while preserving HTML context"""
    try:
        chunks = []
        
        for block in content_blocks:
            text = block['text']
            html_context = block['html']
            
            # If the block is small enough, use it as is
            if len(tokenizer.encode(text)) <= max_tokens:
                chunks.append({
                    'text': text,
                    'html_context': html_context,
                    'token_count': len(tokenizer.encode(text))
                })
                continue
            
            # For larger blocks, split by sentences but try to keep semantic coherence
            sentences = re.split(r'(?<=[.!?])\s+', text)
            current_chunk = ""
            current_sentences = []
            
            for sentence in sentences:
                sentence = sentence.strip()
                if not sentence:
                    continue
                
                test_chunk = current_chunk + " " + sentence if current_chunk else sentence
                token_count = len(tokenizer.encode(test_chunk))
                
                if token_count <= max_tokens:
                    current_chunk = test_chunk
                    current_sentences.append(sentence)
                else:
                    # Save current chunk if it has content
                    if current_chunk:
                        # Create a more focused HTML context for this chunk
                        focused_html = create_focused_html_context(html_context, current_chunk)
                        chunks.append({
                            'text': current_chunk,
                            'html_context': focused_html,
                            'token_count': len(tokenizer.encode(current_chunk))
                        })
                    
                    # Start new chunk
                    current_chunk = sentence
                    current_sentences = [sentence]
            
            # Add the last chunk
            if current_chunk:
                focused_html = create_focused_html_context(html_context, current_chunk)
                chunks.append({
                    'text': current_chunk,
                    'html_context': focused_html,
                    'token_count': len(tokenizer.encode(current_chunk))
                })
        
        return chunks
        
    except Exception as e:
        logger.error(f"Error creating content chunks: {e}")
        return []

def create_focused_html_context(html_context: str, text_content: str) -> str:
    """Create a focused HTML context that highlights the specific content"""
    try:
        soup = BeautifulSoup(html_context, 'html5lib')
        
        # Find the most specific element that contains our text
        text_words = text_content.split()[:10]  # Use first 10 words for matching
        search_text = ' '.join(text_words).lower()
        
        best_match = None
        best_match_score = 0
        
        # Look for elements that contain our text
        for element in soup.find_all(['div', 'p', 'section', 'article', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            element_text = element.get_text().lower()
            
            # Calculate how much of our search text is in this element
            words_found = sum(1 for word in text_words if word.lower() in element_text)
            match_score = words_found / len(text_words)
            
            if match_score > best_match_score and match_score > 0.3:  # At least 30% match
                best_match = element
                best_match_score = match_score
        
        if best_match:
            # Clean up the HTML and format it nicely
            html_str = str(best_match)
            
            # If it's too long, try to truncate intelligently
            if len(html_str) > 800:
                # Try to find a good breaking point
                soup_element = BeautifulSoup(html_str, 'html5lib')
                
                # Look for paragraph or div breaks
                for child in soup_element.find_all(['p', 'div']):
                    child_text = child.get_text()
                    if any(word.lower() in child_text.lower() for word in text_words[:5]):
                        return str(child)
                
                # If no good break found, truncate at tag boundary
                truncated = html_str[:600]
                last_tag_end = truncated.rfind('>')
                if last_tag_end > 0:
                    return truncated[:last_tag_end + 1] + "\n  <!-- truncated -->\n</div>"
            
            return html_str
        
        # Fallback: create a simple HTML representation
        return f'<div class="content-block">\n  <p>{text_content[:300]}{"..." if len(text_content) > 300 else ""}</p>\n</div>'
        
    except Exception as e:
        logger.error(f"Error creating focused HTML context: {e}")
        return f'<div class="content-block">\n  <p>{text_content[:300]}{"..." if len(text_content) > 300 else ""}</p>\n</div>'

def index_content_chunks(content_chunks: List[Dict], url: str):
    """Index content chunks in Weaviate with their HTML context"""
    try:
        # Create schema
        create_schema()
        
        # Index chunks
        with client.batch as batch:
            for chunk in content_chunks:
                embedding = model.encode(chunk['text']).tolist()
                
                batch.add_data_object(
                    data_object={
                        "content": chunk['text'],
                        "url": url,
                        "token_count": chunk['token_count'],
                        "html_context": chunk['html_context']
                    },
                    class_name="HtmlChunk",
                    vector=embedding
                )
        
        logger.info(f"Indexed {len(content_chunks)} content chunks")
    except Exception as e:
        logger.error(f"Error indexing content chunks: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to index content: {str(e)}")

def search_chunks(query: str, limit: int = 10) -> List[SearchResult]:
    """Search for relevant chunks"""
    try:
        query_embedding = model.encode(query).tolist()
        
        result = client.query.get("HtmlChunk", ["content", "token_count", "html_context"]) \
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
                    token_count=item["token_count"],
                    html_context=item.get("html_context", "")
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

@app.get("/fetch-html")
async def fetch_html(url: str):
    """Fetch raw HTML content from URL"""
    try:
        html_content = fetch_html_content(url)
        return {"html": html_content, "url": url}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching HTML: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch HTML: {str(e)}")

@app.post("/search", response_model=List[SearchResult])
async def search_content(request: SearchRequest):
    """Main search endpoint"""
    if not client or not model or not tokenizer:
        raise HTTPException(status_code=500, detail="Service components not initialized")
    
    try:
        # Fetch and extract content blocks
        logger.info(f"Fetching content from: {request.url}")
        html_content = fetch_html_content(request.url)
        content_blocks = extract_content_blocks(html_content)
        
        if not content_blocks:
            raise HTTPException(status_code=400, detail="No content blocks found at the provided URL")
        
        # Create searchable chunks with HTML context
        content_chunks = create_content_chunks(content_blocks)
        logger.info(f"Created {len(content_chunks)} content chunks from {len(content_blocks)} blocks")
        
        if not content_chunks:
            raise HTTPException(status_code=400, detail="Failed to create content chunks")
        
        # Index chunks in Weaviate
        index_content_chunks(content_chunks, request.url)
        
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