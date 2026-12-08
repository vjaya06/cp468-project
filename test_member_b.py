import unittest
from member_b.models import GameState
from member_b.agent_interface import SearchAgentAdapter
from member_b.gemini_agent import GeminiAgent
from member_b.game_ui import RandomAgent, play_game


class TestGameAndAgents(unittest.TestCase):
    def test_initial_legal_moves(self):
        self.assertEqual(GameState.new().legal_moves(), list(range(9)))
        self.assertEqual(len(GameState.new(5).legal_moves()), 25)

    def test_reject_illegal(self):
        state = GameState.new().apply_move(0)
        with self.assertRaises(ValueError):
            state.apply_move(0)

    def test_win_detected(self):
        state = GameState.new()
        for move in (0, 3, 1, 4, 2):
            state = state.apply_move(move)
        self.assertEqual(state.winner(), "X")
        self.assertEqual(state.legal_moves(), [])

    def test_prompt_contains_board_and_legal(self):
        prompt = GeminiAgent.build_prompt(GameState.new().apply_move(0))
        self.assertIn("Legal moves", prompt)
        self.assertIn("zero-based", prompt)
        self.assertNotIn("[0, 1, 2, 3, 4, 5, 6, 7, 8]", prompt)

    def test_valid_llm_json(self):
        agent = GeminiAgent(generate=lambda prompt: '{"move": 4}')
        result = agent.choose_move(GameState.new())
        self.assertEqual(result.move, 4)
        self.assertFalse(result.used_fallback)

    def test_invalid_llm_move_falls_back(self):
        state = GameState.new().apply_move(0)
        agent = GeminiAgent(generate=lambda prompt: '{"move": 0}')
        result = agent.choose_move(state)
        self.assertEqual(result.move, 1)
        self.assertTrue(result.used_fallback)

    def test_bad_json_falls_back(self):
        result = GeminiAgent(generate=lambda prompt: "I play 99").choose_move(GameState.new())
        self.assertEqual(result.move, 0)
        self.assertTrue(result.used_fallback)

    def test_api_failure_falls_back(self):
        def fail(_):
            raise RuntimeError("offline")
        result = GeminiAgent(generate=fail).choose_move(GameState.new())
        self.assertEqual(result.move, 0)
        self.assertTrue(result.used_fallback)

    def test_boolean_or_floats_rejected(self):
        for raw in ('{"move": true}', '{"move": 2.5}'):
            with self.assertRaises(ValueError):
                GeminiAgent.parse_response(raw)

    def test_search_adapter_pruning(self):
        a = SearchAgentAdapter("Alpha-Beta", lambda state: (4, {"nodes_evaluated": 9, "pruned_branches": ["root/O/left"]}))
        d = a.choose_move(GameState.new())
        self.assertEqual(d.move, 4)
        self.assertEqual(d.nodes_evaluated, 9)
        self.assertEqual(d.pruned_branches, ["root/O/left"])

    def test_ai_vs_ai_and_logging(self):
        events = []
        state, history = play_game(RandomAgent(seed=1), RandomAgent(seed=2), on_move=events.append, print_fn=lambda *args: None)
        self.assertTrue(state.finished())
        self.assertGreaterEqual(len(history), 5)
        self.assertEqual(len(events), len(history))
        self.assertEqual(history[0]["player"], "X")

    def test_human_vs_ai(self):
        inputs = iter(["1", "2", "3", "4", "5", "6", "7", "8", "9"])
        state, history = play_game(None, RandomAgent(seed=2), read=lambda prompt: next(inputs), print_fn=lambda *args: None)
        self.assertTrue(state.finished())
        self.assertIn("Human", [h["agent"] for h in history])


if __name__ == "__main__":
    unittest.main()
