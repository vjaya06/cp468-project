import sqlite3
DB_PATH = "games.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():

    conn = get_connection()
    cursor = conn.cursor()

    empty_games = """
    CREATE TABLE IF NOT EXISTS games(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    board_size INTEGER,
    variant TEXT,
    mode TEXT,
    agent_x TEXT,
    agent_o TEXT,
    winner TEXT,
    total_moves INTEGER);
    """

    empty_moves = """
    CREATE TABLE IF NOT EXISTS moves(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id INTEGER,
    move_no INTEGER,
    player TEXT,
    agent TEXT,
    cell INTEGER,
    nodes INTEGER,
    pruned INTEGER,
    depth INTEGER,
    time_ms REAL,
    FOREIGN KEY (game_id) REFERENCES games(id));
    """
    cursor.execute(empty_games)
    cursor.execute(empty_moves)

    conn.commit()
    conn.close()


def start_game(board_size, variant, mode, agent_x, agent_o):

    conn = get_connection()
    cursor = conn.cursor()

    insert = """ 
    INSERT INTO games (board_size, variant, mode, agent_x, agent_o)
    VALUES( ? , ? , ? , ? , ?);"""

    cursor.execute( insert , (board_size, variant, mode, agent_x, agent_o))

    game_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return game_id


def log_move(game_id, move_no, player, agent, cell, stats):

    conn = get_connection()
    cursor = conn.cursor()

    insert = """
    INSERT INTO moves (game_id, move_no, player, agent, cell, nodes, pruned, depth, time_ms)
    VALUES( ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """

    to_insert = ( 

        game_id, 
        move_no, player, 
        agent, cell , 
        stats.get("nodes", 0), 
        stats.get("pruned", 0), 
        stats.get("depth", 0), 
        stats.get("time_ms", 0)
        
        )

    cursor.execute( insert , to_insert )

    conn.commit()
    conn.close()


def end_game(game_id, winner, total_moves):

    conn = get_connection()
    cursor = conn.cursor()

    update = """

    UPDATE games
    SET winner = ? , total_moves = ?
    WHERE id = ?


    """

    cursor.execute( update , (winner, total_moves, game_id))

    conn.commit()
    conn.close()


