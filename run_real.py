import db
from logger_bridge import run_logged_game

for size in (3, 5):
    for variant in ("standard", "stochastic"):
        for ax, ao in (("minimax", "alphabeta"), ("alphabeta", "minimax")):
            for seed in range(5):
                run_logged_game(db, size, variant, ax, ao, depth=2, seed=seed)
print("done")