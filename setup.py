#!/usr/bin/env python3
"""
MongoDB RAG Setup Helper
Quick script to set up and validate your environment
"""

import os
import sys
from pathlib import Path

def check_env_file():
    """Check if .env file exists"""
    env_path = Path(".env")
    if not env_path.exists():
        print("⚠️  .env file not found!")
        print("Creating .env from .env.example...")
        
        env_example = Path(".env.example")
        if env_example.exists():
            with open(env_example, 'r') as f:
                content = f.read()
            with open(env_path, 'w') as f:
                f.write(content)
            print("✅ Created .env file. Please update it with your credentials.")
            return False
        else:
            print("❌ .env.example not found!")
            return False
    return True

def check_dependencies():
    """Check if all required packages are installed"""
    required = [
        'pymongo',
        'groq',
        'langchain',
        'sentence_transformers',
        'streamlit',
        'dotenv'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"⚠️  Missing packages: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
        return False
    else:
        print("✅ All dependencies installed")
        return True

def check_api_keys():
    """Check if API keys are configured"""
    from dotenv import load_dotenv
    
    load_dotenv()
    
    groq_key = os.getenv("GROQ_API_KEY")
    mongo_uri = os.getenv("MONGODB_URI")
    
    if not groq_key or groq_key == "your-groq-api-key-here":
        print("❌ GROQ_API_KEY not configured in .env")
        return False
    else:
        print("✅ GROQ_API_KEY configured")
    
    if not mongo_uri or mongo_uri == "mongodb+srv://username:password@cluster.mongodb.net/":
        print("❌ MONGODB_URI not configured in .env")
        return False
    else:
        print("✅ MONGODB_URI configured")
    
    return True

def main():
    print("=" * 50)
    print("MongoDB RAG Setup Check")
    print("=" * 50)
    print()
    
    # Check environment file
    print("1. Checking .env file...")
    env_ok = check_env_file()
    print()
    
    # Check dependencies
    print("2. Checking dependencies...")
    deps_ok = check_dependencies()
    print()
    
    # Check API keys
    print("3. Checking API keys...")
    if env_ok:
        keys_ok = check_api_keys()
    else:
        print("⚠️  Skipping API key check (configure .env first)")
        keys_ok = False
    print()
    
    # Summary
    print("=" * 50)
    if env_ok and deps_ok and keys_ok:
        print("✅ All checks passed! You're ready to go.")
        print("\nRun the notebook first: jupyter notebook rag.ipynb")
        print("Then start the app: streamlit run app.py")
    else:
        print("⚠️  Please fix the issues above before proceeding.")
        if not env_ok:
            print("  - Update .env with your credentials")
        if not deps_ok:
            print("  - Run: pip install -r requirements.txt")
    print("=" * 50)

if __name__ == "__main__":
    main()
