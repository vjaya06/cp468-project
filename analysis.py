import os
import pandas as pd
import matplotlib.pyplot as plt
import db


# creates data frames using a query
def query(sql):

    conn = db.get_connection()
    df = pd.read_sql_query(sql, conn)
    conn.close()

    return df


sql_1 = """
SELECT agent, board_size, variant,
    AVG(nodes) AS avg_nodes,
    AVG(time_ms) AS avg_time_ms,
    AVG(pruned) AS avg_pruned,
    COUNT(*) AS moves
FROM moves
JOIN games ON moves.game_id = games.id
GROUP BY agent, board_size, variant;
"""

sql_2 = """
SELECT agent_x, agent_o, board_size, variant,
    COUNT(*) AS games,
    SUM(winner = 'X') AS x_wins,
    SUM(winner = 'O') AS o_wins,
    SUM(winner = 'draw') AS draws
FROM games
GROUP BY agent_x, agent_o, board_size, variant;
"""

sql_3 = """
SELECT board_size, variant, AVG(total_moves) AS avg_length
FROM games
GROUP BY board_size, variant;
"""


# (g) / (h) bar chart: one bar group per agent, one bar per board size
def bar_chart(move_stats, value, ylabel, title, filename, log=False):
    table = move_stats[move_stats["variant"] == "standard"].pivot_table(
        index="agent", columns="board_size", values=value)
    table.columns = [f"{c}x{c}" for c in table.columns]
    ax = table.plot(kind="bar", rot=0)
    ax.set_title(title)
    ax.set_xlabel("Agent")
    ax.set_ylabel(ylabel)
    ax.legend(title="Board size")
    if log:
        ax.set_yscale("log")
    plt.savefig(f"charts/{filename}", bbox_inches="tight")
    plt.close()


# (i) stacked bar of match results
def results_chart(results):
    results = results.copy()
    results["label"] = (results["agent_x"] + " vs " + results["agent_o"] + "\n"
                        + results["board_size"].astype(str) + "x"
                        + results["board_size"].astype(str) + " " + results["variant"])
    ax = results.set_index("label")[["x_wins", "o_wins", "draws"]].plot(
        kind="bar", stacked=True, rot=90)
    ax.set_title("Match results")
    ax.set_xlabel("Matchup")
    ax.set_ylabel("Games")
    plt.savefig("charts/results.png", bbox_inches="tight")
    plt.close()


# (j) line chart: how time per move grows with board size
def scalability_chart(move_stats):
    table = move_stats[move_stats["variant"] == "standard"].pivot_table(
        index="board_size", columns="agent", values="avg_time_ms")
    ax = table.plot(marker="o")
    ax.set_title("Scalability: time per move vs board size")
    ax.set_xlabel("Board size (n x n)")
    ax.set_ylabel("Average time per move (ms)")
    ax.set_xticks(table.index)
    plt.savefig("charts/scalability.png", bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    os.makedirs("charts", exist_ok=True)

    move_stats = query(sql_1)
    results = query(sql_2)
    lengths = query(sql_3)
    print(move_stats)
    print(results)
    print(lengths)

    move_stats.to_csv("charts/move_stats.csv", index=False)
    results.to_csv("charts/results.csv", index=False)
    lengths.to_csv("charts/lengths.csv", index=False)

    bar_chart(move_stats, "avg_time_ms", "Average time per move (ms)",
              "Time per move by agent", "time_per_move.png")
    bar_chart(move_stats, "avg_nodes", "Average nodes per move",
              "Nodes evaluated per move by agent", "nodes_per_move.png")
    results_chart(results)
    scalability_chart(move_stats)

    assert (results["x_wins"] + results["o_wins"] + results["draws"] == results["games"]).all()
    print("Charts and CSVs saved to charts/")