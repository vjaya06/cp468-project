import random
import db
from stub_game import Game
from agents import AGENTS

def play_game( board_size, variant, agent_x, agent_o ):

    game = Game( board_size, variant )
    game_id = db.start_game( board_size, variant, "ai_vs_ai", agent_x, agent_o )
    move_no = 0

    while not game.is_over() :

        player = game.current_player()
        name = agent_x if player == "X" else agent_o

        agent = AGENTS[name]
        cell , stats = agent(game)

        actual = game.play(cell)
        move_no += 1

        db.log_move(game_id, move_no, player, name, actual, stats)

    winner = game.winner()
    total_moves = move_no

    db.end_game(game_id, winner, total_moves)

    return winner


def run_experiment( matchups , sizes, variants, repeats, seed= 2006 ):

    game_count = 0

    for i in range( repeats ):

        for variant in variants :

            for board_size in sizes:

                for ( agent_x , agent_o ) in matchups :

                    game_count += 1
                    random.seed(seed + game_count)
                    winner = play_game( board_size , variant , agent_x, agent_o )
                    print(f" game: {game_count} [ {agent_x} vs. {agent_o} | {board_size}x{board_size} | {variant} ] <- ({winner})")


if __name__ == "__main__":
    db.init_db()
    run_experiment([("random", "random")], [3, 5], ["standard", "stochastic"], repeats=10)