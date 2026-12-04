import unittest
import sqlite3
from game import Game
from search import choose_move
from logger_bridge import run_logged_game, play_logged_turn

class TestDB:
    def __init__(self): self.conn = sqlite3.connect(':memory:')
    def init_db(self):
        self.conn.executescript('CREATE TABLE games(id INTEGER PRIMARY KEY, winner TEXT, total_moves INTEGER); CREATE TABLE moves(game_id INTEGER, move_no INTEGER, player TEXT, agent TEXT, cell INTEGER, nodes INTEGER, pruned INTEGER, depth INTEGER, time_ms REAL);')
    def start_game(self,*args): return self.conn.execute('INSERT INTO games DEFAULT VALUES').lastrowid
    def log_move(self,g,n,p,a,c,s): self.conn.execute('INSERT INTO moves VALUES(?,?,?,?,?,?,?,?,?)',(g,n,p,a,c,s['nodes'],s['pruned'],s['depth'],s['time_ms']))
    def end_game(self,g,w,n): self.conn.execute('UPDATE games SET winner=?,total_moves=? WHERE id=?',(w,n,g))

class IntegrationTests(unittest.TestCase):
    def test_interface(self):
        g=Game(); self.assertEqual(g.current_player(),'X'); self.assertEqual(g.legal_moves(),list(range(9)))
        self.assertEqual(g.play(4),4); self.assertEqual(g.board[4],'X'); self.assertEqual(g.current_player(),'O')
        for cell in [0,3,1,5]: g.play(cell)
        self.assertTrue(g.is_over()); self.assertEqual(g.winner(),'X')
    def test_draw(self):
        g=Game()
        for c in [0,1,2,4,3,5,7,6,8]: g.play(c)
        self.assertTrue(g.is_over()); self.assertEqual(g.winner(),'draw')
    def test_chance(self):
        g=Game(5,'chance',seed=3,slip=1); actual=g.play(0)
        self.assertNotEqual(actual,0); self.assertEqual(g.board[actual],'X')
    def test_stats(self):
        g=Game(); r=choose_move(g,'alphabeta',2)
        self.assertEqual(set(r.stats()),{'nodes','pruned','depth','time_ms'}); self.assertIsInstance(r.stats()['pruned'],int)
        self.assertEqual(g.current_player(),'X')
    def test_logger(self):
        db=TestDB(); gid=run_logged_game(db)
        winner,n=db.conn.execute('SELECT winner,total_moves FROM games WHERE id=?',(gid,)).fetchone()
        rows=db.conn.execute('SELECT move_no,player,cell,nodes FROM moves ORDER BY move_no').fetchall()
        self.assertIn(winner,('X','O','draw')); self.assertEqual(len(rows),n)
        self.assertEqual(len({r[2] for r in rows}),n); self.assertEqual(rows[0][1],'X'); self.assertTrue(all(r[3]>0 for r in rows)); db.conn.close()
if __name__=='__main__': unittest.main()
