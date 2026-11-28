import random , time

def random_agent(game):

    start = time.perf_counter()
    cell = random.choice( game.legal_moves() )
    end = time.perf_counter()

    time_ms = ( end - start ) * 1000
    stats = {"nodes": 0, "time_ms": time_ms, "pruned": 0, "depth": 0}

    return ( cell , stats )

AGENTS = { "random" : random_agent }