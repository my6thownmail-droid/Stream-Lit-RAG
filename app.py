import streamlit as st
import requests


# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Knowledge Assistant",
    page_icon="🤖",
    layout="wide"
)


# ============================================================
# N8N WEBHOOK
# ============================================================

N8N_INGEST_URL = st.secrets["N8N_INGEST_URL"]


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 42px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        font-size: 18px;
        color: #888;
        margin-bottom: 30px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# SESSION STATE
# ============================================================

if "documents" not in st.session_state:
    st.session_state.documents = []

if "processed_files" not in st.session_state:
    st.session_state.processed_files = set()


# ============================================================
# SEND FILE TO N8N
# ============================================================

def send_document_to_n8n(uploaded_file):

    try:

        file_bytes = uploaded_file.getvalue()

        files = {
            "data": (
                uploaded_file.name,
                file_bytes,
                uploaded_file.type or "application/pdf"
            )
        }

        response = requests.post(
            N8N_INGEST_URL,
            files=files,
            timeout=120
        )

        response.raise_for_status()

        return {
            "success": True,
            "data": response.json()
        }

    except requests.exceptions.Timeout:

        return {
            "success": False,
            "error": "Request timed out while waiting for n8n."
        }

    except requests.exceptions.ConnectionError:

        return {
            "success": False,
            "error": "Could not connect to the n8n webhook."
        }

    except requests.exceptions.HTTPError as e:

        return {
            "success": False,
            "error": f"n8n returned HTTP error: {e}"
        }

    except ValueError:

        return {
            "success": False,
            "error": "n8n returned a response that was not valid JSON."
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="main-title">🤖 AI Knowledge Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Upload documents and ask questions from your knowledge base.'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("📚 Knowledge Base")

    uploaded_files = st.file_uploader(
        "Upload PDF documents",
        type=["pdf"],
        accept_multiple_files=True,
        help="PDF files are currently processed through the n8n ingestion workflow."
    )


# ============================================================
# PROCESS UPLOADS
# ============================================================

if uploaded_files:

    for uploaded_file in uploaded_files:

        file_name = uploaded_file.name

        # Prevent the same file from being sent repeatedly
        if file_name in st.session_state.processed_files:
            continue

        with st.spinner(f"Sending {file_name} to n8n..."):

            result = send_document_to_n8n(uploaded_file)

        if result["success"]:

            response_data = result["data"]

            chunks = response_data.get("chunks", [])

            st.session_state.documents.append(
                {
                    "name": file_name,
                    "chunks": chunks,
                    "response": response_data
                }
            )

            st.session_state.processed_files.add(file_name)

            st.success(
                f"✅ {file_name} processed successfully."
            )

        else:

            st.error(
                f"❌ Failed to process {file_name}"
            )

            st.error(
                result["error"]
            )


# ============================================================
# UPLOADED DOCUMENTS
# ============================================================

st.subheader("📄 Uploaded Documents")

if st.session_state.documents:

    for document in st.session_state.documents:

        with st.expander(
            f"📄 {document['name']}",
            expanded=False
        ):

            chunks = document["chunks"]

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Chunks Created",
                    len(chunks)
                )

            with col2:

                st.metric(
                    "Processed By",
                    "n8n"
                )

            st.write("### 🔎 Generated Chunks")

            if chunks:

                for chunk in chunks[:5]:

                    chunk_id = chunk.get(
                        "chunk_id",
                        "N/A"
                    )

                    chunk_text = chunk.get(
                        "text",
                        ""
                    )

                    chunk_size = chunk.get(
                        "chunk_size",
                        len(chunk_text)
                    )

                    st.markdown(
                        f"**Chunk {chunk_id}** "
                        f"({chunk_size} characters)"
                    )

                    st.text(
                        chunk_text[:1000]
                    )

                    st.divider()

                if len(chunks) > 5:

                    st.info(
                        f"Showing first 5 of {len(chunks)} chunks."
                    )

            else:

                st.warning(
                    "n8n returned no chunks."
                )

else:

    st.info(
        "Upload a PDF from the sidebar to begin."
    )


# ============================================================
# QUESTION SECTION
# ============================================================

st.divider()

st.subheader("💬 Ask Your Knowledge Base")

question = st.text_input(
    "Enter your question",
    placeholder="e.g. What is the main topic of this document?"
)


if st.button(
    "🔍 Ask",
    type="primary"
):

    if not question:

        st.warning(
            "Please enter a question."
        )

    elif not st.session_state.documents:

        st.warning(
            "Please upload at least one document first."
        )

    else:

        st.info(
            "The question-answering RAG workflow will be connected next."
        )

        st.write("### Your Question")

        st.write(question)

        st.write("### 🔎 Retrieved Context")

        st.write(
            "Qdrant retrieval will appear here."
        )

        st.write("### 🤖 Answer")

        st.write(
            "The LLM answer will appear here."
        )
