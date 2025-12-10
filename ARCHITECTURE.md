# RAG Architecture & Data Flow

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     STREAMLIT WEB APP                           │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                    Chat Interface                         │ │
│  │  - User input box                                         │ │
│  │  - Chat history display                                  │ │
│  │  - Retrieved documents panel                             │ │
│  └───────┬───────────────────────────────────────────────────┘ │
│          │                                                       │
│  ┌───────▼───────────────────────────────────────────────────┐ │
│  │              Configuration Sidebar                       │ │
│  │  - MongoDB URI input                                     │ │
│  │  - Groq API Key input                                   │ │
│  │  - Model selection                                       │ │
│  │  - Search parameters (k_results)                        │ │
│  └─────────────────────────────────────────────────────────┘ │
└──────────────┬──────────────────────────────────────────────────┘
               │
               │ User Query
               │
               ▼
┌──────────────────────────────────────────────────────────────────┐
│              PROCESSING PIPELINE                                │
│                                                                 │
│  ┌────────────────────────────────────────────────────────────┐│
│  │ 1. EMBEDDING GENERATION                                   ││
│  │    - Input: User query text                              ││
│  │    - Model: SentenceTransformer (all-MiniLM-L6-v2)      ││
│  │    - Output: 384-dimensional vector                      ││
│  └────────────┬───────────────────────────────────────────┬──┘│
│               │                                           │    │
│  ┌────────────▼───────────────────────────────────────────▼──┐│
│  │ 2. VECTOR SEARCH                                         ││
│  │    - Database: MongoDB Atlas                            ││
│  │    - Query: Find similar embeddings                     ││
│  │    - Metric: Cosine Similarity                          ││
│  │    - Result: Top-K documents                            ││
│  └────────────┬───────────────────────────────────────────────┘│
│               │                                                 │
│  ┌────────────▼───────────────────────────────────────────────┐│
│  │ 3. CONTEXT ASSEMBLY                                       ││
│  │    - Combine retrieved documents                         ││
│  │    - Create system prompt                                ││
│  │    - Build full query context                            ││
│  └────────────┬───────────────────────────────────────────────┘│
│               │                                                 │
│  ┌────────────▼───────────────────────────────────────────────┐│
│  │ 4. LLM INFERENCE                                          ││
│  │    - API: Groq                                           ││
│  │    - Model: Mixtral-8x7b / Llama2 / Gemma              ││
│  │    - Input: Prompt + Context                            ││
│  │    - Output: Generated answer                            ││
│  └────────────┬───────────────────────────────────────────────┘│
│               │                                                 │
│               ▼                                                 │
└──────────────────────────────────────────────────────────────────┘
               │
               │ Generated Answer
               │
               ▼
        ┌──────────────────┐
        │  Display Results │
        │  - Answer text   │
        │  - Source docs   │
        │  - Similarity    │
        └──────────────────┘
```

---

## 📊 Data Flow Diagram

```
INPUT PHASE (Notebook)
═══════════════════════════════════════════════════════════════════

PDF Document
     │
     ▼
PyPDFLoader (Load PDF from URL or local path)
     │
     ├─► Load 20 pages
     │
     ▼
RecursiveCharacterTextSplitter
     │
     ├─► Chunk size: 400 characters
     ├─► Overlap: 20 characters
     │
     ▼
Clean Document Chunks (≈100 chunks)
     │
     ▼
Batch Processing
     │
     ├─► For each chunk:
     │   │
     │   ├─► SentenceTransformer.encode()
     │   │
     │   └─► Generate 384-dim embedding
     │
     ▼
Document Records
{
    "text": "MongoDB is...",
    "embedding": [0.234, -0.123, ...],  // 384 dimensions
    "metadata": {
        "source": "pdf_name.pdf",
        "page": 5
    }
}
     │
     ▼
MongoDB Insert Many
     │
     ├─► Database: rag_database
     ├─► Collection: documents
     │
     ▼
✅ ~100 documents stored with embeddings


QUERY PHASE (Streamlit App)
═══════════════════════════════════════════════════════════════════

User Question: "What is MongoDB?"
     │
     ▼
Query Embedding
     │
     ├─► SentenceTransformer.encode(question)
     │
     └─► [0.156, -0.098, ...] // 384-dim vector
     │
     ▼
MongoDB Vector Search
     │
     ├─► Read all documents
     ├─► Calculate cosine_similarity(query, doc[i])
     │
     ▼
Similarity Scores
     │
     ├─► Document 1: 0.892 ✓ (HIGH)
     ├─► Document 2: 0.756 ✓
     ├─► Document 3: 0.641 ✓
     ├─► Document 4: 0.423
     ├─► Document 5: 0.312
     │
     ▼
Top-K Documents (k=3)
     │
     ├─► [Document 1, Document 2, Document 3]
     │
     ▼
Context Building
     │
     ├─► Concatenate top documents
     │
     ▼
Prompt Construction
     │
     ├─► System prompt
     ├─► Context (top 3 documents)
     ├─► User question
     │
     ▼
Groq API Call
     │
     ├─► Model: mixtral-8x7b-32768
     ├─► Max tokens: 1024
     │
     ▼
Generated Answer
     │
     "MongoDB is a popular NoSQL database..."
     │
     ▼
Display in Streamlit
     │
     ├─► Answer text
     ├─► Retrieved documents
     └─► Chat history
```

---

## 🔗 Component Interactions

```
┌──────────────────┐
│  SentenceModel   │
│  (Embedding)     │
└────────┬─────────┘
         │ encode(text)
         │ → 384-dim vector
         │
         ├─────────────────────┬──────────────────┐
         │                     │                  │
         ▼                     ▼                  ▼
    ┌─────────────┐       ┌──────────┐      ┌─────────────┐
    │ Training    │       │ Inference│      │  Similarity │
    │ Documents   │       │ Search   │      │ Calculation │
    └─────────────┘       └──────────┘      └─────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────┐
│           MongoDB Atlas Database                        │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Collection: documents                             │ │
│  │ ┌──────────────────────────────────────────────┐  │ │
│  │ │ _id: ObjectId                               │  │ │
│  │ │ text: "MongoDB document..."                  │  │ │
│  │ │ embedding: [0.234, -0.123, ...]   ←─────────┼──┼─┼──┐
│  │ │ metadata: {source, page, ...}     │         │  │ │  │
│  │ └──────────────────────────────────────────────┘  │ │  │
│  │ ┌──────────────────────────────────────────────┐  │ │  │
│  │ │ [More 99 documents...]                       │  │ │  │
│  │ └──────────────────────────────────────────────┘  │ │  │
│  └────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────┘
         │
         │ Query Search
         │
         ▼
┌──────────────────────────────────────────────────────────┐
│           Vector Similarity Search                       │
│  - Input: Query embedding [0.156, -0.098, ...]         │
│  - Algorithm: Cosine similarity                         │
│  - Output: Top-3 documents with scores                 │
└──────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────┐
│           Prompt Assembly                               │
│  - System prompt (RAG instructions)                     │
│  - Retrieved documents (context)                        │
│  - User question                                        │
└──────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────┐
│           Groq API                                       │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Model: mixtral-8x7b-32768 (Recommended)           │ │
│  │ - Fast inference                                  │ │
│  │ - High quality answers                            │ │
│  │ - Good context understanding                      │ │
│  └────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Model: llama2-70b-4096 (Detailed)                │ │
│  │ - Longer, more detailed responses                │ │
│  │ - Better reasoning                                │ │
│  └────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Model: gemma-7b-it (Fast)                        │ │
│  │ - Quick responses                                │ │
│  │ - Lightweight                                    │ │
│  └────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────┘
         │
         │ Generated text
         │
         ▼
┌──────────────────────────────────────────────────────────┐
│           Streamlit UI                                   │
│  - Display answer                                        │
│  - Show source documents                               │
│  - Maintain chat history                                │
│  - Accept new queries                                   │
└──────────────────────────────────────────────────────────┘
```

---

## 📈 Performance Characteristics

### Document Loading Phase
- **Documents**: ~100 pages
- **Chunks**: ~500 chunks (400 chars each)
- **Embedding Time**: ~5-10 minutes
- **Storage Size**: ~50-100 MB

### Query Processing Phase
- **Query Embedding**: ~100ms
- **Vector Search**: ~500ms (MongoDB)
- **LLM Inference**: ~2-5 seconds (Groq)
- **Total Time**: ~3-6 seconds per query

### Optimization Points
```
Query Speed = Embedding Time + Search Time + LLM Time

- Reduce k_results → Faster search
- Use Gemma model → Faster inference
- Cache embeddings → No recalculation
- Batch queries → Better throughput
```

---

## 🔐 Data Security Flow

```
User Input
    │
    ├─► ✅ Processed locally
    │
    ▼
Embedding Generation
    │
    ├─► ✅ Processed locally
    │
    ├─► ✓ No data sent to external services
    │
    ▼
MongoDB Connection
    │
    ├─► 🔒 HTTPS encrypted
    │
    ├─► 🔒 Authentication required
    │
    ├─► 🔒 IP whitelisting
    │
    ▼
Groq API Call
    │
    ├─► 🔒 HTTPS encrypted
    │
    ├─► 🔒 API key authentication
    │
    ├─► ⚠️ Context sent to LLM service
    │   (Groq doesn't store queries)
    │
    ▼
Generated Response
    │
    └─► ✅ Returned to user locally
```

---

## 🎯 Extension Points

### Add Custom Retrieval
```python
# Replace cosine similarity with other metrics
- BM25 (keyword search)
- Hybrid search (vector + keyword)
- Metadata filtering
- Custom similarity functions
```

### Add Multiple Data Sources
```python
# Load from different sources
- Multiple PDFs
- Web pages
- Database records
- CSV files
```

### Add Response Post-Processing
```python
# Process LLM output
- Citation extraction
- Source highlighting
- Answer summarization
- Quality scoring
```

### Add Monitoring
```python
# Track system performance
- Query latency
- Answer quality
- Source relevance
- User feedback
```

---

## 📊 Scaling Considerations

### For Larger Datasets
- Use MongoDB Atlas vector search indexes
- Implement pagination for large result sets
- Add caching layer (Redis)
- Use approximate nearest neighbor search

### For Higher Throughput
- Implement request queuing
- Batch embedding generation
- Use connection pooling
- Add rate limiting

### For Lower Latency
- Pre-compute common embeddings
- Use edge deployment
- Implement local caching
- Optimize chunk sizes

---

## 🔄 System Reliability

```
Failure Points & Mitigation:

1. MongoDB Connection Fails
   └─► Retry logic with exponential backoff
   └─► Fallback error message

2. Groq API Timeout
   └─► Retry with different model
   └─► Return cached answer if available

3. Invalid Query
   └─► Validate input length
   └─► Sanitize special characters
   └─► Return helpful error message

4. No Relevant Documents
   └─► Expand search (increase k)
   └─► Lower similarity threshold
   └─► Return "not found" message
```

---

This architecture ensures:
✅ Fast query processing
✅ Accurate retrieval
✅ Quality responses
✅ Scalable design
✅ Security & privacy
