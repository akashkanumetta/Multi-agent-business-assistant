"""
ProposalFlow AI — Quotation Generator Page
AI-powered cost estimation and quotation creation.
"""

import streamlit as st

st.set_page_config(page_title="Quotation Generator — ProposalFlow AI", page_icon="💰", layout="wide")

st.markdown('<p style="font-size:2rem;font-weight:700;background:linear-gradient(135deg,#22c55e,#10b981);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">💰 Quotation Generator</p>', unsafe_allow_html=True)
st.markdown("Auto-calculate project costs and generate professional quotations")
st.markdown("---")

from api_client import api

# ---- Configuration ----
st.subheader("⚙️ Configure Quotation")

col1, col2 = st.columns(2)

with col1:
    try:
        projects_data = api.get_projects(limit=100)
        projects = projects_data.get("projects", [])
        project_options = {
            f"{p['project_name']} (Client ID: {p.get('client_id', 'N/A')})": p["id"]
            for p in projects
        }

        if not project_options:
            st.warning("No projects found. Create a project first from the Proposal Generator page.")
            st.stop()

        selected_project = st.selectbox("Select Project", list(project_options.keys()))
        project_id = project_options[selected_project]

    except Exception as e:
        st.error(f"Could not load projects: {e}")
        st.stop()

with col2:
    include_breakdown = st.toggle("Include Detailed Breakdown", value=True)
    discount_percent = st.slider("Discount (%)", min_value=0, max_value=50, value=0, step=5)

# ---- Pricing Reference ----
with st.expander("📊 Pricing Reference Rates"):
    st.markdown(
        """
        | Role | Hourly Rate |
        |------|------------|
        | Junior Developer | $50/hr |
        | Senior Developer | $100/hr |
        | Tech Lead | $150/hr |
        | ML Engineer | $120/hr |
        | UI/UX Designer | $80/hr |
        | Project Manager | $90/hr |
        | QA Engineer | $60/hr |

        **Complexity Multipliers:** Low (1.0x) | Medium (1.3x) | High (1.6x) | Enterprise (2.0x)
        """
    )

st.markdown("---")

# ---- Generate ----
if st.button("💰 Generate Quotation", use_container_width=False, type="primary"):
    with st.spinner("🤖 Pricing agent is calculating costs..."):
        try:
            result = api.generate_quotation({
                "project_id": project_id,
                "include_breakdown": include_breakdown,
                "discount_percent": discount_percent if discount_percent > 0 else None,
            })

            st.success("✅ Quotation generated!")
            st.session_state["last_quotation"] = result

        except Exception as e:
            st.error(f"❌ Failed: {e}")

# ---- Preview ----
if "last_quotation" in st.session_state:
    st.markdown("---")
    st.subheader("📄 Generated Quotation")

    quot = st.session_state["last_quotation"]

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.markdown(f"**Project:** {quot.get('project_name', 'N/A')}")
        st.markdown(f"**Client:** {quot.get('client_name', 'N/A')}")
    with col_m2:
        total = quot.get("total_estimated_cost")
        if total:
            st.metric("Total Estimated Cost", f"${total:,.2f}")

    st.markdown(
        f"""<div style="background:rgba(15,15,35,0.6); border:1px solid rgba(34,197,94,0.2);
                    border-radius:16px; padding:24px 32px; margin:16px 0;">""",
        unsafe_allow_html=True,
    )
    st.markdown(quot.get("quotation_content", "No content generated."))
    st.markdown("</div>", unsafe_allow_html=True)

    st.download_button(
        "📥 Download Quotation",
        data=quot.get("quotation_content", ""),
        file_name=f"quotation_{quot.get('project_id', 'draft')}.md",
        mime="text/markdown",
    )
