"""
MEMBER 2 - HEURISTIC EVALUATION FUNCTION
----------------------------------------
Used when the search reaches its depth limit and the game is NOT finished.
Positive = good for `me`, negative = good for the opponent.

Idea: look at all 69 "windows" (4 cells in a line) and reward/punish what is inside:
   my 3 + 1 empty      -> I threaten to win          (+5)
   my 2 + 2 empty      -> I am building something    (+2)
   opponent 3 + 1 empty-> I must block this!         (-4)
   centre column       -> centre pieces are in more windows, so more valuable (+3 each)
"""
from connect4_game import ROWS, COLS, HUMAN, AI, ALL_WINDOWS

WEIGHTS = {"center": 3, "three": 5, "two": 2, "opp_three": -4}   # tune these!


def count_patterns(board, me):
    opp = HUMAN if me == AI else AI
    center = sum(1 for r in range(ROWS) if board[r][COLS // 2] == me)
    three = two = opp_three = 0
    for window in ALL_WINDOWS:
        mine = theirs = 0
        for r, c in window:
            p = board[r][c]
            if p == me:
                mine += 1
            elif p == opp:
                theirs += 1
        if theirs == 0:                      # a window is only useful if the opponent is not in it
            if mine == 3:
                three += 1
            elif mine == 2:
                two += 1
        elif mine == 0 and theirs == 3:
            opp_three += 1
    return {"center": center, "three": three, "two": two, "opp_three": opp_three}


def evaluate(board, me=AI):
    counts = count_patterns(board, me)
    return sum(WEIGHTS[k] * counts[k] for k in WEIGHTS)


def explain(board, me=AI):
    """Human-readable breakdown, shown in the GUI."""
    counts = count_patterns(board, me)
    labels = {"center": "my pieces in centre column", "three": "my open 3-in-a-row",
              "two": "my open 2-in-a-row", "opp_three": "opponent open 3 (threat)"}
    lines = [f"{labels[k]:<28}{counts[k]:>2} x {WEIGHTS[k]:+d} = {counts[k] * WEIGHTS[k]:+d}" for k in WEIGHTS]
    lines.append(f"{'TOTAL heuristic score':<28}{'':>9}{sum(WEIGHTS[k] * counts[k] for k in WEIGHTS):+d}")
    return "\n".join(lines)
