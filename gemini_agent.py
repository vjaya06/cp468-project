"""Gemini move chooser: prompt -> parse -> validate -> safe fallback.

Requires: pip install google-genai; set GEMINI_API_KEY in environment.
Live Gemini calls are optional; local tests inject a fake generate() function.
"""
import json
import os
import re
from typing import Callable, Optional
from .models import GameState
from .agent_interface import AgentDecision, deterministic_fallback, ensure_legal


class GeminiAgent:
    def __init__(self, model: Optional[str] = None, generate: Optional[Callable[[str], str]] = None):
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self._generate = generate
        self.name = "Gemini"

    @staticmethod
    def build_prompt(state: GameState) -> str:
        legal = state.legal_moves()
        return (
            "You are playing a turn-based grid game. Reply with ONLY a JSON object "
            "of the form {\"move\": INTEGER}. Use a zero-based flat board index. "
            "Choose ONLY from the permitted indexes. Do not include explanations.\n"
            f"Board size: {state.size}x{state.size}; connect-to-win: {state.win_length}\n"
            f"Player to move: {state.turn}\n"
            f"Board rows: {json.dumps([list(state.board[r*state.size:(r+1)*state.size]) for r in range(state.size)])}\n"
            f"Legal moves (zero-based): {json.dumps(legal)}\n"
            "X and O are player marks; . is empty. Prioritize immediate wins and blocking losses."
        )

    @staticmethod
    def parse_response(raw: str) -> int:
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError("Empty Gemini response")
        text = raw.strip()
        # Allow accidental Markdown fencing; NEVER accept miscellaneous prose/numbers.
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE).strip()
        obj = json.loads(text)
        if not isinstance(obj, dict) or set(obj.keys()) != {"move"}:
            raise ValueError("Expected a JSON object with a single 'move' field")
        if isinstance(obj["move"], bool) or type(obj["move"]) is not int:
            raise ValueError("Move must be an integer")
        return obj["move"]

    def _live_generate(self, prompt: str) -> str:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise RuntimeError("Install the Google Gen AI SDK: pip install google-genai") from exc
        client = genai.Client(api_key=key)
        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0),
        )
        return response.text or ""

    def choose_move(self, state: GameState) -> AgentDecision:
        if not state.legal_moves():
            raise ValueError("Cannot request a move for a finished game")
        try:
            raw = (self._generate or self._live_generate)(self.build_prompt(state))
            candidate = self.parse_response(raw)
            ensure_legal(state, candidate)
            return AgentDecision(candidate, self.name)
        except Exception as exc:
            # In real deployment, record this event without exposing secrets.
            return AgentDecision(deterministic_fallback(state), self.name, True, f"Fallback: {type(exc).__name__}: {str(exc)[:120]}")
