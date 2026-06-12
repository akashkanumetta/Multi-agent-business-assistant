"""
ProposalFlow AI — Chat Assistant Page
Interactive chat interface powered by the multi-agent system.
"""

import streamlit as st
import uuid

st.set_page_config(page_title="Chat Assistant — ProposalFlow AI", page_icon="💬", layout="wide")

st.markdown('<p style="font-size:2rem;font-weight:700;background:linear-gradient(135deg,#ec4899,#db2777);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">💬 Chat Assistant</p>', unsafe_allow_html=True)
st.markdown("Ask anything — the AI supervisor will route to the best agent for the task")
st.markdown("---")

from api_client import api

# ---- Session Management ----
if "chat_session_id" not in st.session_state:
    st.session_state.chat_session_id = str(uuid.uuid4())[:8]

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

# Sidebar controls
with st.sidebar:
    st.markdown("### 💬 Chat Controls")
    if st.button("🔄 New Conversation", use_container_width=True):
        st.session_state.chat_session_id = str(uuid.uuid4())[:8]
        st.session_state.chat_messages = []
        st.rerun()

    st.markdown(f"**Session:** `{st.session_state.chat_session_id}`")

    st.markdown("---")
    st.markdown(
        """
        **Example queries:**
        - "Analyze client requirements for an AI project"
        - "Generate a proposal for web development"
        - "Calculate costs for a 6-month project"
        - "Draft a follow-up email to the client"
        - "Update CRM status for client XYZ"
        """
    )

# ---- Chat History ----
for msg in st.session_state.chat_messages:
    if msg["role"] == "user":
        with st.chat_message("user", avatar="👤"):
            st.markdown(msg["content"])
    else:
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(msg["content"])
            if msg.get("agent"):
                agent_badges = {
                    "supervisor": "🎯", "client_analysis": "🔍",
                    "proposal_generator": "📝", "pricing": "💰",
                    "email": "📧", "crm": "📊",
                }
                badge = agent_badges.get(msg["agent"], "🤖")
                st.caption(f"{badge} Handled by: **{msg['agent'].replace('_', ' ').title()}** agent")

# ---- Chat Input ----
if prompt := st.chat_input("Ask ProposalFlow AI anything..."):
    # Show user message
    st.session_state.chat_messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    # Get AI response
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("🤖 Processing with multi-agent system..."):
            try:
                result = api.send_chat_message(
                    message=prompt,
                    session_id=st.session_state.chat_session_id,
                )

                response_text = result.get("response", "I couldn't process that request.")
                agent_used = result.get("agent_used")

                st.markdown(response_text)

                if agent_used:
                    agent_badges = {
                        "supervisor": "🎯", "client_analysis": "🔍",
                        "proposal_generator": "📝", "pricing": "💰",
                        "email": "📧", "crm": "📊",
                    }
                    badge = agent_badges.get(agent_used, "🤖")
                    st.caption(f"{badge} Handled by: **{agent_used.replace('_', ' ').title()}** agent")

                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "content": response_text,
                    "agent": agent_used,
                })

            except Exception as e:
                error_msg = f"Sorry, I encountered an error: {str(e)}"
                st.error(error_msg)
                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "content": error_msg,
                    "agent": None,
                })

# ---- Empty State ----
if not st.session_state.chat_messages:
    st.markdown(
        """
        <div style="text-align:center; padding:60px 20px; color:#64748b;">
            <div style="font-size:4rem; margin-bottom:16px;">🤖</div>
            <div style="font-size:1.2rem; font-weight:500; color:#94a3b8; margin-bottom:8px;">
                How can I help you today?
            </div>
            <div style="font-size:0.9rem; max-width:500px; margin:0 auto;">
                I can analyze client requirements, generate proposals, calculate pricing,
                draft emails, and manage your CRM. Just type your request below!
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
