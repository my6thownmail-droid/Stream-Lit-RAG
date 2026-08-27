import requests
import streamlit as st
import fitz
from docx import Document
import os
import re

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="AI Knowledge Assistant",
    page_icon="🤖",
    layout="wide"
)

# -----------------------------
# Custom Styling
# -----------------------------
st.markdown("""
<style>
    .main-title {
        font-size: 42px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        font-size: 18px;
        color: #666;
        margin-bottom: 30px;
    }

    .source-box {
        padding: 15px;
        border-radius: 10px;
        background-color: #f5f5f5;
        margin-top: 10px;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------
# Text Extraction
# -----------------------------
def extract_pdf(file):
    text = ""

    pdf = fitz.open(stream=file.read(), filetype="pdf")

    pages = []

    for page_number, page in enumerate(pdf, start=1):
        page_text = page.get_text()

        pages.append({
            "page": page_number,
            "text": page_text
        })

        text += page_text + "\n"

    return text, pages


def extract_docx(file):
    document = Document(file)

    text = ""

    for paragraph in document.paragraphs:
        text += paragraph.text + "\n"

    return text


def extract_txt(file):
    return file.read().decode("utf-8")


# -----------------------------
# Text Cleaning
# -----------------------------
def clean_text(text):

    text = re.sub(r'\n+', '\n', text)
    text = re.sub(r'[ \t]+', ' ', text)

    return text.strip()


# -----------------------------
# Simple Chunking
# -----------------------------
def chunk_text(text, chunk_size=1000, overlap=200):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        chunks.append(chunk.strip())

        start += chunk_size - overlap

    return chunks


# -----------------------------
# Session State
# -----------------------------
if "documents" not in st.session_state:
    st.session_state.documents = []


# -----------------------------
# Header
# -----------------------------
st.markdown(
    '<div class="main-title">🤖 AI Knowledge Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Upload documents and ask questions from your knowledge base.</div>',
    unsafe_allow_html=True
)


# -----------------------------
# Sidebar
# -----------------------------
with st.sidebar:

    st.header("📚 Knowledge Base")

    uploaded_files = st.file_uploader(
        "Upload documents",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files:

        for file in uploaded_files:

            # Avoid processing same file repeatedly
            existing_names = [
                doc["name"]
                for doc in st.session_state.documents
            ]

            if file.name not in existing_names:

                try:

                    if file.name.lower().endswith(".pdf"):

                        raw_text, pages = extract_pdf(file)

                    elif file.name.lower().endswith(".docx"):

                        raw_text = extract_docx(file)
                        pages = []

                    elif file.name.lower().endswith(".txt"):

                        raw_text = extract_txt(file)
                        pages = []

                    else:

                        continue

                    cleaned_text = clean_text(raw_text)

                    chunks = chunk_text(cleaned_text)

                    st.session_state.documents.append({
                        "name": file.name,
                        "text": cleaned_text,
                        "chunks": chunks,
                        "pages": pages
                    })

                except Exception as e:

                    st.error(
                        f"Error processing {file.name}: {e}"
                    )


# -----------------------------
# Display Documents
# -----------------------------
st.subheader("📄 Uploaded Documents")

if st.session_state.documents:

    for doc in st.session_state.documents:

        with st.expander(f"📄 {doc['name']}"):

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Characters",
                    len(doc["text"])
                )

            with col2:
                st.metric(
                    "Chunks",
                    len(doc["chunks"])
                )

            with col3:

                if doc["pages"]:
                    st.metric(
                        "Pages",
                        len(doc["pages"])
                    )
                else:
                    st.metric(
                        "Pages",
                        "N/A"
                    )

            st.write("### Extracted Text")

            st.text_area(
                "Preview",
                doc["text"][:3000],
                height=200,
                key=f"preview_{doc['name']}"
            )

else:

    st.info(
        "Upload a PDF, DOCX, or TXT file from the sidebar."
    )


# -----------------------------
# Question Section
# -----------------------------
st.divider()

st.subheader("💬 Ask Your Knowledge Base")

question = st.text_input(
    "Enter your question",
    placeholder="e.g. What is the main topic of this document?"
)

if st.button("🔍 Ask", type="primary"):

    if not question:

        st.warning("Please enter a question.")

    elif not st.session_state.documents:

        st.warning("Please upload at least one document.")

    else:

        st.info(
            "Document retrieval will be connected next using "
            "embeddings + Qdrant + n8n."
        )

        st.write("### Your Question")

        st.write(question)

        st.write("### Retrieved Context")

        st.write(
            "⏳ Qdrant retrieval will appear here."
        )

        st.write("### 🤖 Answer")

        st.write(
            "The LLM answer will appear here after we connect "
            "the RAG pipeline."
        )
