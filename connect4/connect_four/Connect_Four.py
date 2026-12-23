import math
import tkinter as tk

ROWS = 6
COLS = 7
CELL_SIZE = 80
RADIUS = 32
TOP_MARGIN = 64

HUMAN = 1
AI = 2
EMPTY = 0

BG_COLOR = "#0f172a"
BOARD_COLOR = "#1d4ed8"
HOLE_COLOR = "#020617"
WIN_RING_COLOR = "#ffffff"
PLAYER_COLORS = {HUMAN: "#ef4444", AI: "#facc15"}
COLUMN_ORDER = [3, 2, 4, 1, 5, 0, 6]


class ConnectFourApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Connect Four")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        self.board = [[EMPTY] * COLS for _ in range(ROWS)]
        self.current_player = HUMAN
        self.game_over = False
        self.ai_thinking = False
        self.hover_col = 3
        self.winning_cells = []
        self.after_id = None

        self.vs_ai = tk.BooleanVar(value=True)
        self.scores = {HUMAN: 0, AI: 0}

        top_bar = tk.Frame(root, bg=BG_COLOR)
        top_bar.pack(pady=(12, 4))

        for text, val in [("Vs Computer (AI)", True), ("2 Players", False)]:
            tk.Radiobutton(
                top_bar,
                text=text,
                variable=self.vs_ai,
                value=val,
                command=self.reset_all,
                font=("Segoe UI", 10, "bold"),
                fg="#f8fafc",
                bg=BG_COLOR,
                selectcolor="#1e293b",
                activebackground=BG_COLOR,
                activeforeground="#f8fafc",
            ).pack(side="left", padx=10)

        self.status_label = tk.Label(
            root,
            text="Your Turn (Red)",
            font=("Segoe UI", 15, "bold"),
            fg=PLAYER_COLORS[HUMAN],
            bg=BG_COLOR,
            pady=2,
        )
        self.status_label.pack()

        self.score_label = tk.Label(
            root,
            text="You (Red): 0   |   AI (Yellow): 0",
            font=("Segoe UI", 11),
            fg="#94a3b8",
            bg=BG_COLOR,
        )
        self.score_label.pack(pady=(0, 6))

        self.canvas = tk.Canvas(
            root,
            width=COLS * CELL_SIZE,
            height=ROWS * CELL_SIZE + TOP_MARGIN,
            bg=BG_COLOR,
            highlightthickness=0,
        )
        self.canvas.pack(padx=16, pady=4)
        self.canvas.bind("<Motion>", self.handle_hover)
        self.canvas.bind("<Button-1>", self.handle_click)

        tk.Button(
            root,
            text="New Round",
            font=("Segoe UI", 11, "bold"),
            bg="#1e293b",
            fg="#f8fafc",
            activebackground="#334155",
            activeforeground="#ffffff",
            relief="flat",
            padx=20,
            pady=7,
            cursor="hand2",
            command=self.reset_board,
        ).pack(pady=(6, 16))

        self.draw_board()

    def update_score_text(self):
        p1 = "You (Red)" if self.vs_ai.get() else "Red"
        p2 = "AI (Yellow)" if self.vs_ai.get() else "Yellow"
        self.score_label.config(text=f"{p1}: {self.scores[HUMAN]}   |   {p2}: {self.scores[AI]}")

    def draw_board(self):
        self.canvas.delete("all")

        # Draw hover preview disc at top
        if not self.game_over and not self.ai_thinking and 0 <= self.hover_col < COLS:
            hx = self.hover_col * CELL_SIZE + CELL_SIZE // 2
            hy = TOP_MARGIN // 2
            self.canvas.create_oval(
                hx - RADIUS + 4,
                hy - RADIUS + 4,
                hx + RADIUS - 4,
                hy + RADIUS - 4,
                fill=PLAYER_COLORS[self.current_player],
                outline="",
            )

        # Draw board background
        self.canvas.create_rectangle(
            0,
            TOP_MARGIN,
            COLS * CELL_SIZE,
            ROWS * CELL_SIZE + TOP_MARGIN,
            fill=BOARD_COLOR,
            outline="",
        )

        win_set = set(self.winning_cells)
        for r in range(ROWS):
            for c in range(COLS):
                cx = c * CELL_SIZE + CELL_SIZE // 2
                cy = TOP_MARGIN + r * CELL_SIZE + CELL_SIZE // 2
                piece = self.board[r][c]
                fill = HOLE_COLOR if piece == EMPTY else PLAYER_COLORS[piece]
                outline = WIN_RING_COLOR if (r, c) in win_set else "#1e40af"
                width = 4 if (r, c) in win_set else 2
                self.canvas.create_oval(
                    cx - RADIUS,
                    cy - RADIUS,
                    cx + RADIUS,
                    cy + RADIUS,
                    fill=fill,
                    outline=outline,
                    width=width,
                )

    def handle_hover(self, event):
        col = event.x // CELL_SIZE
        if 0 <= col < COLS and col != self.hover_col:
            self.hover_col = col
            if not self.game_over and not self.ai_thinking:
                self.draw_board()

    def handle_click(self, event):
        if self.game_over or self.ai_thinking:
            return
        if self.vs_ai.get() and self.current_player == AI:
            return

        col = event.x // CELL_SIZE
        if not (0 <= col < COLS):
            return

        if self.drop_piece(col, self.current_player):
            if not self.game_over and self.vs_ai.get() and self.current_player == AI:
                self.ai_thinking = True
                self.draw_board()
                self.after_id = self.root.after(260, self.make_ai_move)

    def drop_piece(self, col: int, player: int) -> bool:
        row = self.get_open_row(self.board, col)
        if row is None:
            return False

        self.board[row][col] = player
        win_line = self.find_winning_line(self.board, player)

        if win_line:
            self.winning_cells = win_line
            self.game_over = True
            self.ai_thinking = False
            self.scores[player] += 1
            self.update_score_text()
            self.draw_board()
            if player == HUMAN:
                msg = "You Win! (Red)" if self.vs_ai.get() else "Red Wins!"
            else:
                msg = "AI Wins! (Yellow)" if self.vs_ai.get() else "Yellow Wins!"
            self.status_label.config(text=msg, fg=PLAYER_COLORS[player])
            return True

        if self.is_draw(self.board):
            self.game_over = True
            self.ai_thinking = False
            self.draw_board()
            self.status_label.config(text="It's a Draw!", fg="#cbd5e1")
            return True

        self.current_player = AI if player == HUMAN else HUMAN
        if self.current_player == HUMAN:
            label = "Your Turn (Red)" if self.vs_ai.get() else "Red's Turn"
        else:
            label = "AI Thinking..." if self.vs_ai.get() else "Yellow's Turn"
        self.status_label.config(text=label, fg=PLAYER_COLORS[self.current_player])
        self.draw_board()
        return True

    def make_ai_move(self):
        self.after_id = None
        if self.game_over:
            self.ai_thinking = False
            return
        col, _ = self.minimax(self.board, 5, -math.inf, math.inf, True)
        self.ai_thinking = False
        if col is not None:
            self.drop_piece(col, AI)

    @staticmethod
    def get_open_row(board, col: int):
        for r in range(ROWS - 1, -1, -1):
            if board[r][col] == EMPTY:
                return r
        return None

    @staticmethod
    def get_valid_columns(board) -> list:
        return [c for c in COLUMN_ORDER if board[0][c] == EMPTY]

    @staticmethod
    def is_draw(board) -> bool:
        return all(board[0][c] != EMPTY for c in range(COLS))

    @staticmethod
    def find_winning_line(board, player: int) -> list:
        for r in range(ROWS):
            for c in range(COLS - 3):
                cells = [(r, c + i) for i in range(4)]
                if all(board[rr][cc] == player for rr, cc in cells):
                    return cells
        for r in range(ROWS - 3):
            for c in range(COLS):
                cells = [(r + i, c) for i in range(4)]
                if all(board[rr][cc] == player for rr, cc in cells):
                    return cells
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                cells = [(r + i, c + i) for i in range(4)]
                if all(board[rr][cc] == player for rr, cc in cells):
                    return cells
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                cells = [(r - i, c + i) for i in range(4)]
                if all(board[rr][cc] == player for rr, cc in cells):
                    return cells
        return []

    def evaluate_window(self, window: list, player: int) -> int:
        opp = HUMAN if player == AI else AI
        p_cnt = window.count(player)
        o_cnt = window.count(opp)
        e_cnt = window.count(EMPTY)

        if p_cnt == 4:
            return 100
        if p_cnt == 3 and e_cnt == 1:
            return 6
        if p_cnt == 2 and e_cnt == 2:
            return 2
        if o_cnt == 3 and e_cnt == 1:
            return -8
        return 0

    def score_position(self, board, player: int) -> int:
        score = sum(4 for r in range(ROWS) if board[r][COLS // 2] == player)

        for r in range(ROWS):
            for c in range(COLS - 3):
                score += self.evaluate_window([board[r][c + i] for i in range(4)], player)
        for r in range(ROWS - 3):
            for c in range(COLS):
                score += self.evaluate_window([board[r + i][c] for i in range(4)], player)
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                score += self.evaluate_window([board[r + i][c + i] for i in range(4)], player)
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                score += self.evaluate_window([board[r - i][c + i] for i in range(4)], player)
        return score

    def minimax(self, board, depth: int, alpha: float, beta: float, maximizing: bool):
        valid_cols = self.get_valid_columns(board)
        ai_won = bool(self.find_winning_line(board, AI))
        human_won = bool(self.find_winning_line(board, HUMAN))

        if depth == 0 or ai_won or human_won or not valid_cols:
            if ai_won:
                return None, 1_000_000 + depth
            if human_won:
                return None, -1_000_000 - depth
            if not valid_cols:
                return None, 0
            return None, self.score_position(board, AI)

        best_col = valid_cols[0]
        if maximizing:
            value = -math.inf
            for col in valid_cols:
                row = self.get_open_row(board, col)
                temp = [r[:] for r in board]
                temp[row][col] = AI
                new_score = self.minimax(temp, depth - 1, alpha, beta, False)[1]
                if new_score > value:
                    value = new_score
                    best_col = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return best_col, value

        value = math.inf
        for col in valid_cols:
            row = self.get_open_row(board, col)
            temp = [r[:] for r in board]
            temp[row][col] = HUMAN
            new_score = self.minimax(temp, depth - 1, alpha, beta, True)[1]
            if new_score < value:
                value = new_score
                best_col = col
            beta = min(beta, value)
            if alpha >= beta:
                break
        return best_col, value

    def reset_board(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.board = [[EMPTY] * COLS for _ in range(ROWS)]
        self.current_player = HUMAN
        self.game_over = False
        self.ai_thinking = False
        self.winning_cells = []
        label = "Your Turn (Red)" if self.vs_ai.get() else "Red's Turn"
        self.status_label.config(text=label, fg=PLAYER_COLORS[HUMAN])
        self.draw_board()

    def reset_all(self):
        self.scores = {HUMAN: 0, AI: 0}
        self.update_score_text()
        self.reset_board()


if __name__ == "__main__":
    window = tk.Tk()
    ConnectFourApp(window)
    window.mainloop()
