# 🧠 AI Knowledge Base — Vector DB + RAG

A Retrieval-Augmented Generation (RAG) based AI Knowledge Assistant.

The application allows users to upload documents and ask questions about their content.

## 🚀 Features

- Upload PDF, DOCX and TXT documents
- Send documents to n8n for processing
- Extract and clean document text
- Chunk documents
- Generate embeddings
- Store vectors in Qdrant
- Perform similarity search
- Retrieve Top-K relevant chunks
- Generate answers using an LLM
- Display document/page sources
- Streamlit user interface
- n8n workflow automation

## 🏗️ Architecture

```text
User
 │
 ▼
Streamlit UI
 │
 ├── Upload Document
 │
 └── Ask Question
 │
 ▼
n8n Webhook
 │
 ├── Document Processing
 │      │
 │      ├── Extract Text
 │      ├── Clean Text
 │      ├── Chunk Text
 │      ├── Generate Embeddings
 │      └── Store in Qdrant
 │
 └── Question Processing
        │
        ├── Generate Query Embedding
        ├── Search Qdrant
        ├── Retrieve Top-K Chunks
        ├── Send Context to LLM
        └── Generate Answer + Sources
