"""Unit tests for LangGraph conditional routing logic."""

from __future__ import annotations

from app.workflow.routing import route_after_retrieval, route_after_review
from app.workflow.state import ScholarDeskWorkflowState


def test_route_after_retrieval_sufficient_evidence() -> None:
    state: ScholarDeskWorkflowState = {"evidence_sufficient": True}
    assert route_after_retrieval(state) == "content_analysis"


def test_route_after_retrieval_insufficient_evidence() -> None:
    state: ScholarDeskWorkflowState = {"evidence_sufficient": False}
    assert route_after_retrieval(state) == "escalation"


def test_route_after_review_approved() -> None:
    state: ScholarDeskWorkflowState = {
        "reviewer_verdict": "APPROVED",
        "revision_count": 0,
        "maximum_revisions": 2,
    }
    assert route_after_review(state) == "human_approval"


def test_route_after_review_needs_revision_under_limit() -> None:
    state: ScholarDeskWorkflowState = {
        "reviewer_verdict": "NEEDS_REVISION",
        "revision_count": 0,
        "maximum_revisions": 2,
    }
    assert route_after_review(state) == "revision"


def test_route_after_review_needs_revision_at_limit() -> None:
    state: ScholarDeskWorkflowState = {
        "reviewer_verdict": "NEEDS_REVISION",
        "revision_count": 2,
        "maximum_revisions": 2,
    }
    assert route_after_review(state) == "escalation"


def test_route_after_review_escalate_verdict() -> None:
    state: ScholarDeskWorkflowState = {
        "reviewer_verdict": "ESCALATE",
        "revision_count": 0,
        "maximum_revisions": 2,
    }
    assert route_after_review(state) == "escalation"


def test_route_after_review_conflict_detected() -> None:
    state: ScholarDeskWorkflowState = {
        "reviewer_verdict": "APPROVED",
        "conflict_detected": True,
        "revision_count": 0,
        "maximum_revisions": 2,
    }
    assert route_after_review(state) == "escalation"
