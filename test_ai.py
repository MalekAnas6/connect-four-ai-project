"""Sanity tests:  python test_ai.py"""
import random, time
from connect4_game import *
from minimax import minimax_decision
from alpha_beta import alphabeta_decision
from ai_player import choose_move
from heuristic import evaluate

def board_from(moves):
    b = new_board()
    for c, p in moves: drop_piece(b, c, p)
    return b

# 1) win detection in all 4 directions
for name, cells in {"horizontal": [(5,0),(5,1),(5,2),(5,3)], "vertical": [(2,6),(3,6),(4,6),(5,6)],
                    "diag \\": [(2,0),(3,1),(4,2),(5,3)], "diag /": [(5,0),(4,1),(3,2),(2,3)]}.items():
    b = new_board()
    for r, c in cells: b[r][c] = HUMAN
    assert is_win_at(b, *cells[1]), name
    print("win detected:", name)
b = new_board(); b[5][0] = b[5][1] = b[5][2] = HUMAN
assert not is_win_at(b, 5, 1); print("3 in a row is not a win")
assert len(ALL_WINDOWS) == 69

# 2) validation
b = new_board()
for _ in range(6): drop_piece(b, 0, HUMAN)
print(validate_move(b, 0), validate_move(b, 9))

# 3) tactics: AI must WIN when it can, BLOCK when it must
win_pos = board_from([(0,AI),(0,HUMAN),(1,AI),(1,HUMAN),(2,AI),(6,HUMAN)])      # AI plays col 3 to win
block_pos = board_from([(0,HUMAN),(6,AI),(1,HUMAN),(6,AI),(2,HUMAN)])           # human threatens col 3
for algo in ("Minimax", "Alpha-Beta"):
    for d in ("Easy", "Medium", "Hard"):
        assert choose_move(win_pos, d, algo)["col"] == 3, (algo, d, "win")
        assert choose_move(block_pos, d, algo)["col"] in (3,), (algo, d, "block")
print("AI wins when it can and blocks when it must (both algorithms, all levels)")

# 4) Alpha-Beta gives the SAME value as Minimax
random.seed(3); bad = 0
for _ in range(40):
    b = new_board(); p = HUMAN
    for _ in range(random.randint(0, 14)):
        c = random.choice(get_valid_columns(b)); r = drop_piece(b, c, p); p = 3 - p
        if is_win_at(b, r, c): break
    else:
        _, v1, _, _ = minimax_decision(b, 4, AI)
        _, v2, _, _ = alphabeta_decision(b, 4, AI)
        _, v3, _, _ = alphabeta_decision(b, 4, AI, ordering=False)
        if not (v1 == v2 == v3): bad += 1; print("MISMATCH", v1, v2, v3)
print("Alpha-Beta == Minimax mismatches:", bad)

# 5) AI vs random player
def play(depth_name, ai_first):
    b = new_board(); turn = AI if ai_first else HUMAN
    while True:
        if is_draw(b): return "draw"
        c = choose_move(b, depth_name, "Alpha-Beta")["col"] if turn == AI else random.choice(get_valid_columns(b))
        r = drop_piece(b, c, turn)
        if is_win_at(b, r, c): return "AI" if turn == AI else "random"
        turn = 3 - turn
for lvl in ("Easy", "Medium", "Hard"):
    res = [play(lvl, i % 2 == 0) for i in range(20)]
    print(f"{lvl:7} vs random: AI wins {res.count('AI')}/20, losses {res.count('random')}")
