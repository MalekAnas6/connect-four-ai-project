"""
MEMBER 3 - DEPTH-LIMITED MINIMAX
--------------------------------
MAX = the AI (wants a high score), MIN = the human (wants a low score).
Plain minimax visits EVERY node down to the depth limit: this is the baseline
that Alpha-Beta (Member 4) is compared against.

Values:  +WIN+depth = AI has won   (bigger depth left = EARLIER win = better)
         -WIN-depth = AI has lost  (the AI delays a loss as long as possible)
         0          = draw
         otherwise  = heuristic score at the depth limit
"""
from connect4_game import get_valid_columns, drop_piece, undo_piece, is_win_at, copy_board
from heuristic import evaluate

WIN = 100_000


class SearchBudgetExceeded(Exception):
    """Plain minimax would take too long - shows why pruning matters."""


class Stats:
    def __init__(self, budget=None):
        self.nodes = 1          # positions evaluated (root counts as 1)
        self.pruned = 0         # branches skipped (always 0 for plain minimax)
        self.budget = budget


def minimax(board, depth, is_max, ai, last, stats):
    """depth = plies still allowed.  last = (row, col) of the piece just dropped."""
    stats.nodes += 1
    if stats.budget and stats.nodes > stats.budget:
        raise SearchBudgetExceeded(stats.nodes)

    if is_win_at(board, *last):                      # 1) previous mover just won
        return (WIN + depth) if not is_max else -(WIN + depth)
    moves = get_valid_columns(board)
    if not moves:                                    # 2) board full = draw
        return 0
    if depth == 0:                                   # 3) depth limit -> HEURISTIC guess
        return evaluate(board, ai)

    piece = ai if is_max else 3 - ai                 # whose turn: AI or the opponent
    best = -float("inf") if is_max else float("inf")
    for col in moves:
        row = drop_piece(board, col, piece)
        v = minimax(board, depth - 1, not is_max, ai, (row, col), stats)
        undo_piece(board, row, col)
        best = max(best, v) if is_max else min(best, v)
    return best


def minimax_decision(board, depth, ai, budget=None):
    """Root: try every AI move, return (best_col, best_value, stats, scores)."""
    board = copy_board(board)          # search mutates its board: never touch the caller's
    stats = Stats(budget)
    scores, best_col, best_val = [], None, -float("inf")
    for col in get_valid_columns(board):
        row = drop_piece(board, col, ai)
        v = minimax(board, depth - 1, False, ai, (row, col), stats)
        undo_piece(board, row, col)
        scores.append((col, v, True))
        if v > best_val:
            best_col, best_val = col, v
    return best_col, best_val, stats, scores
