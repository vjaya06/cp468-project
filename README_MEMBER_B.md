# CP468 Project 1 — Member B: Agents and Interface

This package contains my Member B implementation for the group to review and integrate.
It is a standalone demonstration, **not** a replacement for the latest group game engine.

## Files
- `member_b/agent_interface.py`: common agent move/decision structure, legal-move validation, backup move, search adapter.
- `member_b/gemini_agent.py`: Gemini board prompt, JSON parsing, legal checks, and fallback if invalid/API error.
- `member_b/game_ui.py`: terminal UI, human/AI and AI/AI turns, board updates and per-move event callback.
- `member_b/models.py`: lightweight demo board needed to run these modules and tests. **Not the final team game.py**: its 5x5 win rule differs from Member A's version.
- `member_b/main.py`: command-line entry point for human/random/Gemini demo games.
- `member_b/__init__.py`: Python package marker.
- `tests/test_member_b.py`: 12 offline tests for the standalone Member B implementation.
- `requirements_member_b.txt`: `google-genai` is needed **only for live Gemini calls**; offline tests do not need it.

## Run offline from the folder containing `member_b/`

```bash
python -m unittest discover -s tests -p test_member_b.py -v
python -m member_b.main --size 3 --x random --o random
```

## Optional live Gemini (NOT yet verified)

```bash
python -m pip install -r requirements_member_b.txt
```

Set `GEMINI_API_KEY` in your own environment (and optionally `GEMINI_MODEL`) before running:

```bash
python -m member_b.main --size 3 --x human --o gemini
```

Never upload an API key or `.env` containing a real key to GitHub. If the API fails,
GeminiAgent may use a safe fallback. Fallback is **not** proof of a successful model call.

## Important before team merge

The team's GitHub repository already has `game.py`, `agents.py`, `search.py`, `runner.py`,
`db.py`, and other project files. Compare the Gemini code, move indexes and logging
callbacks with those existing modules first. Do NOT overwrite the team's files with the
demo `models.py` or start a separate production game loop unless the team agrees.

The 12 tests in this package use fake/simulated Gemini replies. Older A+B integration
files (not included here) had 21 additional passing tests on a different local baseline;
these results do not verify the current group repository or Member C's latest SQLite code.
Any final measurements/graphs require tests on the merged current repository.
