"""HYDRA Sentinel command center: live research, forecast ranking, token checks, and ledger."""
from __future__ import annotations

import streamlit as st

from hydra import base_token, bootybucks
from hydra.agents import EXPERT_BOARD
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

pages = st.tabs(["COMMAND", "2H FORECAST", "BOOTY BUCKS", "HYDRA TOKEN", "EXPERTBOARD", "LEDGER", "CONTROL & AUDIT"])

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
        return bootybucks.inspect_bootybucks(settings.booty_bucks_address)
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
    except bootybucks.ChainReadError as exc:
        st.error(f"Booty Bucks Base read unavailable: {exc}")
    st.info("Booty Bucks is an internal marketplace-credit/token reference and is separate from HYDRA TOKEN. "
            "Do not combine their balances, addresses, supply, or market status.")
    st.caption("The internal Booty Bucks ledger and this separate onchain token reference are distinct. "
               "This dashboard does not assert that BootyVerse escrow, settlement, or burn features are live.")


with pages[3]:
    st.subheader("HYDRA TOKEN • Base Mainnet read-only verification")
    st.caption("Existing project-supplied contract and pool references. No transaction signing or broadcasting is available.")
    st.write("HYDRA contract:", settings.hydra_token_address)
    st.write("Reported pool:", settings.hydra_pool_address)
    if st.button("↻ Inspect HYDRA on Base", key="refresh_hydra"):
        st.cache_data.clear()
    @st.cache_data(ttl=45, show_spinner=False)
    def load_hydra():
        return base_token.inspect_hydra(settings.hydra_token_address, settings.hydra_pool_address)
    try:
        report = load_hydra()
        a, b, c = st.columns(3)
        a.metric("Base chain", "8453" if report["chain_id"] == 8453 else str(report["chain_id"]))
        b.metric("Token deployed", "YES" if report["token_deployed"] else "NO")
        c.metric("Reported pool deployed", "YES" if report["pool_deployed"] else "NO")
        if report.get("name") is not None:
            d, e, f = st.columns(3)
            d.metric("Onchain name", report["name"])
            e.metric("Onchain symbol", report["symbol"])
            f.metric("Decimals", report["decimals"])
            st.metric("Onchain total supply", report["total_supply"])
        st.write("Pool contains configured HYDRA token:", report.get("pool_contains_hydra", "UNAVAILABLE"))
        if report.get("pool_token0"):
            st.write("Pool token0:", report["pool_token0"])
            st.write("Pool token1:", report["pool_token1"])
        if report.get("pool_fee_tier") is not None:
            st.write("Pool fee tier:", report["pool_fee_tier"])
        if report.get("eip1967_proxy_detected") is not None:
            st.write("EIP-1967 proxy/beacon detected:", report["eip1967_proxy_detected"])
            st.write("EIP-1967 implementation:", report.get("eip1967_implementation"))
            st.write("EIP-1967 beacon:", report.get("eip1967_beacon"))
            st.caption("A zero EIP-1967 slot does not rule out every nonstandard proxy pattern.")
        elif report.get("proxy_slot_status"):
            st.warning(report["proxy_slot_status"])
        if report.get("max_supply") is not None:
            st.write("MAX_SUPPLY() selector result:", report["max_supply"])
            st.write("admin() selector result (semantics unverified):", report.get("admin", "Unavailable"))
            st.write("originalAdmin() selector result (semantics unverified):", report.get("original_admin", "Unavailable"))
            st.write("Admin balance (raw units):", report.get("current_admin_balance_raw", "Unavailable"))
            st.write("Original admin balance (raw units):", report.get("original_admin_balance_raw", "Unavailable"))
            st.write("isMetadataLocked() selector result:", report.get("metadata_locked", "Unavailable"))
            st.write("isVerified() selector result:", report.get("is_verified_flag", "Unavailable"))
            st.warning("The earlier bytecode mismatch report was invalid: the first verifier substituted originalAdmin into every immutable slot. The corrected immutable-aware comparison is pending. Treat these as raw selector responses until runtime equivalence is established. isVerified() is not BaseScan source verification.")
            if report.get("image_url"):
                st.write("imageUrl() selector result:", report["image_url"])
            if report.get("metadata_uri"):
                st.write("metadata() selector result:", report["metadata_uri"])
            if report.get("context"):
                st.write("context() selector result:", report["context"])
        elif report.get("source_getters_status"):
            st.warning("Project-specific source getters unavailable: " + report["source_getters_status"])
        if report.get("pool_liquidity_raw") is not None:
            st.write("Pool active liquidity (raw onchain units):", report["pool_liquidity_raw"])
        if report.get("pool_current_tick") is not None:
            st.write("Pool current tick:", report["pool_current_tick"])
            st.write("Pool sqrtPriceX96:", report.get("pool_sqrt_price_x96"))
            st.write("Pool unlocked:", report.get("pool_unlocked"))
        if report.get("pool_hydra_balance_raw") is not None:
            st.write("Pool HYDRA token balance (raw):", report["pool_hydra_balance_raw"])
            st.write("Pool quote asset:", report.get("pool_quote_token"))
            st.write("Pool quote asset balance (raw):", report.get("pool_quote_balance_raw"))
        market = report.get("market_data")
        if market:
            st.subheader("Public market data • DEX Screener")
            st.write("DEX:", market["dex_id"])
            st.write("Pair assets:", market["base_symbol"], "/", market["quote_symbol"])
            st.write("Reported reserves:", market.get("base_reserve"), market["base_symbol"],
                     "and", market.get("quote_reserve"), market["quote_symbol"])
            st.metric("Reported pool liquidity (USD)", market.get("liquidity_usd_reported")
                      if market.get("liquidity_usd_reported") is not None else "Unavailable")
            st.metric("Reported 24h volume (USD)", market.get("volume_24h_usd_reported")
                      if market.get("volume_24h_usd_reported") is not None else "Unavailable")
            st.write("Reported 24h buys / sells:",
                     market.get("buys_24h_reported"), "/", market.get("sells_24h_reported"))
            st.caption("DEX Screener figures are third-party market data, not independently verified accounting. "
                       "The displayed USD liquidity figure is not the same as quote-asset exit depth. "
                       "Inspect the paired-asset reserve and actual trade impact separately.")
        elif report.get("market_data_status"):
            st.warning(report["market_data_status"])
        st.write("Recovered source match:", "NOT YET ESTABLISHED — corrected immutable-aware comparison pending")
        st.write("BaseScan source verification:", "NOT VERIFIED")
        st.write("Inspection timestamp:", report["checked_at"])
        st.link_button("Open HYDRA contract on BaseScan", report["explorer_url"])
        st.link_button("Open reported pool on BaseScan", report["pool_explorer_url"])
        if report["status"] == "READS_OK":
            st.success("Read-only contract and pool identity checks returned expected data. This is not an audit or proof of safe liquidity.")
        else:
            st.warning("Review required. Do not promote this pool as verified or trade-ready.")
        st.caption("This inspector reads chain ID, bytecode presence, ERC-20 metadata/supply, project-specific admin and metadata getters, "
                   "pool token balances, Uniswap V3 slot0 and active liquidity. It does not prove deployed bytecode matches the recovered source, "
                   "verify source on BaseScan, establish LP NFT ownership/range/lockups, calculate executable sell depth, or execute a buy/sell.")
    except base_token.ChainReadError as exc:
        st.error(f"HYDRA Base inspection unavailable: {exc}")
        st.caption("Unavailable data is not treated as zero or as proof of non-deployment.")

with pages[4]:
    st.subheader("ExpertBoard • governed agent registry")
    for agent in EXPERT_BOARD:
        with st.expander(agent.name):
            st.write(agent.responsibility)
            st.caption("Permitted research/control actions: " + ", ".join(agent.permitted_actions))
            st.caption("Human approval required: " + ("Yes" if agent.requires_human_approval else "No"))
    st.info("Agents can research, forecast, reconcile, review, and create approval-bound intents. "
            "They cannot independently sign or broadcast transactions.")

with pages[5]:
    st.subheader("BootyVerse internal ledger")
    st.caption("Internal credits are accounting units. They are not cash, deposits, or automatically the same as the on-chain token.")
    if entries:
        st.dataframe(entries, use_container_width=True, hide_index=True)
    else:
        st.info("No ledger activity yet. No sample transactions have been fabricated.")

with pages[6]:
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
