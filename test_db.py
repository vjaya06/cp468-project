import db

db.init_db()

game_id = db.start_game(3, "standard", "ai_vs_ai", "minimax", "random")
db.log_move(game_id, 1, "X", "minimax", 4, {"nodes": 549945, "time_ms": 812.4, "pruned": 0, "depth": 9})
db.log_move(game_id, 2, "O", "random", 0, {"nodes": 0, "time_ms": 0.1, "pruned": 0, "depth": 0})
db.log_move(game_id, 3, "X", "minimax", 2, {"nodes": 7331, "time_ms": 14.2, "pruned": 0, "depth": 7})
db.log_move(game_id, 4, "O", "random", 8, {})
db.log_move(game_id, 5, "X", "minimax", 6, {"nodes": 197, "time_ms": 0.6, "pruned": 0, "depth": 5})
db.end_game(game_id, "X", 5)

game_id = db.start_game(5, "standard", "ai_vs_ai", "alphabeta", "llm")
db.log_move(game_id, 1, "X", "alphabeta", 0, {"nodes": 18432, "time_ms": 95.7, "pruned": 12650, "depth": 4})
db.log_move(game_id, 2, "O", "llm", 12, {"nodes": 0, "time_ms": 1840.2, "pruned": 0, "depth": 0})
db.log_move(game_id, 3, "X", "alphabeta", 1, {"nodes": 9874, "time_ms": 51.3, "pruned": 7012, "depth": 4})
db.log_move(game_id, 4, "O", "llm", 6, {"nodes": 0, "time_ms": 1622.8, "pruned": 0, "depth": 0})
db.log_move(game_id, 5, "X", "alphabeta", 2, {"nodes": 4105, "time_ms": 22.9, "pruned": 3388, "depth": 4})
db.log_move(game_id, 6, "O", "llm", 18, {"nodes": 0, "time_ms": 2015.5, "pruned": 0, "depth": 0})
db.log_move(game_id, 7, "X", "alphabeta", 3, {"nodes": 1290, "time_ms": 7.4, "pruned": 1021, "depth": 4})
db.end_game(game_id, "X", 7)
