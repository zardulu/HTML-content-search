# HTML Viewer Demo

## Overview
The HTML viewer provides a Google-like search interface for website content with the ability to view raw HTML.

## Key Features

### 1. Clean Search Interface
- URL input with globe icon (🌐)
- Search input with magnifying glass icon (🔍)
- Blue "Search" button matching Google's design

### 2. Search Results Display
- Results show content previews with match percentages
- Green percentage badges (e.g., "95% match", "78% match")
- Path information showing where content was found
- Expandable "View HTML" sections

### 3. HTML Content Viewer
- Click "View HTML" to expand raw HTML content
- Monospace font display for code readability
- Navigation arrows (‹ ›) for browsing content sections
- Proper HTML escaping for safe display

### 4. Responsive Design
- Mobile-friendly layout
- Clean typography matching modern web standards
- Subtle shadows and hover effects

## Usage Example

1. **Enter URL**: `https://smarter.codes`
2. **Search Query**: `AI`
3. **View Results**: See matching content with percentages
4. **Expand HTML**: Click "View HTML" to see raw markup
5. **Navigate**: Use arrow buttons to browse content

## Technical Implementation

- **Frontend**: React with modern CSS styling
- **Backend**: FastAPI with HTML fetching endpoint
- **Search**: Semantic search with Weaviate vector database
- **Display**: Safe HTML rendering with proper escaping