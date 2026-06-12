"""
ProposalFlow AI — Proposal Generator Page
AI-powered proposal generation with template selection and preview.
"""

import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Proposal Generator — ProposalFlow AI", page_icon="📝", layout="wide")

st.markdown('<p style="font-size:2rem;font-weight:700;background:linear-gradient(135deg,#6366f1,#a78bfa);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">📝 Proposal Generator</p>', unsafe_allow_html=True)
st.markdown("Generate professional proposals powered by AI agents and your knowledge base")
st.markdown("---")

from api_client import api

# ---- Proposal Configuration ----
st.subheader("⚙️ Configure Proposal")

col_left, col_right = st.columns(2)

with col_left:
    # Select client & project
    try:
        clients_data = api.get_clients(limit=100)
        clients = clients_data.get("clients", [])
        client_options = {f"{c['client_name']} ({c.get('company', 'N/A')})": c["id"] for c in clients}

        if not client_options:
            st.warning("No clients found. Please create a client first.")
            st.stop()

        selected_client = st.selectbox("Select Client", list(client_options.keys()))
        client_id = client_options[selected_client]

        # Get projects for this client
        projects_data = api.get_projects(client_id=client_id)
        projects = projects_data.get("projects", [])
        project_options = {f"{p['project_name']} ({p.get('status', 'draft')})": p["id"] for p in projects}

        if not project_options:
            st.warning("No projects found for this client. Create a project first.")

            with st.expander("➕ Quick Create Project"):
                with st.form("quick_project"):
                    proj_name = st.text_input("Project Name")
                    proj_desc = st.text_area("Description", height=80)
                    proj_type = st.selectbox("Type", ["software_development", "ai_ml", "web_application", "consulting"])
                    proj_budget = st.number_input("Estimated Budget ($)", min_value=0, step=1000)
                    proj_timeline = st.text_input("Timeline", placeholder="e.g., 3 months")

                    if st.form_submit_button("Create Project"):
                        try:
                            proj = api.create_project({
                                "client_id": client_id,
                                "project_name": proj_name,
                                "description": proj_desc,
                                "project_type": proj_type,
                                "budget": proj_budget if proj_budget > 0 else None,
                                "timeline": proj_timeline or None,
                            })
                            st.success(f"Project '{proj['project_name']}' created!")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
            st.stop()

        selected_project = st.selectbox("Select Project", list(project_options.keys()))
        project_id = project_options[selected_project]

    except Exception as e:
        st.error(f"Could not load data: {e}")
        st.stop()

with col_right:
    template_type = st.selectbox(
        "Proposal Template",
        ["software_development", "ai_ml", "web_application", "consulting"],
        format_func=lambda x: {
            "software_development": "🖥️ Software Development",
            "ai_ml": "🤖 AI/ML Project",
            "web_application": "🌐 Web Application",
            "consulting": "💼 Consulting Services",
        }.get(x, x),
    )

    additional_context = st.text_area(
        "Additional Instructions (Optional)",
        placeholder="E.g., Focus on scalability, mention our AI expertise, include case studies...",
        height=120,
    )

st.markdown("---")

# ---- Generate Button ----
col_gen, col_spacer = st.columns([1, 3])
with col_gen:
    generate_clicked = st.button("🚀 Generate Proposal", use_container_width=True, type="primary")

if generate_clicked:
    with st.spinner("🤖 AI agents are crafting your proposal... This may take 30-60 seconds."):
        try:
            result = api.generate_proposal({
                "project_id": project_id,
                "template_type": template_type,
                "additional_context": additional_context or None,
            })

            st.success("✅ Proposal generated successfully!")
            st.balloons()

            # Store in session for preview
            st.session_state["last_proposal"] = result

        except Exception as e:
            st.error(f"❌ Failed to generate proposal: {e}")

# ---- Proposal Preview ----
if "last_proposal" in st.session_state:
    st.markdown("---")
    st.subheader("📄 Generated Proposal Preview")

    proposal = st.session_state["last_proposal"]

    # Proposal metadata
    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1:
        st.markdown(f"**Title:** {proposal.get('title', 'Untitled')}")
    with col_m2:
        st.markdown(f"**Version:** {proposal.get('version', 1)}")
    with col_m3:
        st.markdown(f"**Status:** {proposal.get('status', 'draft').upper()}")

    # Proposal content in a styled container
    st.markdown(
        f"""
        <div style="background:rgba(15,15,35,0.6); border:1px solid rgba(99,102,241,0.2);
                    border-radius:16px; padding:24px 32px; margin:16px 0;">
        """,
        unsafe_allow_html=True,
    )
    st.markdown(proposal.get("content", "No content generated."))
    st.markdown("</div>", unsafe_allow_html=True)

    # Actions
    col_a1, col_a2, col_a3 = st.columns(3)
    with col_a1:
        st.download_button(
            "📥 Download as Markdown",
            data=proposal.get("content", ""),
            file_name=f"proposal_{proposal.get('id', 'draft')}.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with col_a2:
        if st.button("🔄 Regenerate", use_container_width=True):
            del st.session_state["last_proposal"]
            st.rerun()

st.markdown("---")

# ---- Previous Proposals ----
st.subheader("📚 Previous Proposals")

try:
    proposals_data = api.get_proposals()
    proposals = proposals_data.get("proposals", [])

    if proposals:
        for prop in proposals[:10]:
            status_colors = {
                "draft": "#818cf8", "sent": "#fbbf24",
                "accepted": "#22c55e", "rejected": "#ef4444"
            }
            color = status_colors.get(prop.get("status", ""), "#94a3b8")

            with st.expander(f"📄 {prop.get('title', 'Untitled')} — v{prop.get('version', 1)}"):
                st.markdown(f"**Status:** :{prop.get('status', 'draft')}: `{prop.get('status', 'draft').upper()}`")
                st.markdown(f"**Created:** {prop.get('created_at', 'N/A')}")
                st.markdown("---")
                st.markdown(prop.get("content", "")[:500] + "...")
    else:
        st.info("No proposals generated yet. Create your first one above! 🚀")

except Exception:
    st.info("Connect to the backend to view previous proposals.")
