"""
MEMBER 1 - GAME MODEL, MOVE GENERATION, WIN DETECTION
-----------------------------------------------------
Everything the AI needs to "see" the game. The AI never touches the GUI.

Board = list of 6 rows (row 0 = TOP), each row has 7 cells: EMPTY / HUMAN / AI.
Move  = a column number 0..6 (the piece falls to the lowest empty row).
The search MUTATES the board (drop_piece) and then UNDOES it (undo_piece):
much faster than copying the board at every node.
"""
ROWS, COLS = 6, 7
EMPTY, HUMAN, AI = 0, 1, 2
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))      # horizontal, vertical, 2 diagonals


def new_board():
    return [[EMPTY] * COLS for _ in range(ROWS)]


def copy_board(board):
    return [row[:] for row in board]


def get_valid_columns(board):
    """Successor generator: a column is playable while its top cell is empty."""
    return [c for c in range(COLS) if board[0][c] == EMPTY]


def validate_move(board, col):
    """Returns (is_valid, message). Used for human input."""
    if not 0 <= col < COLS:
        return False, "Invalid: that is not a column."
    if board[0][col] != EMPTY:
        return False, f"Invalid: column {col + 1} is full."
    return True, "Valid move."


def drop_piece(board, col, piece):
    """Drops a piece, returns the row where it landed."""
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            board[r][col] = piece
            return r


def undo_piece(board, row, col):
    board[row][col] = EMPTY


def winning_cells(board, row, col):
    """
    Win detection. Looks only through the piece just placed at (row, col) in the 4 directions
    (horizontal, vertical, both diagonals). Returns the 4+ winning cells, or None.
    """
    piece = board[row][col]
    for dr, dc in DIRECTIONS:
        cells = [(row, col)]
        for sign in (1, -1):                         # walk both ways along the line
            r, c = row + sign * dr, col + sign * dc
            while 0 <= r < ROWS and 0 <= c < COLS and board[r][c] == piece:
                cells.append((r, c))
                r, c = r + sign * dr, c + sign * dc
        if len(cells) >= 4:
            return cells
    return None


def is_win_at(board, row, col):
    return winning_cells(board, row, col) is not None


def is_draw(board):
    return not get_valid_columns(board)


def _all_windows():
    """All 69 groups of 4 cells in a line: 24 horizontal + 21 vertical + 24 diagonal."""
    wins = []
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in DIRECTIONS:
                er, ec = r + 3 * dr, c + 3 * dc
                if 0 <= er < ROWS and 0 <= ec < COLS:
                    wins.append(tuple((r + i * dr, c + i * dc) for i in range(4)))
    return wins


ALL_WINDOWS = _all_windows()        # used by the heuristic (Member 2)
