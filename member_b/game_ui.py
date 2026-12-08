"""Text UI, turn orchestration, and callbacks for Member C's logging hooks."""
import random
from typing import Callable, Optional
from .agent_interface import AgentDecision
from .models import GameState


class RandomAgent:
    def __init__(self, name="Random AI", seed=42):
        self.name = name
        self.rng = random.Random(seed)

    def choose_move(self, state: GameState) -> AgentDecision:
        legal = state.legal_moves()
        if not legal:
            raise ValueError("No legal move")
        return AgentDecision(self.rng.choice(legal), self.name)


def get_human_move(state: GameState, read: Callable[[str], str] = input) -> int:
    while True:
        raw = read(f"Player {state.turn}, choose a cell (1–{state.size**2}): ")
        try:
            move = int(raw) - 1
            if move in state.legal_moves():
                return move
        except (ValueError, TypeError):
            pass
        print("Invalid move. Pick an empty numbered cell.")


def play_game(
    x_agent=None, o_agent=None, size=3, win_length=None,
    read: Callable[[str], str] = input,
    print_fn: Callable[..., None] = print,
    on_move: Optional[Callable[[dict], None]] = None,
    initial_state: Optional[GameState] = None,
    show_pruning=True,
) -> tuple[GameState, list[dict]]:
    """None means human. Others implement choose_move(state) -> AgentDecision.

    on_move(event): compatible with Member C's logger. Called after every move.
    """
    state = initial_state or GameState.new(size, win_length)
    history = []
    while not state.finished():
        print_fn("\n" + state.render())
        agent = x_agent if state.turn == "X" else o_agent
        if agent is None:
            move = get_human_move(state, read)
            decision = AgentDecision(move, "Human")
        else:
            decision = agent.choose_move(state)
            if decision.move not in state.legal_moves():
                raise ValueError(f"Agent {decision.agent_name} returned illegal move {decision.move}")
        event = {
            "ply": len(history) + 1, "player": state.turn, "agent": decision.agent_name,
            "move": decision.move, "row": decision.move // state.size,
            "col": decision.move % state.size,
            "used_fallback": decision.used_fallback, "reason": decision.reason,
            "nodes_evaluated": decision.nodes_evaluated,
            "pruned_branches": list(decision.pruned_branches),
        }
        history.append(event)
        if on_move is not None:
            on_move(event)
        print_fn(f"{decision.agent_name} ({state.turn}) plays cell {decision.move + 1}")
        if decision.used_fallback:
            print_fn(f"  {decision.reason}")
        if show_pruning and decision.pruned_branches:
            print_fn(f"  Alpha-Beta pruned {len(decision.pruned_branches)} branch(es):")
            for branch in decision.pruned_branches[:12]:
                print_fn(f"    ✂ {branch}")
            if len(decision.pruned_branches) > 12:
                print_fn(f"    ... and {len(decision.pruned_branches) - 12} more")
        state = state.apply_move(decision.move)
    print_fn("\n" + state.render())
    print_fn(f"Winner: {state.winner()}" if state.winner() else "Draw")
    return state, history
