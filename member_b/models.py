"""Demonstration game adapter. Replace with Member A's engine for final integration.

The supplied class is a working tic-tac-toe-like environment with NxN grid.
For size 3, connect 3; for size 5, connect 4 (configurable).
This is NOT Member A's search implementation or stochastic variant.
"""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class GameState:
    board: tuple[str, ...]
    size: int = 3
    turn: str = "X"
    win_length: int = 3

    @classmethod
    def new(cls, size: int = 3, win_length: Optional[int] = None) -> "GameState":
        if size not in (3, 5):
            raise ValueError("Supported demo sizes: 3 and 5")
        k = win_length if win_length is not None else (3 if size == 3 else 4)
        if not 2 <= k <= size:
            raise ValueError("Invalid win length")
        return cls(tuple("." for _ in range(size * size)), size, "X", k)

    def winner(self) -> Optional[str]:
        n, k = self.size, self.win_length
        for r in range(n):
            for c in range(n):
                player = self.board[r * n + c]
                if player == ".":
                    continue
                for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                    rr, cc = r + (k - 1) * dr, c + (k - 1) * dc
                    if 0 <= rr < n and 0 <= cc < n:
                        if all(self.board[(r + j * dr) * n + c + j * dc] == player for j in range(k)):
                            return player
        return None

    def legal_moves(self) -> list[int]:
        if self.winner() or "." not in self.board:
            return []
        return [i for i, mark in enumerate(self.board) if mark == "."]

    def finished(self) -> bool:
        return self.winner() is not None or not self.legal_moves()

    def apply_move(self, move: int) -> "GameState":
        if not isinstance(move, int) or isinstance(move, bool) or move not in self.legal_moves():
            raise ValueError(f"Illegal move: {move}")
        new_board = list(self.board)
        new_board[move] = self.turn
        return GameState(tuple(new_board), self.size, "O" if self.turn == "X" else "X", self.win_length)

    def render(self) -> str:
        rows = []
        for r in range(self.size):
            cells = []
            for c in range(self.size):
                i = r * self.size + c
                cells.append(f"{i+1:>2}" if self.board[i] == "." else f" {self.board[i]}")
            rows.append(" | ".join(cells))
        return ("\n" + "-" * (self.size * 5 - 3) + "\n").join(rows)
