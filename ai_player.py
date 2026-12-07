"""
MEMBER 4 - AI PLAYER: DIFFICULTY LEVELS, ALGORITHM CHOICE, EXPLANATION
----------------------------------------------------------------------
Glue between the game and the search algorithms.
"""
import time
from connect4_game import copy_board, AI
from minimax import minimax_decision, SearchBudgetExceeded, WIN
from alpha_beta import alphabeta_decision

# Difficulty = search depth in plies (1 ply = one player's move)
DIFFICULTY = {"Easy": 2, "Medium": 4, "Hard": 6, "Expert": 8}
MINIMAX_BUDGET = 200_000          # plain minimax gives up beyond this many positions


def describe(v):
    if v >= WIN // 2:
        return "forced WIN"
    if v <= -WIN // 2:
        return "forced LOSS"
    return f"heuristic {v:+g}"


def choose_move(board, difficulty, algorithm):
    depth = DIFFICULTY[difficulty]
    b = copy_board(board)                       # search works on a copy
    note = ""
    t0 = time.perf_counter()
    if algorithm == "Minimax":
        try:
            col, val, stats, scores = minimax_decision(b, depth, AI, MINIMAX_BUDGET)
        except SearchBudgetExceeded:
            note = f"[Minimax gave up after {MINIMAX_BUDGET:,} positions - too slow. Falling back to Alpha-Beta.]\n"
            algorithm = "Alpha-Beta"
            t0 = time.perf_counter()                # time only the search that produced the move
            col, val, stats, scores = alphabeta_decision(copy_board(board), depth, AI)
    else:
        col, val, stats, scores = alphabeta_decision(b, depth, AI)
    elapsed = time.perf_counter() - t0

    # tie-break: among equally good exact moves prefer the one closest to the centre
    best = [c for c, v, exact in scores if v == val and exact]
    col = min(best, key=lambda c: abs(c - 3)) if best else col
    text = note + (f"{algorithm}, depth {depth}: {stats.nodes:,} positions evaluated, "
                   f"{stats.pruned:,} branches pruned, {elapsed * 1000:.1f} ms.\n"
                   f"Best column: {col + 1}  ({describe(val)}).")
    return {"col": col, "value": val, "stats": stats, "scores": scores, "time": elapsed,
            "depth": depth, "algorithm": algorithm, "text": text}


def compare(board, difficulty):
    """Runs BOTH algorithms on the same position (GUI + demo)."""
    depth = DIFFICULTY[difficulty]
    out = {}
    t0 = time.perf_counter()
    try:
        _, v, s, _ = minimax_decision(copy_board(board), depth, AI, MINIMAX_BUDGET)
        out["Minimax"] = {"nodes": s.nodes, "time": time.perf_counter() - t0, "gave_up": False, "value": v}
    except SearchBudgetExceeded:
        out["Minimax"] = {"nodes": MINIMAX_BUDGET, "time": time.perf_counter() - t0, "gave_up": True, "value": None}
    t0 = time.perf_counter()
    _, v, s, _ = alphabeta_decision(copy_board(board), depth, AI)
    out["Alpha-Beta"] = {"nodes": s.nodes, "pruned": s.pruned, "time": time.perf_counter() - t0,
                         "gave_up": False, "value": v}
    return out
