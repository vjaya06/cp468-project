"""Agreed candidate agent contract for Member A + Member B integration."""
from dataclasses import dataclass, field
from typing import Protocol
from .models import GameState


@dataclass
class AgentDecision:
    move: int
    agent_name: str
    used_fallback: bool = False
    reason: str = ""
    nodes_evaluated: int = 0
    pruned_branches: list[str] = field(default_factory=list)


class Agent(Protocol):
    def choose_move(self, state: GameState) -> AgentDecision: ...


def ensure_legal(state: GameState, candidate: int) -> int:
    """Reject any move outside the legal set; do not silently coerce."""
    if isinstance(candidate, bool) or not isinstance(candidate, int):
        raise ValueError("Move must be an integer")
    if candidate not in state.legal_moves():
        raise ValueError(f"Move {candidate} is not legal")
    return candidate


def deterministic_fallback(state: GameState) -> int:
    """Safe, predictable fallback for failed model/API responses (not intelligent)."""
    legal = state.legal_moves()
    if not legal:
        raise ValueError("No legal moves available")
    return legal[0]


class SearchAgentAdapter:
    """Wrap a Member A function that returns a move OR (move, stats).

    A's search_fn(state) -> int | (int, {'nodes_evaluated':..., 'pruned_branches':[...]})
    The exact board mapping must be agreed with Member A.
    """
    def __init__(self, name: str, search_fn):
        self.name = name
        self.search_fn = search_fn

    def choose_move(self, state: GameState) -> AgentDecision:
        result = self.search_fn(state)
        move, stats = (result if isinstance(result, tuple) and len(result) == 2 else (result, {}))
        ensure_legal(state, move)
        stats = stats or {}
        return AgentDecision(move, self.name, False, "", int(stats.get("nodes_evaluated", 0)), list(stats.get("pruned_branches", [])))
