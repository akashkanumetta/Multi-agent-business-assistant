"""
ProposalFlow AI — Client Management Page
Full CRUD interface for managing clients with status tracking.
"""

import streamlit as st

st.set_page_config(page_title="Clients — ProposalFlow AI", page_icon="👥", layout="wide")

st.markdown('<p style="font-size:2rem;font-weight:700;background:linear-gradient(135deg,#6366f1,#a78bfa);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">👥 Client Management</p>', unsafe_allow_html=True)
st.markdown("Manage your clients, track statuses, and view project history")
st.markdown("---")

from api_client import api

# ---- Add New Client ----
with st.expander("➕ Add New Client", expanded=False):
    with st.form("create_client_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Client Name *", placeholder="John Doe")
            email = st.text_input("Email *", placeholder="john@company.com")
            company = st.text_input("Company", placeholder="Acme Corp")
        with col2:
            phone = st.text_input("Phone", placeholder="+1-555-0100")
            industry = st.selectbox("Industry", ["", "Technology", "Finance", "Healthcare", "Education", "Retail", "Manufacturing", "Consulting", "Other"])
            notes = st.text_area("Notes", placeholder="Any additional notes...", height=80)

        submitted = st.form_submit_button("✨ Create Client", use_container_width=True)

        if submitted:
            if not name or not email:
                st.error("Client name and email are required.")
            else:
                try:
                    data = {
                        "client_name": name,
                        "email": email,
                        "company": company or None,
                        "phone": phone or None,
                        "industry": industry or None,
                        "notes": notes or None,
                    }
                    result = api.create_client(data)
                    st.success(f"✅ Client '{result['client_name']}' created successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to create client: {e}")

st.markdown("---")

# ---- Client List ----
st.subheader("📋 Client Directory")

# Filters
col_filter1, col_filter2, col_filter3 = st.columns([2, 1, 1])
with col_filter1:
    search_query = st.text_input("🔍 Search", placeholder="Search by name or company...", label_visibility="collapsed")
with col_filter2:
    status_filter = st.selectbox("Status", ["All", "lead", "active", "inactive", "closed"])
with col_filter3:
    sort_by = st.selectbox("Sort", ["Newest", "Oldest", "Name A-Z"])

try:
    params = {"limit": 100}
    if status_filter != "All":
        params["status"] = status_filter

    clients_data = api.get_clients(**params)
    clients = clients_data.get("clients", [])

    # Client-side search filter
    if search_query:
        query_lower = search_query.lower()
        clients = [
            c for c in clients
            if query_lower in c.get("client_name", "").lower()
            or query_lower in (c.get("company") or "").lower()
            or query_lower in (c.get("email") or "").lower()
        ]

    if not clients:
        st.info("No clients found. Add your first client above! 👆")
    else:
        st.caption(f"Showing {len(clients)} client(s)")

        for client in clients:
            status = client.get("status", "lead")
            status_emoji = {"lead": "🟡", "active": "🟢", "inactive": "⚪", "closed": "🔴"}.get(status, "⚪")
            status_label = status.capitalize()

            with st.container():
                col_info, col_actions = st.columns([4, 1])

                with col_info:
                    st.markdown(
                        f"""
                        <div style="background:rgba(30,30,60,0.4); border:1px solid rgba(99,102,241,0.15);
                                    border-radius:12px; padding:16px 20px; margin:4px 0;">
                            <div style="display:flex; justify-content:space-between; align-items:center;">
                                <div>
                                    <span style="font-size:1.1rem; font-weight:600; color:#e0e7ff;">
                                        {status_emoji} {client['client_name']}
                                    </span>
                                    <span style="background:rgba(99,102,241,0.15); color:#a5b4fc; padding:2px 10px;
                                                 border-radius:12px; font-size:11px; margin-left:10px; font-weight:500;">
                                        {status_label}
                                    </span>
                                </div>
                            </div>
                            <div style="margin-top:8px; color:#94a3b8; font-size:13px;">
                                🏢 {client.get('company', 'N/A')} &nbsp;|&nbsp;
                                📧 {client.get('email', '')} &nbsp;|&nbsp;
                                📱 {client.get('phone', 'N/A')} &nbsp;|&nbsp;
                                🏭 {client.get('industry', 'N/A')}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                with col_actions:
                    st.markdown("<br>", unsafe_allow_html=True)
                    new_status = st.selectbox(
                        "Update Status",
                        ["lead", "active", "inactive", "closed"],
                        index=["lead", "active", "inactive", "closed"].index(status),
                        key=f"status_{client['id']}",
                        label_visibility="collapsed",
                    )
                    if new_status != status:
                        try:
                            api.update_client(client["id"], {"status": new_status})
                            st.success(f"Updated to {new_status}")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))

except Exception as e:
    st.warning("⚠️ Could not load clients. Make sure the backend is running.")
    with st.expander("Error Details"):
        st.code(str(e))
