from hydra.agents import EXPERT_BOARD


def test_expert_board_roles_are_approval_gated():
    assert len(EXPERT_BOARD) >= 10
    assert all(agent.requires_human_approval for agent in EXPERT_BOARD)


def test_expert_board_has_no_simulation_or_dry_run_actions():
    forbidden = {"simulate", "simulation", "dry_run", "dry-run"}
    actions = {action.lower() for agent in EXPERT_BOARD for action in agent.permitted_actions}
    assert actions.isdisjoint(forbidden)


def test_forecasting_and_audit_roles_are_registered():
    names = {agent.name for agent in EXPERT_BOARD}
    assert "ForecastingAgent" in names
    assert "AuditorAgent" in names
    assert "BootyVerseSettlementAgent" in names
