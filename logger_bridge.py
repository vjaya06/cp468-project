"""Optional bridge for the team's db.py. No database dependency in search."""
from game import Game
from search import choose_move

def play_logged_turn(db, game, game_id, move_no, agent, depth=None):
    player = game.current_player()  # capture before the turn changes
    result = choose_move(game, agent, depth)
    if result.move is None:
        raise ValueError('Cannot play a finished game')
    actual = game.play(result.move)
    db.log_move(game_id, move_no, player, agent, actual, result.stats())
    return actual, result

def run_logged_game(db, board_size=3, variant='standard', agent_x='minimax',
                    agent_o='alphabeta', depth=2, seed=42):
    game = Game(board_size, variant, seed)
    db.init_db()
    game_id = db.start_game(board_size, variant, 'ai_vs_ai', agent_x, agent_o)
    move_no = 0
    while not game.is_over():
        agent = agent_x if game.current_player() == 'X' else agent_o
        move_no += 1
        play_logged_turn(db, game, game_id, move_no, agent, depth)
    db.end_game(game_id, game.winner(), move_no)
    return game_id

if __name__ == '__main__':
    import db
    print('Logged game:', run_logged_game(db))
