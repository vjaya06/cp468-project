CP468 Project 1 — Member A
AI-assisted implementation. Python 3.10+; no external dependencies.
Run: python -m unittest -v test_search test_integration
Demo: python demo.py

PUBLIC INTERFACE FOR MEMBERS B AND C
from game import Game
from search import choose_move
G = Game(board_size=3, variant='standard', seed=42)
player = G.current_player()
result = choose_move(G, 'alphabeta', depth=3)
actual = G.play(result.move)
stats = result.stats()
# db.log_move(game_id, move_no, player, 'alphabeta', actual, stats)

Game.current_player(): X or O; legal_moves(): list of integer cells;
play(cell): mutates game and returns actual cell; winner(): X/O/draw/None;
is_over(): boolean. Board is a flat read-only tuple, '.' for empty.
Cells are zero-based row-major. Full row, column or main diagonal wins.
Variants: standard (no slip), chance or stochastic (default 20% slip,
uniform among other legal cells). Seed controls actual moves.
GameState remains immutable for internal search and legacy code.

Agent names: minimax, alphabeta, expectiminimax.
Result fields: move, value, nodes, chance_nodes, pruned, runtime_ms, depth.
result.stats() returns exactly nodes, pruned, depth, time_ms as numbers.
Nodes counts state visits including root and cutoff leaves; chance_nodes is
separate. Pruned is the number of skipped immediate child branches, not an
estimate of every descendant. Result.pruned retains (path, skipped_moves)
records for UI highlighting. Depth is configured search limit.
Default depth: full remaining 3x3 tree or 3 for 5x5 deterministic search;
expectiminimax with nonzero slip defaults to 2. Minimax and alpha-beta assume
intended moves succeed; expectiminimax uses the Game slip probability.

LOGGER INTEGRATION
Place team's db.py next to these files. Run python logger_bridge.py to log
one real search-vs-search game, or call run_logged_game(db, ...).
The bridge does not implement Gemini, human or random agents; Member B owns
these. Capture the player before play(), and log the actual returned cell.
Confirm 'draw' convention with database teammate. The supplied pasted db.py
ends inside end_game; ask teammate to confirm their complete implementation
updates winner and total_moves. Do not use their example hard-coded rows as
experimental evidence. test_integration uses an in-memory SQLite test double
with the same function signatures and move fields; full teammate db.py not tested.
The original design PDF describes the internal immutable state; this README
supersedes its public API details. The game trees remain illustrative.
