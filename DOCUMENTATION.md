**Project Overview**
- **Purpose:** Build a Retrieval-Augmented Generation (RAG) chatbot using MongoDB as a vector store, SentenceTransformers for embeddings, the Groq LLM for generation, and Streamlit for the web UI. The system accepts user queries, finds relevant documents using semantic search, and generates contextual answers that cite source documents.
- **Repository Root:** `c:\Users\ADMIN\Documents\RAG_mongoDB`
- **Primary Entry Points:** `app.py` (Streamlit web app), `rag.ipynb` (data preparation and pipeline testing), `manage_docs.py` (document management utilities), `setup.py` (environment checks).
- **High-level Flow:** User query → embeddings → vector search (MongoDB) → retrieve top-k documents → Groq LLM generation with context → display answer + sources in Streamlit.

**Architecture**
- **Frontend:** `streamlit` app in `app.py` — chat UI, sidebar configuration, and session state for chat history.
- **Embeddings:** `sentence-transformers` (model `all-MiniLM-L6-v2` by default) — produces 384-dimensional vectors.
- **Vector Store:** MongoDB Atlas collection `rag_database.documents` storing text, metadata, and embedding arrays.
- **Retrieval:** Cosine similarity over embeddings computed in Python (or via DB aggregation) to return top-k relevant document chunks.
- **LLM:** Groq API (configured with `GROQ_API_KEY` in `.env`) to generate final answers using retrieved context.
- **Utilities:** Notebook `rag.ipynb` for ingestion and chunking; `manage_docs.py` for document maintenance.

**Components & Libraries**
- **Python 3.11**
  - **Purpose:** Main runtime for the project.
  - **Alternatives:** Node.js (JS HF clients), Go, Java (less common for ML prototyping).

- **Streamlit**
  - **Purpose:** Rapid web UI for the chat interface and controls.
  - **Why:** Fast prototyping and simple deployment for demos.
  - **Alternatives:** Gradio, FastAPI + React/Vue, Flask/Django.

- **sentence-transformers**
  - **Purpose:** Generate sentence/document embeddings (local inference).
  - **Model used:** `all-MiniLM-L6-v2` (384 dims) — good balance of speed and quality.
  - **Alternatives:** OpenAI Embeddings, Cohere, Hugging Face API, Faiss index with custom embeddings.
  - **Compatibility notes:** Requires compatible `huggingface-hub` and `transformers` versions; see Troubleshooting for `cached_download` issues.

- **huggingface-hub**
  - **Purpose:** Model download utilities and hub integration used by `sentence-transformers`/`transformers`.
  - **Alternatives:** Manual model snapshot downloads; use HF Inference API.

- **transformers**
  - **Purpose:** Tokenization and model utilities used (indirect) by `sentence-transformers`.
  - **Alternatives:** Direct HF Inference API, lightweight tokenizers, or different model stacks.

- **PyTorch (torch)**
  - **Purpose:** Backend for embedding model inference.
  - **Alternatives:** TensorFlow, ONNX Runtime, CPU-only inference.

- **NumPy / SciPy / scikit-learn**
  - **Purpose:** Numerical operations and similarity computations.
  - **Alternatives:** Faiss, Annoy, HNSW implementations for scalable nearest-neighbor search.

- **PyMongo**
  - **Purpose:** Python driver to connect to MongoDB Atlas.
  - **Alternatives:** Motor (async), ODMs like MongoEngine, or other DB drivers.

- **MongoDB Atlas**
  - **Purpose:** Store documents and embeddings as BSON documents in a managed DB.
  - **Why chosen:** Familiar document model, flexible metadata, easy to operate.
  - **Vector DB Alternatives:** Pinecone, Qdrant, Weaviate, Milvus, Chroma, Faiss (local). For production workloads or very large datasets, prefer a purpose-built vector DB.

- **Groq API**
  - **Purpose:** LLM provider used to generate responses from context and query.
  - **Alternatives:** OpenAI (ChatGPT), Anthropic, Cohere, Hugging Face Inference, local models via `transformers` or `llama.cpp`.

- **LangChain (optional in notebook)**
  - **Purpose:** Orchestration for RAG pipelines, prompt templates and chaining.
  - **Alternatives:** Haystack, LlamaIndex, or a custom orchestrator.

**Key Project Files**
- `app.py` — Streamlit application and RAG orchestration functions (`init_clients()`, `get_embedding()`, `simple_vector_search()`, `generate_answer()`).
- `rag.ipynb` — Notebook covering ingestion: PDF loading, chunking (RecursiveCharacterTextSplitter), embedding generation, and mongodb insertion.
- `manage_docs.py` — CLI-style utilities: count, delete, rebuild embeddings.
- `setup.py` — Environment and preflight checks.
- `.env` / `.env.example` — Environment variables (do not commit `.env` with secrets).
- `requirements.txt` / `pyproject.toml` — Dependency lists and pinned versions.
- Documentation files: `README.md`, `QUICKSTART.md`, `TROUBLESHOOTING.md`, `ARCHITECTURE.md` (this project uses many of these — centralize major content here).

**Setup & Run Instructions**
- Create and activate a virtual environment (PowerShell):
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
- Add `.env` file with the following minimum keys:
  - `MONGO_URI="your_mongo_connection_string"`
  - `GROQ_API_KEY="your_groq_api_key"`
- Start the Streamlit app (PowerShell):
```powershell
cd "c:\Users\ADMIN\Documents\RAG_mongoDB"
python -m streamlit run app.py
```
- Notebook (data ingestion): open `rag.ipynb` in Jupyter or VS Code and run cells 1–6 to ingest documents.

**Recommended `requirements.txt` (example)**
- Pin versions to avoid incompatibilities; example:
```
streamlit==1.46.1
sentence-transformers==2.2.2
transformers==4.30.0
huggingface-hub==0.16.4
torch>=1.12
pymongo==4.15.5
numpy
scikit-learn
langchain==0.0.0  # replace with actual version used
```
Adjust versions according to your environment and verify.

**Troubleshooting (common issues and fixes)**
- **ImportError: cached_download from huggingface_hub**
  - Cause: Newer `huggingface-hub` removed/renamed `cached_download` and `sentence-transformers` (or local code) expects it.
  - Preferred Fix: Align package versions — either upgrade `sentence-transformers` to a version that uses `hf_hub_download`, or downgrade `huggingface-hub` to a version that still exports `cached_download`.
    - Example to pin compatible set:
    ```powershell
    pip install "sentence-transformers==2.2.2" "transformers==4.30.0" "huggingface-hub==0.16.4"
    ```
  - Short-term patch (not recommended long-term): Edit the call-sites in `sentence_transformers` util code to import `hf_hub_download` as a fallback for `cached_download` or provide a small compatibility wrapper. Long-term, prefer fixing package versions.

- **Model download or network errors**
  - Ensure network can reach `huggingface.co` and that `TRANSFORMERS_CACHE` / `HF_HOME` are set if you prefer a custom cache location.

- **MongoDB boolean-check error**
  - Cause: `if not collection:` raises `NotImplementedError` because PyMongo `Collection` objects don't support truth testing.
  - Fix: Use `if collection is None:` or check a document count (e.g., `collection.count_documents({}) > 0`).

- **hf_hub_download() got an unexpected keyword argument 'url'**
  - Cause: mismatch between how `sentence-transformers` calls a download helper and the installed `huggingface_hub` signature.
  - Fix: Pin compatible versions of `huggingface-hub` or update the call site. Prefer pinning.

**Security & Operational Notes**
- **Secrets:** Keep `GROQ_API_KEY` and `MONGO_URI` out of VCS. Add `.env` to `.gitignore`.
- **Costs & Rate Limits:** Monitor Groq (or any external LLM provider) usage — apply caching and usage caps as necessary.
- **Logging:** Add logging for queries, errors, and LLM response times. Consider structured logs and persistence.

**Performance & Scaling**
- For small datasets, storing embeddings in MongoDB and performing cosine similarity in Python is fine.
- For larger datasets or production workloads:
  - Use a dedicated vector DB (Pinecone, Qdrant, Milvus, Weaviate, Faiss) with ANN indexes.
  - Use batch embedding generation and asynchronous ingestion.
  - Cache LLM responses where appropriate.

**Maintenance & Reproducibility**
- Pin package versions in `requirements.txt` and record working versions in `SETUP_COMPLETE.md`.
- Use a lock file or `pip freeze > requirements.txt` after validating the environment.
- Keep a small `run.ps1` or `Makefile` with standard developer commands.

**Alternatives & When To Use Them**
- **Vector DB alternatives:** Pinecone (managed, production-ready), Qdrant (open-source), Weaviate (semantic features), Milvus (scalable), Faiss (local high-performance).
- **Embedding providers:** OpenAI, Cohere, HF Inference — choose managed services for lower maintenance or local models for cost control.
- **LLM providers:** Groq, OpenAI (ChatGPT), Anthropic, Cohere, HF Inference — choose depending on cost, latency, and API features.
- **Frontend alternatives:** Gradio for fast demos; FastAPI + React for production-grade UIs.

**Example Test Queries**
- "What is MongoDB?"
- "What are MongoDB's key features?"
- "How do I query documents by field in MongoDB?"

**Next Steps & Suggested Enhancements**
- Add `DOCUMENTATION.md` (this file) to the repo root (created).
- Pin `requirements.txt` to tested versions and commit it.
- Add a `run.ps1` helper for common commands:
```powershell
# run.ps1
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py
```
- Add tests for ingestion and a small script to validate MongoDB document counts.
- Consider switching to a dedicated vector DB for improved retrieval speed at scale.

**Contact & Support**
- For environment-specific issues, consult `TROUBLESHOOTING.md` located in the repository or ask for an environment snapshot (installed packages and Python path) to diagnose further problems.

---

If you want, I will now:
- Commit `DOCUMENTATION.md` to the repo (create a git commit),
- Add a pinned `requirements.txt` based on the current environment, and
- Create a `run.ps1` helper script.

Which of these should I do next? (I can do all three.)