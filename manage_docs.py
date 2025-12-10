#!/usr/bin/env python3
"""
MongoDB Document Manager
Utilities for managing documents in MongoDB for RAG
"""

import os
import sys
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
from sentence_transformers import SentenceTransformer

# Load environment
load_dotenv()

def get_mongo_client():
    """Connect to MongoDB"""
    uri = os.getenv("MONGODB_URI")
    if not uri:
        print("❌ MONGODB_URI not configured in .env")
        return None
    
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        print("✅ Connected to MongoDB")
        return client
    except ServerSelectionTimeoutError:
        print("❌ Could not connect to MongoDB Atlas")
        return None

def count_documents():
    """Count documents in the collection"""
    client = get_mongo_client()
    if not client:
        return
    
    db = client["rag_database"]
    collection = db["documents"]
    count = collection.count_documents({})
    
    print(f"📊 Total documents in collection: {count}")
    
    if count > 0:
        # Show sample document
        sample = collection.find_one({})
        print(f"\n📄 Sample document keys: {list(sample.keys())}")
        print(f"   Text preview: {sample.get('text', '')[:100]}...")

def clear_collection():
    """Clear all documents from collection"""
    client = get_mongo_client()
    if not client:
        return
    
    db = client["rag_database"]
    collection = db["documents"]
    count = collection.count_documents({})
    
    if count == 0:
        print("Collection is already empty")
        return
    
    confirm = input(f"⚠️  This will delete {count} documents. Continue? (yes/no): ")
    if confirm.lower() == 'yes':
        result = collection.delete_many({})
        print(f"✅ Deleted {result.deleted_count} documents")
    else:
        print("Cancelled")

def delete_by_source():
    """Delete documents by source (file/page)"""
    client = get_mongo_client()
    if not client:
        return
    
    db = client["rag_database"]
    collection = db["documents"]
    
    # List unique sources
    sources = collection.distinct("metadata.source")
    if not sources:
        print("No documents with metadata source")
        return
    
    print("📁 Available sources:")
    for i, source in enumerate(sources, 1):
        count = collection.count_documents({"metadata.source": source})
        print(f"  {i}. {source} ({count} docs)")
    
    choice = input("\nEnter number to delete (0 to cancel): ")
    if choice == '0':
        return
    
    try:
        idx = int(choice) - 1
        source = sources[idx]
        count = collection.count_documents({"metadata.source": source})
        
        confirm = input(f"Delete {count} documents from '{source}'? (yes/no): ")
        if confirm.lower() == 'yes':
            result = collection.delete_many({"metadata.source": source})
            print(f"✅ Deleted {result.deleted_count} documents")
    except (ValueError, IndexError):
        print("Invalid choice")

def rebuild_embeddings():
    """Rebuild embeddings for all documents"""
    client = get_mongo_client()
    if not client:
        return
    
    db = client["rag_database"]
    collection = db["documents"]
    
    count = collection.count_documents({})
    if count == 0:
        print("No documents in collection")
        return
    
    print(f"🔄 Rebuilding embeddings for {count} documents...")
    
    # Load model
    model = SentenceTransformer("all-MiniLM-L6-v2")
    
    # Get all documents
    docs = list(collection.find({}))
    
    # Update embeddings
    for i, doc in enumerate(docs, 1):
        text = doc.get('text', '')
        embedding = model.encode(text).tolist()
        
        collection.update_one(
            {"_id": doc["_id"]},
            {"$set": {"embedding": embedding}}
        )
        
        if i % 10 == 0:
            print(f"  Updated {i}/{count} documents...")
    
    print(f"✅ Rebuilt embeddings for {count} documents")

def show_stats():
    """Show collection statistics"""
    client = get_mongo_client()
    if not client:
        return
    
    db = client["rag_database"]
    collection = db["documents"]
    
    total = collection.count_documents({})
    print(f"\n📈 Collection Statistics:")
    print(f"   Total documents: {total}")
    
    if total > 0:
        # Sample stats
        sample_docs = list(collection.find({}).limit(100))
        avg_text_length = sum(len(doc.get('text', '')) for doc in sample_docs) / len(sample_docs)
        
        print(f"   Average text length: {avg_text_length:.0f} characters")
        print(f"   Documents with embeddings: {collection.count_documents({'embedding': {'$exists': True}})}")
        print(f"   Documents with metadata: {collection.count_documents({'metadata': {'$exists': True}})}")

def main():
    print("=" * 50)
    print("MongoDB Document Manager")
    print("=" * 50)
    print()
    print("Commands:")
    print("  1. Count documents")
    print("  2. Show statistics")
    print("  3. Clear all documents")
    print("  4. Delete by source")
    print("  5. Rebuild embeddings")
    print("  0. Exit")
    print()
    
    while True:
        choice = input("Enter command (0-5): ").strip()
        print()
        
        if choice == '0':
            print("Goodbye!")
            break
        elif choice == '1':
            count_documents()
        elif choice == '2':
            show_stats()
        elif choice == '3':
            clear_collection()
        elif choice == '4':
            delete_by_source()
        elif choice == '5':
            rebuild_embeddings()
        else:
            print("Invalid command")
        
        print()

if __name__ == "__main__":
    main()
