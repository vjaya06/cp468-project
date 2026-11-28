"""Temporary k-in-a-row game for testing the runner.
Member A's real game must keep these same method names."""
import random


class Game:
    def __init__(self, size=3, variant="standard", slip=0.1):
        self.size = size
        self.k = 3 if size == 3 else 4          # cells in a row needed to win
        self.variant = variant                  # "standard" or "stochastic"
        self.slip = slip                        # chance a move slips (stochastic only)
        self.board = [None] * (size * size)     # None = empty, else "X" / "O"
        self.player = "X"                       # X always moves first

    def current_player(self):
        return self.player

    def legal_moves(self):
        return [i for i, c in enumerate(self.board) if c is None]

    def play(self, cell):
        """Place the current player's mark. Returns the cell actually used."""
        if cell not in self.legal_moves():
            raise ValueError(f"Illegal move: {cell}")
        if self.variant == "stochastic" and random.random() < self.slip:
            cell = random.choice(self.legal_moves())   # the move slips
        self.board[cell] = self.player
        self.player = "O" if self.player == "X" else "X"
        return cell

    def winner(self):
        """'X' or 'O' if someone has k in a row, 'draw' if the board is full, else None."""
        n, k, b = self.size, self.k, self.board
        for r in range(n):
            for c in range(n):
                p = b[r * n + c]
                if p is None:
                    continue
                for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                    if all(0 <= r + i * dr < n and 0 <= c + i * dc < n
                           and b[(r + i * dr) * n + (c + i * dc)] == p for i in range(k)):
                        return p
        return "draw" if None not in b else None

    def is_over(self):
        return self.winner() is not None