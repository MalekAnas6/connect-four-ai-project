"""
MEMBER 4 - ALPHA-BETA PRUNING (+ centre-first move ordering)
Same answer as Minimax, but skips branches that cannot change the decision.
  alpha = best score MAX can already guarantee   (starts at -inf)
  beta  = best score MIN can already guarantee   (starts at +inf)
  alpha >= beta  ->  stop looking at the remaining columns: PRUNE.
"""
from connect4_game import get_valid_columns, drop_piece, undo_piece, is_win_at, copy_board
from heuristic import evaluate
from minimax import Stats, WIN

CENTER_FIRST = [3, 2, 4, 1, 5, 0, 6]     # good columns first -> more pruning


def ordered_columns(board):
    valid = get_valid_columns(board)
    return [c for c in CENTER_FIRST if c in valid]


def alphabeta(board, depth, alpha, beta, is_max, ai, last, stats):
    stats.nodes += 1
    if is_win_at(board, *last):
        return (WIN + depth) if not is_max else -(WIN + depth)
    moves = ordered_columns(board)
    if not moves:
        return 0
    if depth == 0:
        return evaluate(board, ai)

    piece = ai if is_max else 3 - ai
    value = -float("inf") if is_max else float("inf")
    for n, col in enumerate(moves):
        row = drop_piece(board, col, piece)
        v = alphabeta(board, depth - 1, alpha, beta, not is_max, ai, (row, col), stats)
        undo_piece(board, row, col)
        if is_max:
            value = max(value, v); alpha = max(alpha, value)
        else:
            value = min(value, v); beta = min(beta, value)
        if alpha >= beta:                            # the other player would never allow this line
            stats.pruned += len(moves) - n - 1
            break
    return value


def alphabeta_decision(board, depth, ai):
    board = copy_board(board)
    stats = Stats()
    alpha, beta = -float("inf"), float("inf")
    scores, best_col, best_val = [], None, -float("inf")
    for col in ordered_columns(board):
        row = drop_piece(board, col, ai)
        v = alphabeta(board, depth - 1, alpha, beta, False, ai, (row, col), stats)
        undo_piece(board, row, col)
        scores.append((col, v, v > alpha))           # v <= alpha means "only an upper bound"
        if v > best_val:
            best_col, best_val = col, v
        alpha = max(alpha, v)
    scores.sort(key=lambda s: s[0])
    return best_col, best_val, stats, scores
