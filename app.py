"""HYDRA Sentinel command center: live research, forecast ranking, token checks, and ledger."""
from __future__ import annotations

import streamlit as st

from hydra.agents import EXPERT_BOARD
from hydra.bootybucks import ChainReadError, inspect_bootybucks
from hydra.config import settings
from hydra.forecast import MODEL_VERSION, get_top_forecasts
from hydra.ledger import Ledger

st.set_page_config(page_title="HYDRA | Sentinel Command", page_icon="🐉", layout="wide")
st.markdown(
    """
    <style>
    .stApp { background: radial-gradient(circle at 50% 0%, #24070c 0%, #090909 42%, #050505 100%); color: #F0E6C8; }
    h1, h2, h3 { color: #FCE082 !important; font-family: Georgia, serif; }
    [data-testid="stMetricValue"] { color: #FCE082; }
    [data-testid="stMetricLabel"] { color: #D4AF37; }
    [data-testid="stSidebar"] { background: #10090b; border-right: 1px solid #8B0000; }
    div[data-testid="stDataFrame"] { border: 1px solid #8B0000; }
    .hydra-kicker { color:#FF3344; letter-spacing:.22em; font-weight:800; font-size:.72rem; }
    .hydra-panel { border:1px solid #D4AF37; border-left:4px solid #B22222; border-radius:12px; padding:16px; background:rgba(8,8,8,.78); }
    </style>
    """,
    unsafe_allow_html=True,
)

ledger = Ledger(settings.database_path)
entries = ledger.entries(limit=100)

st.markdown('<div class="hydra-kicker">SENTINEL CORPORATION • H.A.I.L. • BASE MAINNET INTELLIGENCE</div>',
            unsafe_allow_html=True)
st.title("🐉 HYDRA // SENTINEL COMMAND")
st.caption("OMNI-QUANTUM operations • Crimson / Obsidian / Gold • Live data, no fabricated activity")

pages = st.tabs(["COMMAND", "2H FORECAST", "BOOTY BUCKS", "EXPERTBOARD", "LEDGER", "CONTROL & AUDIT"])

with pages[0]:
    a, b, c, d = st.columns(4)
    a.metric("ExpertBoard agents", len(EXPERT_BOARD))
    b.metric("Ledger entries", len(entries))
    c.metric("Approval-gated agents", sum(agent.requires_human_approval for agent in EXPERT_BOARD))
    d.metric("Live execution", "NOT CONNECTED")
    st.markdown(
        '<div class="hydra-panel"><b>Operating posture:</b> LIVE RESEARCH is available. '
        'LIVE EXECUTION is not implemented in this release. EMERGENCY HALT is the required '
        'future execution control. No private keys or seed phrases are accepted by HYDRA.</div>',
        unsafe_allow_html=True,
    )
    st.subheader("Operations overview")
    st.write("Use the forecast board for live market research, the token panel for read-only Base checks, "
             "and the ledger for internal Booty Bucks accounting. These are separate economic records.")
    st.warning("A forecast is an estimate, not a promise or an instruction to buy. Live transaction signing and broadcasting are not enabled.")

with pages[1]:
    st.subheader("Top 10 • Projected two-hour movers")
    st.caption(f"Model: {MODEL_VERSION} • Binance Spot • 24 five-minute candles per pair • Refresh before acting")
    if st.button("↻ Refresh live market scan", key="refresh_forecast"):
        st.cache_data.clear()
    @st.cache_data(ttl=30, show_spinner=False)
    def load_forecasts():
        return get_top_forecasts(limit=10, universe_limit=35)
    try:
        with st.spinner("Reading live spot candles and ranking liquid USDT pairs..."):
            forecasts = load_forecasts()
        if not forecasts:
            st.info("No eligible market rows were returned. No forecast has been fabricated.")
        else:
            st.dataframe(
                [
                    {
                        "Rank": i + 1,
                        "Asset": row["symbol"].removesuffix("USDT"),
                        "Price (USDT)": round(row["price"], 8),
                        "Projected next 2h": f'{row["projected_change_2h"]:+.2f}%',
                        "Model range": f'{row["range_low_2h"]:+.2f}% to {row["range_high_2h"]:+.2f}%',
                        "Confidence score": f'{row["confidence"]:.0f}/80',
                        "Observed last 2h": f'{row["change_2h"]:+.2f}%',
                        "Observed last 30m": f'{row["change_30m"]:+.2f}%',
                        "Taker buy ratio": f'{row["taker_buy_ratio_30m"]:.2f}',
                        "2h quote volume": round(row["quote_volume_2h"]),
                    }
                    for i, row in enumerate(forecasts)
                ],
                use_container_width=True,
                hide_index=True,
            )
            st.caption("The model dampens observed two-hour and 30-minute momentum, adds a small order-flow term, "
                       "and penalizes volatility. Confidence is a heuristic score, not a probability. "
                       "The model is not yet backtested or calibrated; ranges are uncertainty bands, not stop-losses.")
    except Exception as exc:
        st.error(f"Live market scan unavailable: {exc}")
        st.caption("HYDRA does not replace missing exchange data with sample prices.")

with pages[2]:
    st.subheader("Booty Bucks • Base mainnet verification")
    st.caption("Configured token address: " + settings.booty_bucks_address)
    if st.button("↻ Read contract from Base", key="refresh_booty"):
        st.cache_data.clear()
    @st.cache_data(ttl=60, show_spinner=False)
    def load_booty():
        return inspect_bootybucks(settings.booty_bucks_address)
    try:
        token = load_booty()
        x, y, z = st.columns(3)
        x.metric("Network", "Base" if token["chain_match"] else str(token["chain_id"]))
        y.metric("Contract deployed", "YES" if token["deployed"] else "NO")
        z.metric("ERC-20 reads", "OK" if token["status"] == "CHAIN_AND_ERC20_READS_OK" else "BLOCKED")
        if token.get("status") == "CHAIN_AND_ERC20_READS_OK":
            st.write("Name:", token.get("name") or "Unavailable")
            st.write("Symbol:", token.get("symbol") or "Unavailable")
            st.write("Decimals:", token.get("decimals"))
            st.write("Total supply:", f'{token["total_supply"]:,.4f}' if token.get("total_supply") is not None else "Unavailable")
        st.warning("RPC checks prove only that a contract is deployed on Base and responds to basic ERC-20 reads. "
                   "They do NOT prove source verification, ownership safety, liquidity-lock claims, holder distribution, "
                   "tax behavior, or BootyVerse escrow/settlement functionality.")
        st.link_button("Open configured token on BaseScan", token["explorer_url"])
    except ChainReadError as exc:
        st.error(f"Base verification unavailable: {exc}")
    st.error("Identity conflict: an older HYDRA dossier lists 0xedf077e768a1443cdeabc771ecb913c73c2949e8, "
             "while the current launch page and verification kit identify 0x72fe72Bd95D98383bF13A48d3B4e6E9Cd260dE7a. "
             "Do not treat these addresses as interchangeable.")
    st.warning("The latest independent market listing retrieved for the current address marked source code unverified, "
               "reported 7 holders, about $4 liquidity and about $1 of 24h volume. That listing may be stale; "
               "refresh independent sources before any token interaction.")
    st.caption("The supplied token source includes ERC-20 burn, permit/votes, mutable admin metadata, and cross-chain bridge mint/burn hooks. "
               "The separate distributor source describes vesting and allocation functions. Neither source alone proves deployment "
               "or that marketplace escrow and 5% settlement burns are live.")

with pages[3]:
    st.subheader("ExpertBoard • governed agent registry")
    for agent in EXPERT_BOARD:
        with st.expander(agent.name):
            st.write(agent.responsibility)
            st.caption("Permitted research/control actions: " + ", ".join(agent.permitted_actions))
            st.caption("Human approval required: " + ("Yes" if agent.requires_human_approval else "No"))
    st.info("Agents can research, forecast, reconcile, review, and create approval-bound intents. "
            "They cannot independently sign or broadcast transactions.")

with pages[4]:
    st.subheader("BootyVerse internal ledger")
    st.caption("Internal credits are accounting units. They are not cash, deposits, or automatically the same as the on-chain token.")
    if entries:
        st.dataframe(entries, use_container_width=True, hide_index=True)
    else:
        st.info("No ledger activity yet. No sample transactions have been fabricated.")

with pages[5]:
    st.subheader("Control plane")
    st.write("Environment:", settings.environment)
    st.write("AI provider enabled:", settings.ai_enabled)
    st.write("Market research:", "LIVE READ-ONLY")
    st.write("Wallet signing:", "NOT CONNECTED")
    st.write("Transaction broadcasting:", "DISABLED")
    st.write("Emergency halt:", "Execution unavailable in this release")
    st.write("Private keys / seed phrases:", "Never requested or stored")
    st.write("Database:", str(settings.database_path))
    st.warning("Before any live execution release: independent contract review, threat model, wallet-owner signing boundary, "
               "position and daily-loss limits, replay protection, audit log integrity, monitoring, incident response, and "
               "an independently tested emergency halt are mandatory.")
