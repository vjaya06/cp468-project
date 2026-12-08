"""Runnable terminal demonstration. Member A adapters can be supplied later."""
import argparse
from .gemini_agent import GeminiAgent
from .game_ui import RandomAgent, play_game


def make_agent(name: str, seed=42):
    if name == "human":
        return None
    if name == "gemini":
        return GeminiAgent()
    if name == "random":
        return RandomAgent(seed=seed)
    raise ValueError("Unknown agent: use human, random, or gemini")


def main():
    parser = argparse.ArgumentParser(description="CP468 Member B text UI demonstration")
    parser.add_argument("--size", type=int, choices=(3, 5), default=3)
    parser.add_argument("--x", choices=("human", "random", "gemini"), default="human")
    parser.add_argument("--o", choices=("human", "random", "gemini"), default="random")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    play_game(make_agent(args.x, args.seed), make_agent(args.o, args.seed + 1), size=args.size)


if __name__ == "__main__":
    main()
