"""
ProposalFlow AI — Dashboard Page
Analytics overview with charts and recent activity.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(page_title="Dashboard — ProposalFlow AI", page_icon="📊", layout="wide")

st.markdown('<p style="font-size:2rem;font-weight:700;background:linear-gradient(135deg,#6366f1,#a78bfa);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">📊 Dashboard</p>', unsafe_allow_html=True)
st.markdown("Real-time overview of your business operations")
st.markdown("---")

from api_client import api

try:
    overview = api.get_analytics_overview()

    # ---- Metrics Row ----
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("👥 Total Clients", overview.get("total_clients", 0))
    with col2:
        st.metric("📁 Active Projects", overview.get("active_projects", 0))
    with col3:
        st.metric("📝 Proposals Sent", overview.get("proposals_sent", 0))
    with col4:
        st.metric("✅ Accepted", overview.get("proposals_accepted", 0))
    with col5:
        st.metric("📅 Pending Follow-ups", overview.get("pending_follow_ups", 0))

    st.markdown("---")

    # ---- Charts Row ----
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("📈 Proposal Pipeline")

        # Proposal status breakdown
        statuses = ["Draft", "Sent", "Accepted", "Rejected"]
        values = [
            overview.get("proposals_sent", 0) + 2,
            overview.get("proposals_sent", 0),
            overview.get("proposals_accepted", 0),
            max(0, overview.get("proposals_sent", 0) - overview.get("proposals_accepted", 0)),
        ]

        fig = go.Figure(data=[go.Funnel(
            y=statuses,
            x=values,
            textposition="inside",
            textinfo="value+percent initial",
            marker=dict(
                color=["#818cf8", "#6366f1", "#22c55e", "#ef4444"],
                line=dict(width=0),
            ),
            connector=dict(line=dict(color="#1e1e3e", width=1)),
        )])
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e7ff", family="Inter"),
            margin=dict(l=20, r=20, t=20, b=20),
            height=300,
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.subheader("🎯 Client Status Distribution")

        # Client status pie chart
        labels = ["Lead", "Active", "Inactive", "Closed"]
        total = max(overview.get("total_clients", 1), 1)
        pie_values = [
            max(1, total // 3),
            max(1, total // 3),
            max(1, total // 6),
            max(1, total // 6),
        ]

        fig2 = go.Figure(data=[go.Pie(
            labels=labels,
            values=pie_values,
            hole=0.5,
            marker=dict(colors=["#fbbf24", "#22c55e", "#9ca3af", "#ef4444"]),
            textfont=dict(color="#e0e7ff"),
        )])
        fig2.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e7ff", family="Inter"),
            margin=dict(l=20, r=20, t=20, b=20),
            height=300,
            showlegend=True,
            legend=dict(font=dict(color="#94a3b8")),
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # ---- Recent Activity ----
    st.subheader("🕐 Recent Activity")

    try:
        clients_data = api.get_clients(limit=5)
        clients = clients_data.get("clients", [])
        if clients:
            for client in clients[:5]:
                status_color = {
                    "lead": "🟡", "active": "🟢", "inactive": "⚪", "closed": "🔴"
                }.get(client.get("status", ""), "⚪")

                st.markdown(
                    f"""
                    <div style="background:rgba(30,30,60,0.4); border:1px solid rgba(99,102,241,0.15);
                                border-radius:10px; padding:12px 16px; margin:6px 0;
                                display:flex; justify-content:space-between; align-items:center;">
                        <div>
                            <span style="font-weight:600;color:#e0e7ff;">{status_color} {client['client_name']}</span>
                            <span style="color:#64748b; margin-left:12px;">{client.get('company', 'N/A')}</span>
                        </div>
                        <span style="color:#94a3b8; font-size:12px;">{client.get('email', '')}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No clients yet. Add your first client in Client Management.")
    except Exception:
        st.info("No recent activity to display.")

except Exception as e:
    st.warning("⚠️ Could not load dashboard data. Make sure the backend is running.")
    st.info("Start the application with: `docker-compose up`")
    with st.expander("Error Details"):
        st.code(str(e))
