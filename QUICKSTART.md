# Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure Your API Keys
1. Get your **Groq API Key** from: https://console.groq.com
2. Get your **MongoDB URI** from: https://www.mongodb.com/cloud/atlas

3. Create a `.env` file in the project directory:
```
GROQ_API_KEY=your-groq-api-key-here
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/
```

### Step 3: Validate Setup
```bash
python setup.py
```

### Step 4: Load Documents
Open and run the Jupyter notebook to prepare documents:
```bash
jupyter notebook rag.ipynb
```

**What it does:**
- Downloads MongoDB PDF documentation
- Splits it into chunks
- Generates embeddings for each chunk
- Stores everything in MongoDB

### Step 5: Start the Chatbot
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

---

## 💬 Using the Chatbot

1. **Configure in Sidebar:**
   - Enter your MongoDB URI
   - Enter your Groq API Key
   - Select number of documents to retrieve (3-5 is good)
   - Choose an LLM model

2. **Ask Questions:**
   - Type your question in the chat box
   - The bot will:
     - Search for relevant documents
     - Generate an answer using Groq LLM
     - Show you the source documents

---

## 🛠️ Utility Scripts

### Check Setup Status
```bash
python setup.py
```

### Manage Documents
```bash
python manage_docs.py
```
Options:
- Count documents in collection
- View collection statistics
- Delete all documents
- Delete by source
- Rebuild embeddings

---

## 📋 Troubleshooting

### "Could not connect to MongoDB"
- Check your connection string in `.env`
- Make sure your IP is whitelisted in MongoDB Atlas
- Verify credentials are correct

### "GROQ_API_KEY not found"
- Check that `.env` file exists
- Verify the key format is correct
- Don't include quotes in `.env`

### "No relevant documents found"
- Run the notebook first to load documents
- Check that documents were inserted: `python manage_docs.py`
- Verify MongoDB connection is working

### Slow responses
- Reduce `k_results` slider in the sidebar
- Use a faster model (gemma-7b-it)
- Check your internet connection

---

## 📚 Load Your Own Documents

To use your own PDF documents instead of the default MongoDB PDF:

1. Edit the notebook cell that loads the PDF:
```python
loader = PyPDFLoader("path/to/your/document.pdf")
# OR for URL
loader = PyPDFLoader("https://example.com/document.pdf")
```

2. Run the notebook to load and chunk your documents

3. Start chatting!

---

## 🔑 API Information

### Groq Models Available
- `mixtral-8x7b-32768` - Fast, powerful, recommended
- `llama2-70b-4096` - Good for detailed answers
- `gemma-7b-it` - Lightweight, fast

### MongoDB Setup
1. Create a free account: https://www.mongodb.com/cloud/atlas
2. Create a cluster
3. Create a database user
4. Get connection string and add to `.env`

---

## 📊 Performance Tips

- **Faster responses:** Reduce `k_results` to 1-2
- **Better answers:** Increase `k_results` to 5-7
- **More precise:** Use more specific questions
- **Better search:** Load higher-quality documents

---

## 🎯 Next Steps

1. ✅ Set up API keys
2. ✅ Run `python setup.py` to verify
3. ✅ Run the notebook to load documents
4. ✅ Start `streamlit run app.py`
5. ✅ Ask questions!

Happy chatting! 🤖
