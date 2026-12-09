"""
AI CONNECT FOUR - Human (red) vs AI (yellow)          Run:  python main_gui.py
  Member 1: connect4_game.py + Board, move validation, win/draw detection
  Member 2: heuristic.py     (used by the search at the depth limit)
  Member 3: minimax.py
  Member 4: alpha_beta.py / ai_player.py + algorithm choice
"""
import tkinter as tk
from tkinter import ttk
from connect4_game import (ROWS, COLS, EMPTY, HUMAN, AI, new_board, validate_move, drop_piece,
                           winning_cells, is_draw)
from ai_player import choose_move, DEPTH

CELL = 80
COLORS = {EMPTY: "#f4f1ea", HUMAN: "#d63b3b", AI: "#f2c200"}


class Connect4App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AI Connect Four")
        self.configure(padx=8, pady=8)
        self.algo = tk.StringVar(value="Alpha-Beta")

        top = ttk.Frame(self); top.pack(anchor="w", pady=(0, 6))
        ttk.Label(top, text="AI algorithm:").pack(side="left", padx=3)                 # Member 4
        ttk.Combobox(top, textvariable=self.algo, values=["Alpha-Beta", "Minimax"],
                     state="readonly", width=12).pack(side="left")
        ttk.Label(top, text=f"   search depth = {DEPTH} plies").pack(side="left")
        ttk.Button(top, text="New Game", command=self.new_game).pack(side="left", padx=12)

        self.canvas = tk.Canvas(self, width=COLS * CELL, height=ROWS * CELL, bg="#1f4fb5", highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_click)
        self.msg = tk.Label(self, text="", font=("Segoe UI", 12, "bold"), wraplength=COLS * CELL)
        self.msg.pack(pady=6)
        ttk.Label(self, text="Click a column to drop your red piece.", foreground="#666").pack()
        self.new_game()

    # ---------------- MEMBER 1 : board, click = drop piece, validation, winner ----------------
    def draw(self):
        c = self.canvas; c.delete("all")
        for r in range(ROWS):
            for col in range(COLS):
                x, y = col * CELL + CELL // 2, r * CELL + CELL // 2
                c.create_oval(x - 32, y - 32, x + 32, y + 32, fill=COLORS[self.board[r][col]],
                              outline="#143a85", width=2)
        for r, col in (self.win or []):                      # highlight the winning cells
            x, y = col * CELL + CELL // 2, r * CELL + CELL // 2
            c.create_oval(x - 32, y - 32, x + 32, y + 32, outline="white", width=5)

    def say(self, text, ok=True):
        self.msg.config(text=text, fg="#1b7f3b" if ok else "#c0261b")

    def on_click(self, e):
        if self.over or self.busy: return
        col = e.x // CELL
        ok, text = validate_move(self.board, col)              # Member 1 validation
        if not ok: return self.say(text, False)
        row = drop_piece(self.board, col, HUMAN)
        self.after_move(HUMAN, row, col)

    def after_move(self, who, row, col):
        self.win = winning_cells(self.board, row, col)         # Member 1 win detection
        self.draw()
        if self.win:
            self.over = True
            self.say("GAME OVER - YOU WIN!" if who == HUMAN else "GAME OVER - AI WINS", who == HUMAN)
        elif is_draw(self.board):
            self.over = True; self.say("GAME OVER - DRAW")
        elif who == HUMAN:
            self.busy = True
            self.say("AI is thinking...")
            self.update_idletasks()
            self.after(100, self.ai_move)
        else:
            self.say("Your turn.")

    def ai_move(self):
        col = choose_move(self.board, self.algo.get())          # Members 2, 3, 4
        row = drop_piece(self.board, col, AI)
        self.busy = False
        self.after_move(AI, row, col)

    def new_game(self):
        self.board, self.over, self.busy, self.win = new_board(), False, False, None
        self.draw()
        self.say("Your turn.")


if __name__ == "__main__":
    Connect4App().mainloop()
