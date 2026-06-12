"""
ProposalFlow AI — Email Generator Page
AI-powered email drafting for client communication.
"""

import streamlit as st

st.set_page_config(page_title="Email Generator — ProposalFlow AI", page_icon="📧", layout="wide")

st.markdown('<p style="font-size:2rem;font-weight:700;background:linear-gradient(135deg,#fbbf24,#f59e0b);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">📧 Email Generator</p>', unsafe_allow_html=True)
st.markdown("Draft professional client-facing emails with AI assistance")
st.markdown("---")

from api_client import api

# ---- Configuration ----
col1, col2 = st.columns(2)

with col1:
    try:
        clients_data = api.get_clients(limit=100)
        clients = clients_data.get("clients", [])
        client_options = {
            f"{c['client_name']} ({c.get('company', 'N/A')})": c["id"]
            for c in clients
        }

        if not client_options:
            st.warning("No clients found. Create a client first.")
            st.stop()

        selected_client = st.selectbox("Select Client", list(client_options.keys()))
        client_id = client_options[selected_client]

        # Optionally select project
        projects_data = api.get_projects(client_id=client_id)
        projects = projects_data.get("projects", [])
        project_options = {"— No specific project —": None}
        project_options.update({p["project_name"]: p["id"] for p in projects})

        selected_project = st.selectbox("Related Project (Optional)", list(project_options.keys()))
        project_id = project_options[selected_project]

    except Exception as e:
        st.error(f"Could not load data: {e}")
        st.stop()

with col2:
    email_type = st.selectbox(
        "Email Type",
        ["initial_outreach", "follow_up", "proposal_delivery", "thank_you"],
        format_func=lambda x: {
            "initial_outreach": "🤝 Initial Outreach",
            "follow_up": "🔄 Follow-Up",
            "proposal_delivery": "📄 Proposal Delivery",
            "thank_you": "🙏 Thank You",
        }.get(x, x),
    )

    additional_context = st.text_area(
        "Additional Context",
        placeholder="E.g., Mention our recent meeting, reference their requirements document...",
        height=100,
    )

st.markdown("---")

# ---- Generate ----
if st.button("✉️ Generate Email Draft", type="primary"):
    with st.spinner("🤖 Email agent is drafting..."):
        try:
            result = api.generate_email({
                "client_id": client_id,
                "project_id": project_id,
                "email_type": email_type,
                "additional_context": additional_context or None,
            })

            st.success("✅ Email drafted!")
            st.session_state["last_email"] = result

        except Exception as e:
            st.error(f"❌ Failed: {e}")

# ---- Preview ----
if "last_email" in st.session_state:
    st.markdown("---")
    email = st.session_state["last_email"]

    st.subheader("✉️ Email Preview")

    # Email header
    st.markdown(
        f"""
        <div style="background:rgba(15,15,35,0.6); border:1px solid rgba(251,191,36,0.2);
                    border-radius:16px; padding:24px 32px; margin:16px 0;">
            <div style="color:#94a3b8; font-size:13px; margin-bottom:4px;">TO</div>
            <div style="color:#e0e7ff; font-weight:500; margin-bottom:16px;">{email.get('to_email', 'N/A')}</div>
            <div style="color:#94a3b8; font-size:13px; margin-bottom:4px;">SUBJECT</div>
            <div style="color:#e0e7ff; font-weight:600; font-size:1.1rem; margin-bottom:20px;">{email.get('subject', 'No subject')}</div>
            <div style="border-top:1px solid rgba(99,102,241,0.15); padding-top:16px;">
        """,
        unsafe_allow_html=True,
    )

    st.markdown(email.get("body", "No body generated."))

    st.markdown("</div></div>", unsafe_allow_html=True)

    # Actions
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        # Copy to clipboard workaround
        email_text = f"Subject: {email.get('subject', '')}\n\n{email.get('body', '')}"
        st.download_button(
            "📋 Download Email",
            data=email_text,
            file_name="email_draft.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with col_a2:
        if st.button("🔄 Regenerate", use_container_width=True):
            del st.session_state["last_email"]
            st.rerun()
