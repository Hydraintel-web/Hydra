"""HYDRA Sentinel dashboard entry point."""

import streamlit as st

from hydra.agents import EXPERT_BOARD
from hydra.config import settings
from hydra.ledger import Ledger

st.set_page_config(page_title="HYDRA | Sentinel", page_icon="🐉", layout="wide")
st.markdown(
    """<style>
    .stApp { background: #090909; color: #F0E6C8; }
    h1, h2, h3 { color: #D4AF37; }
    [data-testid="stMetricValue"] { color: #D4AF37; }
    </style>""",
    unsafe_allow_html=True,
)
st.title("🐉 HYDRA | SENTINEL")
st.caption("OMNI-QUANTUM operations foundation • Read-only by default")

ledger = Ledger(settings.database_path)
entries = ledger.entries(limit=100)
left, middle, right = st.columns(3)
left.metric("ExpertBoard agents", len(EXPERT_BOARD))
middle.metric("Ledger entries", len(entries))
right.metric(
    "Approval-gated roles",
    sum(agent.requires_human_approval for agent in EXPERT_BOARD),
)

st.warning(
    "Trading and wallet execution are disabled. Market data, simulation, and "
    "wallet-owner authorization must be implemented and validated before live transactions."
)

tab_board, tab_ledger, tab_controls = st.tabs(["ExpertBoard", "Ledger", "Safety"])
with tab_board:
    for agent in EXPERT_BOARD:
        with st.expander(agent.name):
            st.write(agent.responsibility)
            st.caption("Permitted: " + ", ".join(agent.permitted_actions))
            approval = "Yes" if agent.requires_human_approval else "No"
            st.caption("Human approval required: " + approval)

with tab_ledger:
    st.caption(
        "Internal marketplace credits are accounting units, not cash, deposits, or tokens."
    )
    if entries:
        st.dataframe(entries, use_container_width=True, hide_index=True)
    else:
        st.info("No ledger activity yet. No sample transactions have been fabricated.")

with tab_controls:
    st.write("Environment:", settings.environment)
    st.write("AI provider enabled:", settings.ai_enabled)
    st.write("Live trading:", "DISABLED")
    st.write("Private keys:", "Not accepted or stored by this application")
    st.write("Database:", str(settings.database_path))
