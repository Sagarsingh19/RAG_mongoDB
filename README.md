# MongoDB RAG Chatbot

A Retrieval-Augmented Generation (RAG) chatbot built with MongoDB, Groq LLM, and Streamlit.

## Features

- 🚀 **Vector Embeddings**: Uses SentenceTransformer for document embeddings
- 🗄️ **MongoDB Atlas**: Stores and retrieves documents with vector search
- 🤖 **Groq LLM**: Fast inference using Mixtral-8x7b, Llama2, or Gemma models
- 💬 **Streamlit UI**: Interactive chatbot interface
- 📚 **Document Retrieval**: Semantic search with cosine similarity

## Setup

### Prerequisites
- Python 3.8+
- MongoDB Atlas account
- Groq API key

### Installation

1. **Clone the repository** (or navigate to project directory)
```bash
cd RAG_mongoDB
```

2. **Create virtual environment**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
```

Edit `.env` and add:
- Your Groq API key: Get it from https://console.groq.com
- Your MongoDB URI: Get it from MongoDB Atlas

## Usage

### Step 1: Prepare Documents (Jupyter Notebook)
Run the `rag.ipynb` notebook to:
- Load and chunk PDF documents
- Generate embeddings
- Store documents in MongoDB

```bash
jupyter notebook rag.ipynb
```

### Step 2: Run the Streamlit Chatbot
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                  User Query                         │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │ Embedding Generation │ (SentenceTransformer)
          └────────────┬─────────┘
                       │
                       ▼
          ┌──────────────────────┐
          │   Vector Search      │ (MongoDB)
          │  (Cosine Similarity) │
          └────────────┬─────────┘
                       │
                       ▼
          ┌──────────────────────┐
          │  Retrieved Documents │
          └────────────┬─────────┘
                       │
                       ▼
          ┌──────────────────────┐
          │  Prompt + Context    │
          │   Groq LLM (RAG)     │
          └────────────┬─────────┘
                       │
                       ▼
          ┌──────────────────────┐
          │   Generated Answer   │
          └──────────────────────┘
```

## Configuration Options

In Streamlit sidebar:
- **MongoDB URI**: Connection string for your database
- **Groq API Key**: Your API key for LLM inference
- **Number of Documents**: How many relevant documents to retrieve (1-10)
- **LLM Model**: Choose between:
  - `mixtral-8x7b-32768` (recommended)
  - `llama2-70b-4096`
  - `gemma-7b-it`

## File Structure

```
RAG_mongoDB/
├── app.py              # Streamlit chatbot application
├── rag.ipynb           # Document preparation notebook
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variables template
├── .env                # Your local environment variables (git ignored)
└── README.md           # This file
```

## How It Works

1. **Document Loading**: PDF documents are loaded and split into chunks
2. **Embedding**: Each chunk is converted to vector embeddings using SentenceTransformer
3. **Storage**: Embeddings and documents are stored in MongoDB
4. **Query**: User query is converted to embeddings
5. **Retrieval**: Similar documents are found using cosine similarity
6. **Generation**: Groq LLM generates answer based on retrieved context

## Tips for Better Results

- Use high-quality, well-structured documents
- Adjust chunk size and overlap in the notebook based on your documents
- Increase `k_results` for more comprehensive answers
- Use specific, clear questions in the chatbot

## Troubleshooting

**MongoDB Connection Error**
- Verify your connection string is correct
- Check your IP is whitelisted in MongoDB Atlas
- Ensure firewall allows connections

**No Documents Found**
- Run the Jupyter notebook first to load documents
- Check that documents were successfully inserted in MongoDB

**Slow Responses**
- Reduce the number of retrieved documents
- Use a simpler LLM model
- Check your internet connection to Groq API

## API Keys

- **Groq API**: https://console.groq.com
- **MongoDB**: https://www.mongodb.com/cloud/atlas

## License

MIT

## Support

For issues or questions, please check the MongoDB and Groq documentation:
- MongoDB Vector Search: https://www.mongodb.com/docs/atlas/atlas-vector-search/
- Groq API: https://console.groq.com/docs/
