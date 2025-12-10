# Troubleshooting & Best Practices

## 🆘 Common Issues & Solutions

### Installation Issues

#### ❌ "ModuleNotFoundError: No module named 'sentence_transformers'"
**Solution:**
```bash
pip install sentence-transformers
# Or reinstall all dependencies
pip install -r requirements.txt
```

#### ❌ "pip install hangs or is very slow"
**Solution:**
```bash
# Use a different index
pip install -i https://pypi.org/simple/ -r requirements.txt

# Or upgrade pip
python -m pip install --upgrade pip
```

#### ❌ "SentenceTransformer model download fails"
**Solution:**
```bash
# Pre-download the model
from sentence_transformers import SentenceTransformer
model = SentenceTransformer("all-MiniLM-L6-v2")  # Downloads ~80MB

# If behind proxy, configure:
# export HTTP_PROXY=your_proxy
# export HTTPS_PROXY=your_proxy
```

---

### MongoDB Connection Issues

#### ❌ "Could not connect to MongoDB Atlas"
**Check:**
1. ✅ Connection string format is correct
   - Should start with: `mongodb+srv://`
   - Include username and password
   - Contain cluster address

2. ✅ IP is whitelisted
   - Go to MongoDB Atlas → Security → Network Access
   - Add your IP (or 0.0.0.0/0 for anywhere)
   - Wait 2-3 minutes for changes

3. ✅ Username and password are URL-encoded
   - `@` → `%40`
   - `:` → `%3A`
   - etc.

4. ✅ Database exists
   - System creates `rag_database` automatically
   - But connection string format must be valid

**Example valid string:**
```
mongodb+srv://user:password@cluster0.abc123.mongodb.net/?retryWrites=true&w=majority
```

#### ❌ "Connection timeout after 5000ms"
**Solution:**
1. Check your internet connection
2. Verify MongoDB cluster is running
3. Disable VPN or proxy temporarily
4. Increase timeout in code:
   ```python
   client = MongoClient(uri, serverSelectionTimeoutMS=10000)
   ```

#### ❌ "Authentication failed"
**Check:**
- Username and password are correct
- Special characters are URL-encoded
- User has database access permissions
- Database is not locked or suspended

---

### Groq API Issues

#### ❌ "GROQ_API_KEY not found in .env"
**Solution:**
1. Create `.env` file in project root
2. Add: `GROQ_API_KEY=your-actual-key`
3. Don't use quotes: ✅ `GROQ_API_KEY=gsk_...` ❌ `GROQ_API_KEY="gsk_..."`
4. Restart Streamlit app

#### ❌ "Invalid API key"
**Check:**
1. Get fresh key from https://console.groq.com/keys
2. Ensure key hasn't been revoked
3. Verify no extra spaces or newlines
4. Key should start with `gsk_`

#### ❌ "Rate limit exceeded"
**Solution:**
1. Wait a few minutes before retrying
2. Reduce number of queries
3. Batch process queries instead
4. Consider upgrading Groq plan

#### ❌ "Model not found (mixtral-8x7b-32768)"
**Solution:**
- Use available models:
  ```python
  models = [
      "mixtral-8x7b-32768",
      "llama2-70b-4096", 
      "gemma-7b-it"
  ]
  ```
- Check Groq docs for current models

#### ❌ "Slow Groq responses"
**Solution:**
1. Groq API can be slow during peak hours
2. Try a different model (gemma-7b-it is fastest)
3. Reduce max_tokens if not needed
4. Check your internet speed

---

### Data & Retrieval Issues

#### ❌ "No documents found in MongoDB"
**Check:**
1. Run the notebook first: `jupyter notebook rag.ipynb`
2. Execute all cells in the notebook
3. Verify documents were inserted:
   ```python
   collection.count_documents({})
   ```
4. Check if using correct database/collection names

#### ❌ "Wrong documents are being retrieved"
**Reasons & Solutions:**
1. **Bad document quality**
   - Load higher quality documents
   - Improve text preprocessing
   
2. **Poor chunk size**
   - Increase chunk_size: 300-500 characters
   - Reduce overlap if too redundant
   
3. **Low relevance threshold**
   - Increase k_results temporarily
   - Check if documents match query topic

4. **Model limitations**
   - Try different embedding model
   - Use hybrid search (keyword + vector)

#### ❌ "Embedding generation is very slow"
**Solution:**
1. Use GPU if available:
   ```python
   model = SentenceTransformer("all-MiniLM-L6-v2")
   model.to("cuda")  # If GPU available
   ```
2. Use a smaller model (fewer parameters)
3. Batch process embeddings
4. Cache embeddings to avoid recomputation

#### ❌ "Out of memory when processing large PDFs"
**Solution:**
1. Process PDFs in smaller batches
2. Reduce chunk size
3. Use a different embedding model
4. Split PDF into multiple files

---

### Streamlit App Issues

#### ❌ "App shows 'Please configure MongoDB URI and Groq API Key'"
**Check:**
1. `.env` file exists in project root
2. File contains both keys (not just one)
3. Keys are not empty or set to "your-key-here"
4. Restart Streamlit app after modifying `.env`

#### ❌ "Streamlit not starting"
**Solution:**
```bash
# Install Streamlit
pip install streamlit

# Run with more verbosity
streamlit run app.py --logger.level=debug

# Try different port if 8501 is in use
streamlit run app.py --server.port 8502
```

#### ❌ "App runs but shows blank screen"
**Solution:**
1. Check browser console for JavaScript errors
2. Clear browser cache (Ctrl+Shift+Del)
3. Try incognito/private window
4. Check Streamlit logs in terminal

#### ❌ "Chat history not persisting"
**Note:** Streamlit resets on each change by design.
- Use session state (already implemented)
- To persist across sessions, save to file/DB

#### ❌ "Retrieved documents panel empty"
**Reasons:**
1. No documents in MongoDB
2. Query has no similar documents
3. Similarity threshold is too high
4. Collection name mismatch

---

### Performance Issues

#### ❌ "Responses are very slow (>10 seconds)"
**Profile the issue:**
```python
import time

# Test each component
start = time.time()
embedding = get_embedding(query)
print(f"Embedding: {time.time() - start:.2f}s")

start = time.time()
docs = simple_vector_search(query, collection, model, k=3)
print(f"Search: {time.time() - start:.2f}s")

start = time.time()
answer = generate_answer(query, docs, key, model)
print(f"LLM: {time.time() - start:.2f}s")
```

**By component:**
- **Embedding slow**: Use smaller model or GPU
- **Search slow**: Reduce document count or use indexes
- **LLM slow**: Use faster model (Gemma) or increase timeout

#### ❌ "High latency between requests"
**Solution:**
1. Cache embeddings for common queries
2. Keep MongoDB connection open
3. Batch process queries if possible
4. Use connection pooling

#### ❌ "High CPU or memory usage"
**Solution:**
1. Reduce number of concurrent searches
2. Use smaller embedding model
3. Implement query result caching
4. Monitor with `ps` or Task Manager

---

## ✅ Best Practices

### Document Preparation
```
✅ DO
- Use high-quality, well-structured documents
- Ensure consistent formatting
- Include relevant metadata (source, date, etc.)
- Test with small sample first

❌ DON'T
- Use scanned/image-only PDFs
- Mix multiple unrelated topics in one document
- Use very large chunk sizes (>1000 chars)
- Ignore document quality
```

### Query Optimization
```
✅ DO
- Use specific, clear questions
- Include context in your question
- Ask one question at a time
- Use domain-specific terminology

❌ DON'T
- Ask vague questions ("Tell me everything")
- Ask multiple questions at once
- Use ambiguous terminology
- Ask outside document scope
```

### Configuration
```
✅ DO
- Use strong MongoDB credentials
- Keep API keys in .env (never commit)
- Use IP whitelisting for MongoDB
- Test configuration before deployment

❌ DON'T
- Hard-code API keys in source
- Commit .env to version control
- Use weak passwords
- Share API keys publicly
```

### Monitoring
```
✅ DO
- Check response quality regularly
- Monitor error rates
- Track response times
- Gather user feedback

❌ DON'T
- Ignore failing requests silently
- Deploy without testing
- Ignore performance degradation
- Assume quality without validation
```

---

## 🔍 Debugging Tips

### Enable Debug Logging
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Test Each Component Separately
```python
# Test embedding
embedding = get_embedding("test")
print(f"Embedding shape: {len(embedding)}")

# Test MongoDB
client = get_mongo_client()
print(f"Connected: {client is not None}")

# Test Groq
from groq import Groq
groq = Groq(api_key=key)
print(f"Groq client ready: {groq is not None}")
```

### Validate Data
```python
# Check document format
doc = collection.find_one({})
print(f"Keys: {list(doc.keys())}")
print(f"Text length: {len(doc.get('text', ''))}")
print(f"Embedding dimensions: {len(doc.get('embedding', []))}")
```

### Check Similarity Scores
```python
# Inspect cosine similarity values
results = simple_vector_search(query, collection, model, k=10)
for doc in results:
    print(f"Similarity: {doc.get('similarity', 'N/A')}")
```

---

## 📊 Performance Tuning

### For Speed
```python
# Reduce search scope
k_results = 2  # Instead of 5

# Use faster model
model_name = "gemma-7b-it"  # Instead of mixtral

# Reduce max tokens
max_tokens = 256  # Instead of 1024
```

### For Quality
```python
# More documents for context
k_results = 7  # Instead of 3

# Use better model
model_name = "mixtral-8x7b-32768"

# Allow more tokens
max_tokens = 2048
```

### For Cost
```python
# Fewer API calls
cache_embeddings = True
k_results = 2

# Use cheaper model (if available)
model_name = "gemma-7b-it"
```

---

## 🚀 Deployment Checklist

- [ ] All dependencies installed
- [ ] .env file configured with real keys
- [ ] MongoDB connection tested
- [ ] Groq API key validated
- [ ] Documents loaded to MongoDB
- [ ] App tested locally
- [ ] Chat history working
- [ ] Error handling in place
- [ ] Performance acceptable
- [ ] Security review done

---

## 📞 Getting Help

If you still have issues:

1. **Check the docs:**
   - README.md - Overview
   - QUICKSTART.md - Getting started
   - ARCHITECTURE.md - System design
   - EXAMPLES.md - Usage examples

2. **Check external docs:**
   - Groq: https://console.groq.com/docs
   - MongoDB: https://docs.mongodb.com
   - Streamlit: https://docs.streamlit.io

3. **Debug systematically:**
   - Test one component at a time
   - Check error messages carefully
   - Enable debug logging
   - Verify all credentials

4. **Common mistakes:**
   - Forgot to run notebook first
   - .env file in wrong location
   - API keys not valid/configured
   - MongoDB IP not whitelisted

---

## 💡 Pro Tips

1. **Batch Processing:**
   ```python
   queries = ["Q1", "Q2", "Q3"]
   for q in queries:
       answer = generate_answer(q, simple_vector_search(q))
   ```

2. **Caching:**
   ```python
   @cache
   def cached_search(query):
       return simple_vector_search(query)
   ```

3. **Error Handling:**
   ```python
   try:
       answer = generate_answer(query, docs)
   except Exception as e:
       answer = f"Error: {str(e)}"
   ```

4. **Monitoring:**
   ```python
   import time
   start = time.time()
   # ... operation ...
   print(f"Took: {time.time() - start:.2f}s")
   ```

---

Happy troubleshooting! 🔧
