"""
MEMBER 4 - AI PLAYER: glue between the game and the search algorithms.
One fixed search depth, one chosen algorithm.
"""
from connect4_game import AI
from minimax import minimax_decision
from alpha_beta import alphabeta_decision

DEPTH = 5       # plies the AI looks ahead (1 ply = one player's move)


def choose_move(board, algorithm):
    """Returns the column (0..6) the AI will play."""
    decide = minimax_decision if algorithm == "Minimax" else alphabeta_decision
    col, value, stats, scores = decide(board, DEPTH, AI)

    # tie-break: among equally good exact moves prefer the one closest to the centre
    best = [c for c, v, exact in scores if v == value and exact]
    return min(best, key=lambda c: abs(c - 3)) if best else col
