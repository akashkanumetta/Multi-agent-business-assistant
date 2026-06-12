"""
ProposalFlow AI — Knowledge Base Upload Page
Upload, manage, and search documents for the RAG pipeline.
"""

import streamlit as st

st.set_page_config(page_title="Knowledge Base — ProposalFlow AI", page_icon="📚", layout="wide")

st.markdown('<p style="font-size:2rem;font-weight:700;background:linear-gradient(135deg,#6366f1,#a78bfa);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">📚 Knowledge Base</p>', unsafe_allow_html=True)
st.markdown("Upload documents to power your AI agents with domain-specific knowledge")
st.markdown("---")

from api_client import api

# ---- Upload Section ----
st.subheader("📤 Upload Documents")

col_upload, col_info = st.columns([2, 1])

with col_upload:
    uploaded_files = st.file_uploader(
        "Drop files here or click to browse",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        help="Supported formats: PDF, DOCX, TXT. Max 50MB per file.",
    )

    description = st.text_input("Description (Optional)", placeholder="E.g., Company proposal templates, pricing guidelines...")

    if uploaded_files:
        if st.button("🚀 Process & Upload", type="primary", use_container_width=True):
            progress = st.progress(0)
            for idx, file in enumerate(uploaded_files):
                with st.spinner(f"Processing {file.name}..."):
                    try:
                        result = api.upload_document(
                            file_bytes=file.getvalue(),
                            filename=file.name,
                            description=description,
                        )
                        st.success(f"✅ {file.name} — {result.get('chunk_count', 'N/A')} chunks created")
                    except Exception as e:
                        st.error(f"❌ {file.name}: {e}")

                progress.progress((idx + 1) / len(uploaded_files))

            st.balloons()
            st.rerun()

with col_info:
    st.markdown(
        """
        <div style="background:rgba(30,30,60,0.4); border:1px solid rgba(99,102,241,0.15);
                    border-radius:12px; padding:20px;">
            <h4 style="color:#a5b4fc; margin-top:0;">📋 How it works</h4>
            <ol style="color:#94a3b8; font-size:13px; padding-left:18px;">
                <li>Upload PDF, DOCX, or TXT files</li>
                <li>Documents are split into chunks</li>
                <li>Chunks are converted to embeddings</li>
                <li>Stored in FAISS vector index</li>
                <li>AI agents search this knowledge base</li>
            </ol>
            <p style="color:#64748b; font-size:12px; margin-bottom:0;">
                💡 Upload company templates, past proposals, pricing guides, and project docs for best results.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")

# ---- Search Knowledge Base ----
st.subheader("🔍 Search Knowledge Base")

search_query = st.text_input("Search query", placeholder="E.g., What are our standard pricing rates for AI projects?")

if search_query:
    if st.button("🔎 Search", type="primary"):
        with st.spinner("Searching knowledge base..."):
            try:
                results = api.search_knowledge_base(search_query)
                context = results.get("context", "")
                sources = results.get("sources", [])

                if context:
                    st.markdown("#### 📄 Retrieved Context")
                    st.markdown(
                        f"""<div style="background:rgba(15,15,35,0.6); border:1px solid rgba(99,102,241,0.2);
                                    border-radius:12px; padding:20px; margin:8px 0;">
                            {context}
                        </div>""",
                        unsafe_allow_html=True,
                    )

                    if sources:
                        st.markdown("**Sources:**")
                        for src in sources:
                            st.caption(f"📎 {src}")
                else:
                    st.info("No relevant documents found. Try a different query or upload more documents.")

            except Exception as e:
                st.error(f"Search failed: {e}")

st.markdown("---")

# ---- Document List ----
st.subheader("📂 Uploaded Documents")

try:
    docs_data = api.get_documents()
    documents = docs_data.get("documents", [])

    if documents:
        for doc in documents:
            file_icon = {"pdf": "📕", "docx": "📘", "txt": "📄"}.get(doc.get("file_type", ""), "📄")

            with st.container():
                col_doc, col_del = st.columns([5, 1])

                with col_doc:
                    st.markdown(
                        f"""
                        <div style="background:rgba(30,30,60,0.3); border:1px solid rgba(99,102,241,0.1);
                                    border-radius:10px; padding:12px 16px; margin:4px 0;
                                    display:flex; justify-content:space-between; align-items:center;">
                            <div>
                                <span style="font-size:1rem; font-weight:500; color:#e0e7ff;">
                                    {file_icon} {doc['original_filename']}
                                </span>
                                <span style="color:#64748b; font-size:12px; margin-left:12px;">
                                    {doc.get('file_type', '').upper()} • {doc.get('chunk_count', 'N/A')} chunks
                                </span>
                            </div>
                            <span style="color:#94a3b8; font-size:12px;">{doc.get('created_at', '')[:10]}</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                with col_del:
                    if st.button("🗑️", key=f"del_doc_{doc['id']}", help="Delete document"):
                        try:
                            api.delete_document(doc["id"])
                            st.success(f"Deleted {doc['original_filename']}")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
    else:
        st.info("📭 No documents uploaded yet. Upload your first document above!")

except Exception:
    st.info("Connect to the backend to view documents.")
