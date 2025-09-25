# Usage Examples

## Sample URLs and Queries to Test

### Example 1: Wikipedia Article
- **URL**: `https://en.wikipedia.org/wiki/Artificial_intelligence`
- **Query**: `machine learning algorithms`
- **Expected**: Content chunks about ML algorithms, neural networks, etc.

### Example 2: News Website
- **URL**: `https://www.bbc.com/news`
- **Query**: `climate change`
- **Expected**: Recent news articles about climate and environmental topics

### Example 3: Documentation Site
- **URL**: `https://docs.python.org/3/tutorial/`
- **Query**: `functions and classes`
- **Expected**: Python tutorial sections about functions and OOP

### Example 4: Blog Post
- **URL**: `https://blog.openai.com`
- **Query**: `GPT models`
- **Expected**: Content about GPT and language models

## How to Interpret Results

### Relevance Score
- **90-100%**: Highly relevant, contains exact or very similar terms
- **70-89%**: Good relevance, semantically related content
- **50-69%**: Moderate relevance, some contextual similarity
- **Below 50%**: Lower relevance, may contain tangentially related content

### Token Count
- Shows the size of each content chunk
- Maximum 500 tokens per chunk as configured
- Helps understand the amount of content in each result

## Tips for Better Results

1. **Use specific queries**: "React hooks useState" vs "React"
2. **Try semantic queries**: "password security" will find content about authentication, encryption, etc.
3. **Experiment with different phrasings**: "AI ethics" vs "artificial intelligence ethics"
4. **Check various content types**: News, documentation, blogs, academic papers

## Troubleshooting

### Common Issues
- **"Failed to fetch URL"**: Check if the URL is accessible and doesn't require authentication
- **"No content found"**: The page might be JavaScript-heavy or have no text content
- **Low relevance scores**: Try more specific or different query terms