"""ExpertBoard registry. Agents describe and review work; they do not execute trades."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Agent:
    name: str
    responsibility: str
    permitted_actions: tuple[str, ...]
    requires_human_approval: bool = True


EXPERT_BOARD = (
    Agent(
        "ChiefOrchestrator",
        "Routes work, tracks decisions, and enforces approval gates.",
        ("coordinate", "summarize"),
    ),
    Agent(
        "TradingAgent",
        "Researches markets and prepares trade simulations.",
        ("market_read", "quote", "simulate"),
    ),
    Agent(
        "PortfolioAgent",
        "Tracks holdings, allocation, and exposure.",
        ("portfolio_read", "analyze"),
    ),
    Agent(
        "LiquidityAgent",
        "Models liquidity positions, fees, and impermanent-loss scenarios.",
        ("market_read", "simulate"),
    ),
    Agent(
        "AutomationAgent",
        "Plans recurring workflows such as DCA without broadcasting transactions.",
        ("plan", "schedule_preview"),
    ),
    Agent(
        "SecurityAgent",
        "Reviews contract, wallet, and transaction risk.",
        ("security_review", "block"),
    ),
    Agent(
        "MonetizationAgent",
        "Measures product revenue, costs, commissions, and unit economics.",
        ("ledger_read", "analyze"),
    ),
    Agent(
        "MarketingAgent",
        "Plans acquisition, retention, and marketplace growth.",
        ("analyze", "draft"),
    ),
)
