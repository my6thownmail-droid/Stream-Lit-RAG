import streamlit as st
import requests
import json
import os


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI Knowledge Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .main {
        padding-top: 1rem;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
    }

    .app-title {
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }

    .app-subtitle {
        color: #777;
        font-size: 1rem;
        margin-bottom: 2rem;
    }

    .source-box {
        padding: 12px 16px;
        border-radius: 10px;
        background-color: #f5f5f5;
        margin-top: 10px;
        font-size: 0.9rem;
    }

    .status-success {
        padding: 10px;
        border-radius: 8px;
        background-color: #e8f5e9;
    }

    .status-error {
        padding: 10px;
        border-radius: 8px;
        background-color: #ffebee;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "documents" not in st.session_state:
    st.session_state.documents = []


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("⚙️ Configuration")

    st.markdown("### n8n Webhook")

    webhook_url = st.text_input(
        "n8n Webhook URL",
        value=st.secrets.get("N8N_WEBHOOK_URL", ""),
        type="password",
        placeholder="https://your-n8n-domain/webhook/..."
    )

    st.caption(
        "Your Streamlit app sends uploaded documents "
        "and questions to this n8n webhook."
    )

    st.divider()

    st.markdown("### 📚 Knowledge Base")

    uploaded_files_count = len(st.session_state.documents)

    st.metric(
        "Uploaded Documents",
        uploaded_files_count
    )

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")

    st.caption("AI Knowledge Base")
    st.caption("Vector DB + RAG")


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="app-title">🧠 AI Knowledge Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="app-subtitle">'
    'Ask questions from your uploaded documents using Retrieval-Augmented Generation.'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# TABS
# ============================================================

upload_tab, chat_tab = st.tabs(
    ["📄 Upload Documents", "💬 Ask Questions"]
)


# ============================================================
# UPLOAD DOCUMENTS
# ============================================================

with upload_tab:

    st.header("Upload Knowledge Base Documents")

    st.write(
        "Upload PDF, DOCX, or TXT files. "
        "The files will be sent to n8n for processing."
    )

    uploaded_files = st.file_uploader(
        "Choose documents",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files:

        st.markdown("### Selected Documents")

        for file in uploaded_files:

            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(
                    f"📄 **{file.name}** "
                    f"({file.size / 1024:.1f} KB)"
                )

            with col2:
                st.write(file.type)

        st.divider()

        if st.button(
            "🚀 Upload to Knowledge Base",
            type="primary",
            use_container_width=True
        ):

            if not webhook_url:

                st.error(
                    "Please enter your n8n webhook URL "
                    "in the sidebar first."
                )

            else:

                progress = st.progress(0)

                successful_files = 0

                for index, uploaded_file in enumerate(uploaded_files):

                    try:

                        file_bytes = uploaded_file.getvalue()

                        files = {
                            "file": (
                                uploaded_file.name,
                                file_bytes,
                                uploaded_file.type
                            )
                        }

                        data = {
                            "action": "upload_document",
                            "filename": uploaded_file.name,
                            "file_type": uploaded_file.type
                        }

                        response = requests.post(
                            webhook_url,
                            data=data,
                            files=files,
                            timeout=120
                        )

                        if response.status_code == 200:

                            successful_files += 1

                            if uploaded_file.name not in st.session_state.documents:
                                st.session_state.documents.append(
                                    uploaded_file.name
                                )

                        else:

                            st.error(
                                f"❌ {uploaded_file.name} failed. "
                                f"Status: {response.status_code}"
                            )

                    except requests.exceptions.Timeout:

                        st.error(
                            f"⏱️ Timeout while uploading "
                            f"{uploaded_file.name}"
                        )

                    except Exception as e:

                        st.error(
                            f"❌ Error uploading "
                            f"{uploaded_file.name}: {str(e)}"
                        )

                    progress.progress(
                        (index + 1) / len(uploaded_files)
                    )

                if successful_files > 0:

                    st.success(
                        f"✅ {successful_files} document(s) "
                        f"sent to the knowledge base."
                    )

                    st.info(
                        "n8n should now extract, clean, chunk, "
                        "embed and store the document in Qdrant."
                    )


# ============================================================
# CHAT
# ============================================================

with chat_tab:

    st.header("💬 Ask Your Knowledge Base")

    st.write(
        "Ask questions about information contained in your uploaded documents."
    )

    # --------------------------------------------------------
    # DISPLAY CHAT HISTORY
    # --------------------------------------------------------

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("sources"):

                st.markdown("### 📚 Sources")

                for source in message["sources"]:

                    st.markdown(
                        f"""
                        <div class="source-box">
                        📄 <b>{source.get("filename", "Unknown document")}</b><br>
                        Page: {source.get("page", "N/A")}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

    # --------------------------------------------------------
    # CHAT INPUT
    # --------------------------------------------------------

    question = st.chat_input(
        "Ask something about your documents..."
    )

    if question:

        if not webhook_url:

            st.error(
                "Please configure your n8n webhook URL "
                "in the sidebar."
            )

        else:

            # Add user message
            st.session_state.messages.append(
                {
                    "role": "user",
                    "content": question
                }
            )

            # Display user message
            with st.chat_message("user"):
                st.markdown(question)

            # Prepare request
            payload = {
                "action": "ask_question",
                "question": question
            }

            try:

                with st.chat_message("assistant"):

                    with st.spinner(
                        "Searching knowledge base..."
                    ):

                        response = requests.post(
                            webhook_url,
                            json=payload,
                            timeout=120
                        )

                    if response.status_code == 200:

                        try:

                            result = response.json()

                        except Exception:

                            result = {
                                "answer": response.text
                            }

                        answer = result.get(
                            "answer",
                            "I could not find an answer."
                        )

                        sources = result.get(
                            "sources",
                            []
                        )

                        st.markdown(answer)

                        # Display sources
                        if sources:

                            st.markdown("### 📚 Sources")

                            for source in sources:

                                filename = source.get(
                                    "filename",
                                    "Unknown document"
                                )

                                page = source.get(
                                    "page",
                                    "N/A"
                                )

                                st.markdown(
                                    f"""
                                    <div class="source-box">
                                    📄 <b>{filename}</b><br>
                                    Page: {page}
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )

                        # Save assistant response
                        st.session_state.messages.append(
                            {
                                "role": "assistant",
                                "content": answer,
                                "sources": sources
                            }
                        )

                    else:

                        error_message = (
                            f"n8n returned HTTP "
                            f"{response.status_code}"
                        )

                        st.error(error_message)

                        st.session_state.messages.append(
                            {
                                "role": "assistant",
                                "content": error_message
                            }
                        )

            except requests.exceptions.Timeout:

                error_message = (
                    "⏱️ The request timed out. "
                    "n8n may still be processing your request."
                )

                st.error(error_message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message
                    }
                )

            except requests.exceptions.ConnectionError:

                error_message = (
                    "❌ Could not connect to the n8n webhook. "
                    "Please check your webhook URL."
                )

                st.error(error_message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message
                    }
                )

            except Exception as e:

                error_message = (
                    f"❌ Unexpected error: {str(e)}"
                )

                st.error(error_message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message
                    }
                )
