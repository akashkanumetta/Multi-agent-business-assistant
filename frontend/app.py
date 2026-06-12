"""
ProposalFlow AI — Streamlit Main Application
Professional dashboard with sidebar navigation and custom theming.
"""

import streamlit as st

# ---- Page Configuration ----
st.set_page_config(
    page_title="ProposalFlow AI — Multi-Agent Business Assistant",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "ProposalFlow AI v1.0 — Multi-Agent Business Assistant powered by Google Gemini"
    },
)

# ---- Custom CSS ----
st.markdown(
    """
    <style>
    /* ---- Global Theme ---- */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* ---- Sidebar Styling ---- */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f23 0%, #1a1a3e 50%, #0f0f23 100%);
        border-right: 1px solid rgba(99, 102, 241, 0.2);
    }

    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #818cf8;
    }

    /* ---- Metric Cards ---- */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.05) 100%);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 12px;
        padding: 16px 20px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.15);
    }

    div[data-testid="stMetric"] label {
        color: #a5b4fc !important;
        font-weight: 500;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #e0e7ff !important;
        font-weight: 700;
    }

    /* ---- Buttons ---- */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 8px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #818cf8 0%, #a78bfa 100%);
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4);
        transform: translateY(-1px);
    }

    /* ---- Cards / Expanders ---- */
    .stExpander {
        border: 1px solid rgba(99, 102, 241, 0.2) !important;
        border-radius: 12px !important;
        background: rgba(15, 15, 35, 0.5);
    }

    /* ---- Tabs ---- */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 500;
    }

    /* ---- DataFrame / Tables ---- */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }

    /* ---- Status Badges ---- */
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
    }
    .status-lead { background: rgba(251, 191, 36, 0.2); color: #fbbf24; }
    .status-active { background: rgba(34, 197, 94, 0.2); color: #22c55e; }
    .status-inactive { background: rgba(156, 163, 175, 0.2); color: #9ca3af; }
    .status-closed { background: rgba(239, 68, 68, 0.2); color: #ef4444; }

    /* ---- Hero Section ---- */
    .hero-title {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #6366f1, #a78bfa, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }

    .hero-subtitle {
        color: #94a3b8;
        font-size: 1.1rem;
        margin-top: 4px;
    }

    /* ---- Chat Bubbles ---- */
    .chat-user {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        padding: 12px 16px;
        border-radius: 16px 16px 4px 16px;
        margin: 8px 0;
        max-width: 80%;
        float: right;
        clear: both;
    }

    .chat-assistant {
        background: rgba(30, 30, 60, 0.8);
        border: 1px solid rgba(99, 102, 241, 0.2);
        color: #e0e7ff;
        padding: 12px 16px;
        border-radius: 16px 16px 16px 4px;
        margin: 8px 0;
        max-width: 80%;
        float: left;
        clear: both;
    }

    /* ---- Hide Streamlit branding ---- */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---- Sidebar ----
with st.sidebar:
    st.markdown("## 🚀 ProposalFlow AI")
    st.markdown("---")
    st.markdown(
        """
        **Multi-Agent Business Assistant**

        Powered by:
        - 🤖 Google Gemini 2.0 Flash
        - 🔗 LangGraph Multi-Agent
        - 📄 RAG with FAISS
        - 🗄️ PostgreSQL
        """
    )
    st.markdown("---")

    # Connection status
    from api_client import api

    if api.health_check():
        st.success("✅ Backend Connected")
    else:
        st.error("❌ Backend Unavailable")
        st.info("Start the backend with: `docker-compose up`")

    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #64748b; font-size: 12px;">
            ProposalFlow AI v1.0<br>
            Built with ❤️ using LangGraph
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---- Main Content ----
st.markdown('<p class="hero-title">Welcome to ProposalFlow AI</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-subtitle">Your AI-powered business assistant for proposals, quotations, and client management</p>',
    unsafe_allow_html=True,
)

st.markdown("---")

# ---- Quick Stats ----
try:
    overview = api.get_analytics_overview()
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Total Clients", overview.get("total_clients", 0))
    with col2:
        st.metric("Active Projects", overview.get("active_projects", 0))
    with col3:
        st.metric("Proposals Sent", overview.get("proposals_sent", 0))
    with col4:
        st.metric("Accepted", overview.get("proposals_accepted", 0))
    with col5:
        st.metric("Pending Follow-ups", overview.get("pending_follow_ups", 0))
except Exception:
    st.info("📊 Connect to the backend to view analytics")

st.markdown("---")

# ---- Quick Actions ----
st.subheader("⚡ Quick Actions")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(139,92,246,0.1));
                    border: 1px solid rgba(99,102,241,0.3); border-radius: 16px; padding: 24px; text-align: center;">
            <div style="font-size: 2rem;">📝</div>
            <div style="font-weight: 600; margin: 8px 0; color: #e0e7ff;">Generate Proposal</div>
            <div style="color: #94a3b8; font-size: 13px;">Create AI-powered proposals</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Go to Proposals", key="btn_proposals", use_container_width=True):
        st.switch_page("pages/3_Proposal_Generator.py")

with col2:
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, rgba(34,197,94,0.15), rgba(16,185,129,0.1));
                    border: 1px solid rgba(34,197,94,0.3); border-radius: 16px; padding: 24px; text-align: center;">
            <div style="font-size: 2rem;">💰</div>
            <div style="font-weight: 600; margin: 8px 0; color: #e0e7ff;">Create Quotation</div>
            <div style="color: #94a3b8; font-size: 13px;">Auto-calculate pricing</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Go to Quotations", key="btn_quotations", use_container_width=True):
        st.switch_page("pages/4_Quotation_Generator.py")

with col3:
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, rgba(251,191,36,0.15), rgba(245,158,11,0.1));
                    border: 1px solid rgba(251,191,36,0.3); border-radius: 16px; padding: 24px; text-align: center;">
            <div style="font-size: 2rem;">📧</div>
            <div style="font-weight: 600; margin: 8px 0; color: #e0e7ff;">Draft Email</div>
            <div style="color: #94a3b8; font-size: 13px;">AI-generated client emails</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Go to Emails", key="btn_emails", use_container_width=True):
        st.switch_page("pages/5_Email_Generator.py")

with col4:
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, rgba(236,72,153,0.15), rgba(219,39,119,0.1));
                    border: 1px solid rgba(236,72,153,0.3); border-radius: 16px; padding: 24px; text-align: center;">
            <div style="font-size: 2rem;">💬</div>
            <div style="font-weight: 600; margin: 8px 0; color: #e0e7ff;">Chat Assistant</div>
            <div style="color: #94a3b8; font-size: 13px;">Ask anything about business</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Go to Chat", key="btn_chat", use_container_width=True):
        st.switch_page("pages/7_Chat_Assistant.py")

st.markdown("---")

# ---- Architecture Overview ----
st.subheader("🏗️ System Architecture")
st.markdown(
    """
    ProposalFlow AI uses a **multi-agent architecture** powered by LangGraph:

    | Agent | Role |
    |-------|------|
    | 🎯 **Supervisor** | Routes requests to specialized agents |
    | 🔍 **Client Analysis** | Extracts requirements from uploaded documents |
    | 📝 **Proposal Generator** | Creates professional project proposals |
    | 💰 **Pricing Engine** | Calculates costs and generates quotations |
    | 📧 **Email Drafter** | Composes client-facing emails |
    | 📊 **CRM Manager** | Manages client data and follow-ups |

    All agents communicate through a shared **state graph** and use **RAG** (FAISS + Gemini Embeddings)
    to retrieve relevant context from your uploaded knowledge base.
    """
)
