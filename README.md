# AI Connect Four - Minimax, Alpha-Beta & Heuristic (Human vs AI)

**Run:** `python main_gui.py` (Python 3 + Tkinter). You play red and move first; the AI plays yellow.

## The idea in 30 seconds
Connect Four is too big to search to the end, so the AI:
1. Searches a fixed number of plies ahead (`DEPTH = 5` in `ai_player.py`).
2. At the depth limit, if nobody has won, it **guesses** the board's value with a **heuristic**.
3. Uses **Minimax** (AI maximises, human minimises) or **Alpha-Beta** (same answer, skips useless branches) - pick it in the window.
Scores: a win is +100,000 (+ remaining depth, so faster wins are better), a loss is the negative, a draw is 0.

## Team split (everyone = 1 AI module)

| Member | AI module | Must be able to explain |
|---|---|---|
| **1 - Game model** | `connect4_game.py` + board in `main_gui.py`: board, `get_valid_columns` (successor generator), `drop_piece`/`undo_piece`, move validation, win detection in 4 directions | Why search drops then undoes a piece; how win detection checks only around the last piece |
| **2 - Heuristic** | `heuristic.py`: scores 69 windows of 4 cells + centre control, `WEIGHTS` | Why a heuristic is needed; why centre and open 3s matter; how `WEIGHTS` change AI style |
| **3 - Minimax** | `minimax.py`: depth-limited recursion, terminal values, node counter | Walk through depth 2 by hand; why win = `WIN + depth` |
| **4 - Alpha-Beta & AI player** | `alpha_beta.py` (alpha/beta, pruning counter, centre-first ordering) + `ai_player.py` + algorithm choice in the GUI | When `alpha >= beta` happens; why ordering helps pruning |

## Files
`connect4_game.py` rules and win detection | `heuristic.py` evaluation | `minimax.py` | `alpha_beta.py` | `ai_player.py` picks the move | `main_gui.py` window
