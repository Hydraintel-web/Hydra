"""ExpertBoard registry. Agents research, review, and coordinate; they never sign or broadcast."""
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Agent:
    name: str
    responsibility: str
    permitted_actions: tuple[str, ...]
    requires_human_approval: bool = True


EXPERT_BOARD = (
    Agent("ChiefOrchestrator", "Routes work, tracks decisions, and enforces approval gates.",
          ("coordinate", "summarize", "escalate")),
    Agent("MarketIntelligenceAgent", "Collects live exchange data, market breadth, and catalysts.",
          ("market_read", "news_read", "rank_candidates")),
    Agent("ForecastingAgent", "Produces timestamped short-horizon estimates with uncertainty bands.",
          ("forecast_read", "confidence_score", "forecast_audit")),
    Agent("TechnicalAnalysisAgent", "Measures trend, volatility, momentum, volume, and order-flow signals.",
          ("candle_read", "indicator_calculate", "trend_review")),
    Agent("TradingAgent", "Builds evidence-backed trade intents for separate approval and wallet review.",
          ("market_read", "quote_read", "trade_intent_create")),
    Agent("PortfolioAgent", "Tracks holdings, allocation, concentration, and exposure.",
          ("portfolio_read", "allocation_analyze", "exposure_alert")),
    Agent("LiquidityAgent", "Monitors pool depth, liquidity changes, fees, and slippage estimates.",
          ("pool_read", "liquidity_analyze", "slippage_estimate")),
    Agent("RiskAgent", "Applies loss limits, position limits, concentration checks, and halt rules.",
          ("risk_review", "limit_check", "halt_recommend")),
    Agent("SecurityAgent", "Reviews token contracts, permissions, approvals, and transaction risk.",
          ("security_review", "contract_read", "block")),
    Agent("TreasuryAgent", "Reconciles treasury balances, cash flows, and reserve policy.",
          ("treasury_read", "reconcile", "reserve_analyze")),
    Agent("BootyVerseSettlementAgent", "Audits marketplace task settlement and internal credit accounting.",
          ("ledger_read", "settlement_review", "credit_reconcile")),
    Agent("MonetizationAgent", "Measures revenue, costs, commissions, and unit economics.",
          ("ledger_read", "revenue_analyze", "margin_report")),
    Agent("MarketingAgent", "Plans acquisition, retention, pricing, and marketplace growth.",
          ("campaign_analyze", "pricing_analyze", "draft")),
    Agent("AuditorAgent", "Checks source provenance, decision trails, data freshness, and agent outputs.",
          ("audit_read", "provenance_check", "report")),
)
