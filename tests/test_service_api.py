from fastapi.testclient import TestClient

from service.main import app

client = TestClient(app)


def test_health_is_read_only_service_status():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_platform_does_not_claim_production_execution():
    payload = client.get("/v1/platform").json()
    assert payload["network"]["chain_id"] == 8453
    assert payload["components"]["wallet_signing"] == "not_implemented"
    assert payload["components"]["transaction_broadcasting"] == "not_implemented"


def test_hydra_asset_uses_existing_contract():
    payload = client.get("/v1/assets/hydra").json()
    assert payload["contract"].lower() == "0x315d11bfb5595f6b1bea50ff78d0ad6998263d91"
    assert payload["chain_id"] == 8453


def test_bootyverse_separates_internal_credits_from_token():
    payload = client.get("/v1/bootyverse").json()
    assert payload["booty_bucks_bank"]["credits_are_cash"] is False
    assert payload["onchain_bootybucks"]["combined_with_internal_credits"] is False
    assert payload["escrow"] == "not_implemented"
    assert payload["milestone_settlement"] == "not_implemented"


def test_expertboard_exposes_approval_gates():
    payload = client.get("/v1/expertboard").json()
    assert payload["count"] >= 10
    assert all(agent["requires_human_approval"] for agent in payload["agents"])
