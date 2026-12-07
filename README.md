# AI Connect Four - Minimax, Alpha-Beta & Heuristic (Human vs AI)

**Run:** `python main_gui.py` (Python 3 + Tkinter) | **Demo without GUI:** `python demo.py` | **Self-test:** `python test_ai.py`

## The idea in 30 seconds
Connect Four's game tree is far too big to search to the end (about 4.5 trillion positions), so the AI:
1. Searches only a few **plies** ahead (depth limit = difficulty).
2. At the depth limit, if nobody has won, it **guesses** how good the board is with a **heuristic**.
3. Uses **Minimax** (AI maximises, human minimises) and **Alpha-Beta** (same answer, skips useless branches).
Scores: a win is +100,000 (+ remaining depth, so *faster* wins are better), a loss is the negative (the AI delays losing), a draw is 0.

## Team split (everyone = 1 AI module + 1 GUI panel + 1 part of the demo)

| Member | AI module | Panel in GUI | Must be able to explain |
|---|---|---|---|
| **1 - Game model & search space** | `connect4_game.py`: board, `get_valid_columns` (successor generator), `drop_piece`/`undo_piece` (search without copying), win detection in 4 directions, 69 windows | Board, click-to-drop, invalid-move messages, win highlight, game log | Why the search mutates + undoes the board; how win detection checks only around the last piece; what a "window" is |
| **2 - Heuristic evaluation** | `heuristic.py`: scores 69 windows + centre control, `WEIGHTS`, `explain()` | "Heuristic evaluation" (score breakdown of the board) | Why a heuristic is needed; why centre pieces and open 3s matter; how changing `WEIGHTS` changes AI style |
| **3 - Minimax** | `minimax.py`: depth-limited recursion, terminal values, node counter, node budget | "Column scores" (value of every column) | Walk through depth 2 by hand; why win = `WIN + depth`; why it explodes (137,257 nodes at depth 6) |
| **4 - Alpha-Beta & AI player** | `alpha_beta.py` (alpha/beta, pruning counter, **centre-first move ordering**) + `ai_player.py` (difficulty = depth, fallback, `compare`) | Controls + "AI decision/time/nodes" + Minimax vs Alpha-Beta statistics | When `alpha >= beta` happens; why ordering helps (9,624 -> 1,370 nodes); proof both give the same value (`test_ai.py`) |

Suggested order: M1 first (everyone depends on it) -> M2 and M3 in parallel -> M4 -> assemble `main_gui.py` together.

## Requirement checklist
- 6x7 interactive board: `main_gui.py` (click a column)
- Drop pieces into valid columns / invalid detection: `drop_piece`, `validate_move`
- Depth-limited Minimax + Alpha-Beta: `minimax.py`, `alpha_beta.py`
- Heuristic for unfinished games: `heuristic.py`
- Difficulty by depth: Easy 2, Medium 4, Hard 6, Expert 8 (`DIFFICULTY`)
- Horizontal / vertical / diagonal wins: `winning_cells`
- Search time, explored nodes, results: right-hand panels, `Stats.nodes`, `Stats.pruned`, game-over message

## Ideas for extra marks (small)
- Tune `WEIGHTS` by playing two AIs against each other.
- Add a transposition table (remember positions already searched).
- Add iterative deepening with a time limit instead of a fixed depth.
