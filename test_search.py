import unittest
from random import Random
from game import GameState
from search import minimax, alpha_beta, expectiminimax, utility

class Tests(unittest.TestCase):
    def test_state(self):
        s=GameState(); t=s.play(0)
        self.assertEqual(s.board[0],'.'); self.assertEqual(t.turn,'O')
        with self.assertRaises(ValueError): t.play(0)
    def test_win(self):
        for size in (3,5):
            s=GameState(size,('X',)*size+('.',)*(size*size-size),'O')
            self.assertEqual(s.winner(),'X'); self.assertFalse(s.legal_moves()); self.assertEqual(utility(s,'O'),-10000)
    def test_draw(self):
        s=GameState(3,tuple('XOXXOOOXX'),'O'); self.assertTrue(s.terminal()); self.assertEqual(utility(s,'X'),0)
    def test_tactics(self):
        s=GameState(3,tuple('XX.OO....'),'X')
        for f in (minimax,alpha_beta): self.assertEqual(f(s).move,2)
    def test_agreement(self):
        for s in (GameState(3,tuple('X...O....'),'X'),GameState(5)):
            a,b=minimax(s,3),alpha_beta(s,3)
            self.assertEqual((a.move,a.value),(b.move,b.value)); self.assertLessEqual(b.nodes,a.nodes)
    def test_chance(self):
        s=GameState(3,tuple('XX.OO....'),'X'); outcomes=s.outcomes(2,.2)
        self.assertAlmostEqual(sum(p for p,_,_ in outcomes),1); self.assertAlmostEqual(outcomes[0][0],.8)
        self.assertEqual(s.sample(2,Random(1),0)[0],2)
        a,b=minimax(s,2),expectiminimax(s,2,0)
        self.assertEqual((a.move,a.value),(b.move,b.value))
        self.assertGreater(expectiminimax(s,2,.2).chance_nodes,0)
    def test_expected_value(self):
        s=GameState(3,tuple('XX.OO....'),'X')
        from search import heuristic
        expected=max(sum(p*(utility(t,'X') if t.terminal() else heuristic(t,'X')) for p,_,t in s.outcomes(m,.2)) for m in s.legal_moves())
        self.assertAlmostEqual(expectiminimax(s,1,.2).value,expected)
if __name__=='__main__': unittest.main()
