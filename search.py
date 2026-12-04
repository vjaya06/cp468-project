"""Search policies with common instrumentation for Members B/C."""
from dataclasses import dataclass
from time import perf_counter
from game import Game, winning_lines

@dataclass(frozen=True)
class SearchResult:
    move: "int | None"
    value: float
    nodes: int
    chance_nodes: int
    pruned: tuple
    runtime_ms: float
    depth: int

    def stats(self):
        """Exact numeric keys required by db.log_move."""
        return {"nodes": self.nodes, "pruned": sum(len(moves) for _, moves in self.pruned),
                "depth": self.depth, "time_ms": self.runtime_ms}

WIN=10000

def utility(state, player):
    winner=state.winner()
    if winner: return WIN if winner==player else -WIN
    if state.terminal(): return 0
    raise ValueError('Utility requires terminal state')

def heuristic(state, player):
    other='O' if player=='X' else 'X'
    score=0
    for line in winning_lines(state.size):
        cells=[state.board[i] for i in line]
        a,b=cells.count(player),cells.count(other)
        if a and not b: score+=3**a
        elif b and not a: score-=3**b
    return score

def choose_move(state, algorithm='alphabeta', depth=None, slip=None):
    if isinstance(state, Game):
        if slip is None: slip = state.slip
        state = state.state
    if slip is None: slip = 0.2
    if algorithm not in ('minimax','alphabeta','expectiminimax'): raise ValueError('Unknown algorithm')
    if not 0<=slip<=1: raise ValueError('Invalid slip')
    if depth is None: depth=(2 if algorithm=='expectiminimax' and slip>0 else (len(state.legal_moves()) if state.size==3 else 3))
    if depth<1 and not state.terminal(): raise ValueError('Depth must be positive')
    player=state.turn; nodes=chance_nodes=0; pruned=[]; start=perf_counter()
    def visit(s,d,alpha,beta,path):
        nonlocal nodes,chance_nodes
        nodes+=1
        if s.terminal(): return utility(s,player),None
        if d==0: return heuristic(s,player),None
        maximize=s.turn==player
        best=float('-inf') if maximize else float('inf'); selected=None
        moves=s.legal_moves()
        for index,m in enumerate(moves):
            if algorithm=='expectiminimax' and slip>0:
                chance_nodes+=1
                value=sum(p*visit(child,d-1,float('-inf'),float('inf'),path+(actual,))[0] for p,actual,child in s.outcomes(m,slip))
            else:
                value=visit(s.play(m),d-1,alpha,beta,path+(m,))[0]
            if selected is None or (value>best if maximize else value<best): best,selected=value,m
            if algorithm=='alphabeta':
                if maximize: alpha=max(alpha,best)
                else: beta=min(beta,best)
                if alpha>=beta:
                    if moves[index+1:]: pruned.append((path,moves[index+1:]))
                    break
        return best,selected
    value,move=visit(state,depth,float('-inf'),float('inf'),())
    return SearchResult(move,value,nodes,chance_nodes,tuple(pruned),(perf_counter()-start)*1000,depth)

def minimax(state, depth=None): return choose_move(state,'minimax',depth)
def alpha_beta(state, depth=None): return choose_move(state,'alphabeta',depth)
def expectiminimax(state, depth=None, slip=None): return choose_move(state,'expectiminimax',depth,slip)
