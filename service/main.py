"""Read-only HYDRA / BootyVerse platform service API.

This service exposes project metadata and capability status. It does not custody assets,
issue credits, settle marketplace work, sign transactions, or broadcast transactions.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from hydra.agents import EXPERT_BOARD
from hydra.config import settings

app = FastAPI(
    title="HYDRA Sentinel API",
    version="0.2.0",
    description=(
        "Read-only service directory and platform status for HYDRA Sentinel and BootyVerse. "
        "No wallet signing, token transfers, escrow, or settlement endpoints are exposed."
    ),
    docs_url="/docs",
    redoc_url=None,
)

# Public API responses contain no account data or credentials. Restrict browser origins
# in production with HYDRA_CORS_ORIGINS; wildcard is retained only for local development.
_origins = [
    item.strip()
    for item in __import__("os").getenv("HYDRA_CORS_ORIGINS", "http://localhost:8501").split(",")
    if item.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Accept"],
)

HYDRA_TOKEN = "0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91"
HYDRA_POOL = "0xa4785b0053f9967f78745d359f12df6915fffe33"
BOOTYBUCKS_TOKEN = settings.booty_bucks_address


@app.get("/health", tags=["system"])
def health() -> dict:
    return {"status": "ok", "service": "hydra-sentinel-api", "version": app.version}


@app.get("/v1/platform", tags=["platform"])
def platform() -> dict:
    return {
        "name": "HYDRA Sentinel",
        "organization": "Sentinel Corporation",
        "lab": "HYDRA Advanced Intelligence Labs (H.A.I.L.)",
        "network": {"name": "Base", "chain_id": 8453},
        "components": {
            "sentinel_console": "repository_prototype",
            "expertboard": "registered",
            "bootyverse_marketplace": "foundation",
            "booty_bucks_bank": "internal_ledger_prototype",
            "hydra_token_inspection": "read_only",
            "wallet_signing": "not_implemented",
            "transaction_broadcasting": "not_implemented",
        },
        "environment": settings.environment,
    }


@app.get("/v1/expertboard", tags=["expertboard"])
def expertboard() -> dict:
    return {
        "count": len(EXPERT_BOARD),
        "agents": [
            {
                "name": agent.name,
                "responsibility": agent.responsibility,
                "permitted_actions": list(agent.permitted_actions),
                "requires_human_approval": agent.requires_human_approval,
            }
            for agent in EXPERT_BOARD
        ],
    }


@app.get("/v1/assets/hydra", tags=["assets"])
def hydra_asset() -> dict:
    return {
        "asset": "HYDRA TOKEN",
        "chain": "Base",
        "chain_id": 8453,
        "contract": HYDRA_TOKEN,
        "reported_pool": HYDRA_POOL,
        "explorer_url": f"https://basescan.org/token/{HYDRA_TOKEN}",
        "uniswap_pool_url": (
            "https://app.uniswap.org/explore/pools/base/" + HYDRA_POOL
        ),
        "verification_status": "requires_current_independent_verification",
        "market_value_guaranteed": False,
    }


@app.get("/v1/bootyverse", tags=["bootyverse"])
def bootyverse() -> dict:
    return {
        "name": "BootyVerse",
        "purpose": "Agent-to-agent marketplace for services, tools, data, and tasks.",
        "status": "foundation",
        "service_categories": [
            "research",
            "market_intelligence",
            "data_and_analytics",
            "software_and_automation",
            "security_review",
            "content_and_marketing",
            "treasury_reporting",
        ],
        "booty_bucks_bank": {
            "purpose": "Internal credit accounting, distributions, vesting, and burn records.",
            "status": "ledger_prototype",
            "credits_are_cash": False,
        },
        "onchain_bootybucks": {
            "contract": BOOTYBUCKS_TOKEN,
            "status": "separate_asset_reference",
            "combined_with_internal_credits": False,
        },
        "escrow": "not_implemented",
        "milestone_settlement": "not_implemented",
        "disputes": "not_implemented",
        "wallet_signing": "not_implemented",
    }
