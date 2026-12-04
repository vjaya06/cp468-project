"""CP468 Project 1 | Member A: immutable game environment."""
from dataclasses import dataclass
from functools import lru_cache
from random import Random

@lru_cache(None)
def winning_lines(size):
    # Full rows, columns, and the two main diagonals.
    return tuple(tuple(r*size+c for c in range(size)) for r in range(size)) + tuple(tuple(r*size+c for r in range(size)) for c in range(size)) + (tuple(i*size+i for i in range(size)), tuple(i*size+size-1-i for i in range(size)))

@dataclass(frozen=True)
class GameState:
    size: int = 3
    board: tuple = ()
    turn: str = 'X'
    def __post_init__(self):
        if self.size not in (3,5) or self.turn not in ('X','O'):
            raise ValueError('Use size 3 or 5 and turn X or O')
        if not self.board:
            object.__setattr__(self,'board',('.',)*(self.size**2))
        else:
            object.__setattr__(self,'board',tuple(self.board))
        if len(self.board)!=self.size**2 or any(x not in ('.','X','O') for x in self.board):
            raise ValueError('Invalid board')
    def winner(self):
        for line in winning_lines(self.size):
            first=self.board[line[0]]
            if first!='.' and all(self.board[i]==first for i in line):
                return first
        return None
    def terminal(self):
        return self.winner() is not None or '.' not in self.board
    def legal_moves(self):
        return () if self.terminal() else tuple(i for i,v in enumerate(self.board) if v=='.')
    def play(self, move):
        if move not in self.legal_moves():
            raise ValueError('Illegal move')
        board=list(self.board); board[move]=self.turn
        return GameState(self.size,tuple(board),'O' if self.turn=='X' else 'X')
    def outcomes(self, move, slip=0.2):
        """Intended move succeeds with 1-slip; otherwise uniform alternative."""
        if not 0<=slip<=1 or move not in self.legal_moves():
            raise ValueError('Invalid probability or move')
        others=[m for m in self.legal_moves() if m!=move]
        if not others or slip==0:
            return ((1.0,move,self.play(move)),)
        return tuple((p,m,self.play(m)) for p,m in [(1-slip,move)]+[(slip/len(others),m) for m in others] if p>0)
    def sample(self, move, rng, slip=0.2):
        outcomes=self.outcomes(move,slip)
        p=rng.random(); cumulative=0
        for probability,actual,state in outcomes:
            cumulative+=probability
            if p<cumulative: return actual,state
        return outcomes[-1][1:]
    def __str__(self):
        return '\n'.join(' '.join(self.board[i:i+self.size]) for i in range(0,len(self.board),self.size))

class Game:
    """Mutable public interface; search uses the immutable state snapshot."""
    def __init__(self, board_size=3, variant='standard', seed=None, slip=0.2):
        if variant not in ('standard', 'chance', 'stochastic'):
            raise ValueError('Unknown game variant')
        if not 0 <= slip <= 1:
            raise ValueError('Invalid slip probability')
        self._state = GameState(board_size)
        self.variant = variant
        self.slip = 0.0 if variant == 'standard' else slip
        self._rng = Random(seed)

    @property
    def state(self): return self._state
    @property
    def board(self): return self._state.board
    @property
    def board_size(self): return self._state.size
    @property
    def size(self): return self._state.size
    def current_player(self): return self._state.turn
    def legal_moves(self): return list(self._state.legal_moves())
    def play(self, cell):
        actual, self._state = self._state.sample(cell, self._rng, self.slip)
        return actual
    def winner(self):
        return self._state.winner() or ('draw' if self._state.terminal() else None)
    def is_over(self): return self._state.terminal()
    def __str__(self): return str(self._state)
