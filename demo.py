"""
CONSOLE DEMO for the presentation (no GUI needed):  python demo.py
Real numbers that show WHAT the AI thinks and WHY Alpha-Beta matters.
"""
import time
from connect4_game import *
from minimax import minimax_decision, SearchBudgetExceeded
from alpha_beta import alphabeta_decision
from heuristic import explain, evaluate
from ai_player import choose_move, compare, describe, DIFFICULTY

def show(b):
    sym = {EMPTY: ".", HUMAN: "R", AI: "Y"}
    for row in b: print("   " + " ".join(sym[x] for x in row))
    print("   " + " ".join(str(i + 1) for i in range(COLS)))

def board_from(moves):
    b = new_board()
    for c, p in moves: drop_piece(b, c, p)
    return b

print("=" * 72); print("1) HEURISTIC: scoring a position that is NOT finished (AI = Y)"); print("=" * 72)
b = board_from([(3, HUMAN), (3, AI), (2, HUMAN), (4, AI), (2, HUMAN), (2, AI), (5, HUMAN), (4, AI)])
show(b); print(explain(b, AI))

print("\n" + "=" * 72); print("2) TACTICS: Red threatens to win in column 4 - what does the search say? (depth 4)"); print("=" * 72)
b = board_from([(0, HUMAN), (6, AI), (1, HUMAN), (6, AI), (2, HUMAN)])
show(b)
col, val, st, scores = minimax_decision(b, 4, AI)       # plain minimax: exact value for every column
for c, v, exact in scores:
    print(f"   column {c + 1}: {v:+g}  ({describe(v)})")
print(f"   -> AI chooses column {choose_move(b, 'Medium', 'Alpha-Beta')['col'] + 1}: it is the only column that does not lose by force.")

print("\n" + "=" * 72); print("3) MINIMAX vs ALPHA-BETA on the empty board (same value, different work)"); print("=" * 72)
print(f"{'depth':>5}{'Minimax nodes':>16}{'Minimax ms':>12}{'AlphaBeta nodes':>17}{'AB ms':>8}{'saved':>8}")
b = new_board()
for depth in range(1, 8):
    t = time.perf_counter()
    try:
        _, v1, s1, _ = minimax_decision(b, depth, AI, 300_000); mm = f"{s1.nodes:,}"; mt = f"{(time.perf_counter() - t) * 1000:.0f}"
    except SearchBudgetExceeded:
        mm, mt, v1, s1 = ">300,000", "gave up", None, None
    t = time.perf_counter(); _, v2, s2, _ = alphabeta_decision(b, depth, AI); at = (time.perf_counter() - t) * 1000
    saved = f"{100 - 100 * s2.nodes / s1.nodes:.1f}%" if s1 else "n/a"
    print(f"{depth:>5}{mm:>16}{mt:>12}{s2.nodes:>17,}{at:>8.0f}{saved:>8}")

print("\n" + "=" * 72); print("4) MOVE ORDERING (centre columns first) at depth 6"); print("=" * 72)
for o in (False, True):
    _, _, st, _ = alphabeta_decision(b, 6, AI, ordering=o)
    print(f"   ordering={'ON ' if o else 'OFF'} -> {st.nodes:>9,} nodes, {st.pruned:>9,} branches pruned")

print("\n" + "=" * 72); print("5) DIFFICULTY = DEPTH: a full game, Easy (depth 2) vs Hard (depth 6)"); print("=" * 72)
def play(first_level, second_level):
    b = new_board(); levels = {AI: first_level, HUMAN: second_level}; turn, n = AI, 0
    # the "AI" role is just a label: choose_move always searches for the side called AI,
    # so we swap piece colours on a mirrored board for the other player.
    while True:
        view = b if turn == AI else [[(3 - x if x else 0) for x in row] for row in b]
        c = choose_move(view, levels[turn], "Alpha-Beta")["col"]
        r = drop_piece(b, c, turn); n += 1
        if is_win_at(b, r, c): return turn, n
        if is_draw(b): return None, n
        turn = 3 - turn
for first, second in (("Hard", "Easy"), ("Easy", "Hard")):
    w, n = play(first, second)
    who = "draw" if w is None else (first if w == AI else second)
    print(f"   {first} moves first vs {second}: winner = {who} after {n} moves")
