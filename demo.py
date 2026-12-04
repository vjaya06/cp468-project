from game import GameState
from search import choose_move

if __name__ == '__main__':
    for size in (3,5):
        state=GameState(size)
        for algorithm in ('minimax','alphabeta','expectiminimax'):
            result=choose_move(state,algorithm,depth=2)
            print(size,algorithm,'move:',result.move,'value:',round(result.value,3),'nodes:',result.nodes,'chance nodes:',result.chance_nodes,'ms:',round(result.runtime_ms,3))
