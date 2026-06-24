import os
import streamlit as st
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
from groq import Groq
from numpy import dot
from numpy.linalg import norm

# Load environment variables
load_dotenv()

# Page config
st.set_page_config(
    page_title="MongoDB RAG Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar configuration
with st.sidebar:
    st.title("⚙️ Configuration")
    st.write("---")
    
    # MongoDB connection string
    mongo_uri = st.text_input(
        "MongoDB URI",
        value=os.getenv("MONGODB_URI", ""),
        type="password",
        help="Enter your MongoDB Atlas connection string"
    )
    
    # Groq API Key
    groq_api_key = st.text_input(
        "Groq API Key",
        value=os.getenv("GROQ_API_KEY", ""),
        type="password",
        help="Enter your Groq API key"
    )
    
    # Search parameters
    st.write("---")
    st.subheader("Search Parameters")
    k_results = st.slider("Number of documents to retrieve", 1, 10, 3)
    
    # Model selection
    st.write("---")
    st.subheader("LLM Model")
    model_name = st.selectbox(
        "Select Groq Model",
        [
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "llama3-70b-8192",
            "llama3-8b-8192",
            "gemma2-9b-it",
            "mixtral-8x7b-32768",
        ],
        help="llama-3.3-70b-versatile is recommended for best quality"
    )

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Initialize clients
@st.cache_resource
def init_clients():
    model = SentenceTransformer("all-MiniLM-L6-v2")
    return model

# Get embedding
def get_embedding(text, model):
    embedding = model.encode(text)
    return embedding.tolist()

# Connect to MongoDB
@st.cache_resource
def get_mongo_connection(uri):
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        return client
    except ServerSelectionTimeoutError:
        return None

# Vector search function
def simple_vector_search(query_text, collection, model, k=5):
    """Search MongoDB for similar documents"""
    if collection is None:
        return []
    
    query_embedding = get_embedding(query_text, model)
    
    # Get all documents
    all_docs = list(collection.find({}, {"text": 1, "embedding": 1, "metadata": 1}))
    
    if not all_docs:
        return []
    
    # Compute cosine similarity
    def cosine_similarity(a, b):
        try:
            return dot(a, b) / (norm(a) * norm(b))
        except:
            return 0
    
    scores = []
    for doc in all_docs:
        if "embedding" in doc:
            sim = cosine_similarity(query_embedding, doc["embedding"])
            scores.append((sim, doc))
    
    # Sort by similarity and return top k
    scores.sort(key=lambda x: x[0], reverse=True)
    return [doc for _, doc in scores[:k]]

# Generate answer with Groq
def generate_answer(query, context_documents, groq_key, model_name):
    """Generate answer using Groq LLM"""
    client = Groq(api_key=groq_key)
    
    # Build context
    context = "\n\n".join([
        f"Document {i+1}:\n{doc.get('text', '')}"
        for i, doc in enumerate(context_documents)
    ])
    
    # Create prompt
    prompt = f"""Based on the following context, answer the question concisely and accurately.

Context:
{context}

Question: {query}

Answer:"""
    
    try:
        response = client.chat.completions.create(
            model=model_name,
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating answer: {str(e)}"

# Main UI
st.title("🤖 MongoDB RAG Chatbot")
st.write("Ask questions based on MongoDB documentation!")
st.write("---")

# Check configuration
if not mongo_uri or not groq_api_key:
    st.warning("⚠️ Please configure MongoDB URI and Groq API Key in the sidebar")
    st.stop()

# Initialize
embedding_model = init_clients()
mongo_client = get_mongo_connection(mongo_uri)

if not mongo_client:
    st.error("❌ Could not connect to MongoDB. Check your connection string.")
    st.stop()

db = mongo_client["rag_database"]
collection = db["documents"]

# Check if collection has documents
doc_count = collection.count_documents({})
st.info(f"📚 Documents in database: {doc_count}")

if doc_count == 0:
    st.warning("⚠️ No documents in MongoDB. Please load documents first using the notebook.")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask a question about MongoDB..."):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Search and generate
    with st.chat_message("assistant"):
        with st.spinner("Searching documents and generating answer..."):
            # Retrieve relevant documents
            retrieved_docs = simple_vector_search(prompt, collection, embedding_model, k=k_results)
            
            if retrieved_docs:
                # Generate answer
                answer = generate_answer(prompt, retrieved_docs, groq_api_key, model_name)
                
                st.markdown(answer)
                
                # Show retrieved documents
                with st.expander("📄 Retrieved Documents"):
                    for i, doc in enumerate(retrieved_docs, 1):
                        st.write(f"**Document {i}:**")
                        st.text(doc.get('text', '')[:500] + "...")
                        if 'metadata' in doc:
                            st.caption(f"Source: {doc['metadata']}")
            else:
                st.error("No relevant documents found in the database.")
                answer = "No relevant documents found in the database."
    
    # Add assistant message to history
    st.session_state.messages.append({"role": "assistant", "content": answer})

# Footer
st.write("---")
st.caption("Powered by MongoDB + Groq LLM + Sentence Transformers")
