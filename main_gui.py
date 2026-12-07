"""
AI CONNECT FOUR  -  Human (red) vs AI (yellow)          Run:  python main_gui.py

Every member owns one AI module AND one GUI panel that shows that AI part:
  Member 1: connect4_game.py + Board, move validation, win/draw detection, game log
  Member 2: heuristic.py     + "Heuristic evaluation" panel (score breakdown of the position)
  Member 3: minimax.py       + "Column scores" panel (value of every column the AI considered)
  Member 4: alpha_beta.py / ai_player.py + Controls (algorithm, difficulty) + decision + search statistics
"""
import tkinter as tk
from tkinter import ttk
from connect4_game import (ROWS, COLS, EMPTY, HUMAN, AI, new_board, validate_move, drop_piece,
                           winning_cells, is_draw)
from heuristic import explain
from ai_player import choose_move, compare, describe, DIFFICULTY

CELL = 80
COLORS = {EMPTY: "#f4f1ea", HUMAN: "#d63b3b", AI: "#f2c200"}


class Connect4App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AI Connect Four - Minimax & Alpha-Beta")
        self.configure(padx=8, pady=8)
        self.board, self.over, self.busy, self.total_nodes, self.win = new_board(), False, False, 0, None
        self.build_controls()      # MEMBER 4
        self.build_board()         # MEMBER 1
        self.build_ai_panels()     # MEMBER 2, 3, 4
        self.new_game()

    # ===================== MEMBER 4 : controls (algorithm, difficulty) =====================
    def build_controls(self):
        bar = ttk.Frame(self); bar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 6))
        self.algo = tk.StringVar(value="Alpha-Beta")
        self.diff = tk.StringVar(value="Medium")
        self.ai_first = tk.BooleanVar(value=False)
        self.show_cmp = tk.BooleanVar(value=True)
        for c, (label, var, vals) in enumerate([("Algorithm", self.algo, ["Alpha-Beta", "Minimax"]),
                                                ("Difficulty (search depth)", self.diff, list(DIFFICULTY))]):
            ttk.Label(bar, text=label).grid(row=0, column=c, sticky="w", padx=3)
            ttk.Combobox(bar, textvariable=var, values=vals, state="readonly", width=16).grid(row=1, column=c, padx=3)
        ttk.Checkbutton(bar, text="AI starts", variable=self.ai_first).grid(row=1, column=2, padx=6)
        ttk.Checkbutton(bar, text="Compare algorithms", variable=self.show_cmp).grid(row=1, column=3, padx=6)
        ttk.Button(bar, text="New Game", command=self.new_game).grid(row=1, column=4, padx=6)
        self.depth_lbl = ttk.Label(bar, text="")
        self.depth_lbl.grid(row=0, column=2, columnspan=3, sticky="w", padx=6)
        self.diff.trace_add("write", lambda *a: self.depth_lbl.config(
            text=f"Depth = {DIFFICULTY[self.diff.get()]} plies" if self.diff.get() in DIFFICULTY else ""))
        self.depth_lbl.config(text=f"Depth = {DIFFICULTY[self.diff.get()]} plies")

    # ===================== MEMBER 1 : board, click = drop piece, validation, winner =====================
    def build_board(self):
        left = ttk.Frame(self); left.grid(row=1, column=0, sticky="n")
        self.canvas = tk.Canvas(left, width=COLS * CELL, height=ROWS * CELL, bg="#1f4fb5", highlightthickness=0)
        self.canvas.grid(row=0, column=0)
        self.canvas.bind("<Button-1>", self.on_click)
        self.msg = tk.Label(left, text="", font=("Segoe UI", 12, "bold"), wraplength=COLS * CELL)
        self.msg.grid(row=1, column=0, pady=6)
        ttk.Label(left, text="Click a column to drop your red piece.", foreground="#666").grid(row=2, column=0)

    def draw(self):
        c = self.canvas; c.delete("all")
        for r in range(ROWS):
            for col in range(COLS):
                x, y = col * CELL + CELL // 2, r * CELL + CELL // 2
                c.create_oval(x - 32, y - 32, x + 32, y + 32, fill=COLORS[self.board[r][col]], outline="#143a85", width=2)
        for r, col in (self.win or []):                      # highlight the 4 winning cells
            x, y = col * CELL + CELL // 2, r * CELL + CELL // 2
            c.create_oval(x - 32, y - 32, x + 32, y + 32, outline="white", width=5)

    def say(self, text, ok=True):
        self.msg.config(text=text, fg="#1b7f3b" if ok else "#c0261b")

    def on_click(self, e):
        if self.over or self.busy: return
        col = e.x // CELL
        ok, text = validate_move(self.board, col)              # <-- Member 1 validation
        if not ok: return self.say(text, False)
        row = drop_piece(self.board, col, HUMAN)
        self.log_line(f"You: column {col + 1}")
        self.after_move(HUMAN, row, col)

    def after_move(self, who, row, col):
        self.win = winning_cells(self.board, row, col)         # <-- Member 1 win detection (all directions)
        self.draw()
        self.show(self.t_heur, "Board as seen by the AI (AI = +, you = -)\n" + explain(self.board, AI))
        if self.win:
            self.over = True
            self.say("GAME OVER - YOU WIN!" if who == HUMAN else "GAME OVER - AI WINS", who == HUMAN)
        elif is_draw(self.board):
            self.over = True; self.say("GAME OVER - DRAW", True)
        elif who == HUMAN:
            self.busy = True
            self.say("AI is thinking...")
            self.update_idletasks()
            self.after(100, self.ai_move)
        else:
            self.say("Your turn.")

    # ===================== AI turn : Member 4 decision/statistics, Member 3 column scores =====================
    def build_ai_panels(self):
        right = ttk.Frame(self); right.grid(row=1, column=1, sticky="n", padx=(10, 0))
        def box(title, h):
            ttk.Label(right, text=title, font=("Segoe UI", 10, "bold")).pack(anchor="w")
            t = tk.Text(right, width=56, height=h, font=("Consolas", 9), bg="#fbfbfb", wrap="word")
            t.pack(pady=(0, 6)); return t
        self.t_decision = box("AI decision + time + explored nodes (Member 4)", 5)
        self.t_scores = box("Column scores from the search (Member 3)", 9)
        self.t_stats = box("Search statistics: Minimax vs Alpha-Beta (Member 4)", 6)
        self.t_heur = box("Heuristic evaluation of current board (Member 2)", 6)
        self.t_log = box("Game log (Member 1)", 4)

    def show(self, widget, text):
        widget.config(state="normal"); widget.delete("1.0", "end"); widget.insert("end", text)
        widget.config(state="disabled")

    def log_line(self, s):
        self.t_log.config(state="normal"); self.t_log.insert("end", s + "\n"); self.t_log.see("end")
        self.t_log.config(state="disabled")

    def ai_move(self):
        res = choose_move(self.board, self.diff.get(), self.algo.get())
        col = res["col"]
        self.total_nodes += res["stats"].nodes
        self.show(self.t_decision, res["text"])

        rows = ["column   score          meaning"]                               # MEMBER 3 panel
        shown = {c: (v, exact) for c, v, exact in res["scores"]}
        for c in range(COLS):
            if c not in shown:
                rows.append(f"  {c + 1}      (column full)"); continue
            v, exact = shown[c]
            pre = "" if exact else "<= "
            rows.append(f"  {c + 1}      {pre}{v:>+7g}     {describe(v) if exact else 'cut early'}"
                        f"{'   <-- chosen' if c == col else ''}")
        rows.append("\nscore > 50,000 = AI can force a win; < -50,000 = AI loses.\n'<=' = pruned: cannot beat the best column found so far.")
        self.show(self.t_scores, "\n".join(rows))

        s = []                                                                    # MEMBER 4 stats panel
        if self.show_cmp.get():
            r = compare(self.board, self.diff.get()); mm, ab = r["Minimax"], r["Alpha-Beta"]
            s.append(f"Minimax    : {'gave up after ' if mm['gave_up'] else ''}{mm['nodes']:>9,} nodes  {mm['time'] * 1000:8.1f} ms")
            s.append(f"Alpha-Beta : {ab['nodes']:>9,} nodes  {ab['time'] * 1000:8.1f} ms  ({ab['pruned']:,} pruned)")
            s.append(f"Alpha-Beta explored {100 - 100 * ab['nodes'] / mm['nodes']:.1f}% fewer nodes." if not mm["gave_up"]
                     else "Minimax was too slow here - Alpha-Beta still finished.")
        s.append(f"\nTotal nodes explored by the AI this game: {self.total_nodes:,}")
        self.show(self.t_stats, "\n".join(s))

        row = drop_piece(self.board, col, AI)
        self.log_line(f"AI : column {col + 1}")
        self.busy = False
        self.after_move(AI, row, col)

    # ===================== game setup =====================
    def new_game(self):
        self.board, self.over, self.busy, self.total_nodes, self.win = new_board(), False, False, 0, None
        for t in (self.t_decision, self.t_scores, self.t_stats, self.t_heur, self.t_log): self.show(t, "")
        self.draw()
        self.log_line(f"New game - AI: {self.algo.get()}, depth {DIFFICULTY[self.diff.get()]}")
        if self.ai_first.get():
            self.busy = True; self.say("AI is thinking..."); self.update_idletasks()
            self.after(100, self.ai_move)
        else:
            self.say("Your turn.")


if __name__ == "__main__":
    Connect4App().mainloop()
