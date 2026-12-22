import tkinter as tk
from tkinter import messagebox
import random
import math

# Ранги и их описание: (символ-эмодзи для лога, фон, [веса])
RANKS = {
    1:  ("coin_silver", "white",  [1, 1, 1, 2]),
    2:  ("coin_gold",   "white",  [1, 1, 1, 2]),
    3:  ("leaf1",       "white",  [1, 1, 1, 2]),
    4:  ("star_silver", "white",  [1, 1, 1, 2]),
    5:  ("star_gold",   "white",  [1, 1, 1, 2]),
    6:  ("leaf2",       "white",  [1, 1, 1, 2]),
    7:  ("heart_black", "silver", [2, 2, 2, 4]),
    8:  ("heart_white", "gold",   [4, 4, 4, 8]),
    9:  ("leaf3",       "white",  [1, 1, 1, 2]),
    10: ("star2",       "white",  [1, 1, 1, 2]),
    0:  ("snake_blue",  "white",  [1, 1, 1, 2]),
    -10:("snake_red",   "white",  [1, 1, 1, 2]),
    15: ("star3",       "white",  [1, 1, 1, 2]),
}

RANK_BG = {
    "white":  "#f5f5f5",
    "silver": "#bdc3c7",
    "gold":   "#d4af37",
}

MAX_WEIGHT = 32


def make_deck():
    deck = []
    for rank, (sym, bg, weights) in RANKS.items():
        for w in weights:
            deck.append((rank, w))
    random.shuffle(deck)
    return deck


def merge_result(card1, card2):
    r1, _ = card1
    r2, _ = card2
    if {r1, r2} == {-10, 15}:
        return 5
    if {r1, r2} == {-10, 10}:
        return 0
    if 0 <= r1 <= 10 and 0 <= r2 <= 10 and r1 + r2 <= 10:
        return r1 + r2
    return None


def is_pair(card1, card2):
    return card1[0] + card2[0] == 15


def make_card_icon(kind, size=28, bg="#f5f5f5"):
    """Пиксельная иконка символа карты."""
    img = tk.PhotoImage(width=size, height=size)
    img.put(bg, to=(0, 0, size, size))
    c = size // 2

    def dot(x, y, color):
        if 0 <= x < size and 0 <= y < size:
            img.put(color, (x, y))

    def circle(cx, cy, r, color, filled=True):
        for y in range(size):
            for x in range(size):
                dx, dy = x - cx, y - cy
                d2 = dx * dx + dy * dy
                if filled and d2 <= r * r:
                    dot(x, y, color)
                elif not filled and r * r < d2 <= (r + 1) * (r + 1):
                    dot(x, y, color)

    def star(cx, cy, r, color):
        for a in range(0, 360, 72):
            ang = math.radians(a - 90)
            for t in range(r + 1):
                dot(int(cx + t * math.cos(ang)), int(cy + t * math.sin(ang)), color)

    if kind in ("coin_silver", "coin_gold"):
        col = "#bdc3c7" if kind == "coin_silver" else "#d4af37"
        edge = "#7f8c8d" if kind == "coin_silver" else "#9a7d0a"
        circle(c, c, size // 2 - 2, col)
        circle(c, c, size // 2 - 1, edge, filled=False)
        # блик
        for i in range(3):
            dot(c - 3 + i, c - 4, "#ffffff")

    elif kind in ("leaf1", "leaf2", "leaf3"):
        col = "#27ae60"
        count = {"leaf1": 1, "leaf2": 2, "leaf3": 3}[kind]
        for k in range(count):
            ox = c + int((k - (count - 1) / 2) * 7)
            for y in range(size):
                for x in range(size):
                    dx, dy = x - ox, y - c
                    if abs(dx) + abs(dy) <= 5:
                        dot(x, y, col)
            dot(ox, c - 6, "#145a32")

    elif kind in ("star_silver", "star_gold", "star2", "star3"):
        col = "#bdc3c7" if kind == "star_silver" else "#d4af37"
        count = {"star_silver": 1, "star_gold": 1, "star2": 2, "star3": 3}[kind]
        for k in range(count):
            ox = c + int((k - (count - 1) / 2) * 7)
            star(ox, c, 5, col)

    elif kind in ("heart_black", "heart_white"):
        col = "#000000" if kind == "heart_black" else "#ffffff"
        edge = "#ffffff" if kind == "heart_black" else "#000000"
        for y in range(size):
            for x in range(size):
                dx, dy = x - c, y - c
                left = (x - (c - 4)) ** 2 + (y - (c - 3)) ** 2 <= 16
                right = (x - (c + 4)) ** 2 + (y - (c - 3)) ** 2 <= 16
                bottom = (dy > 0) and (abs(dx) + dy <= 9)
                if left or right or bottom:
                    dot(x, y, col)
        # контур
        for y in range(size):
            for x in range(size):
                left = (x - (c - 4)) ** 2 + (y - (c - 3)) ** 2
                right = (x - (c + 4)) ** 2 + (y - (c - 3)) ** 2
                if 16 < left <= 25 or 16 < right <= 25:
                    dot(x, y, edge)

    elif kind == "snake_blue":
        col = "#2980b9"
        r = size // 3
        for a in range(0, 360, 12):
            ang = math.radians(a)
            dot(int(c + r * math.cos(ang)), int(c + r * math.sin(ang)), col)
        dot(c, c - r, "#1a5276")
        dot(c + 1, c - r, "#1a5276")

    elif kind == "snake_red":
        col = "#c0392b"
        for y in range(c - size // 4, c + size // 3):
            dot(c, y, col)
        dot(c - 1, c + size // 3, "#7b241c")
        dot(c + 1, c + size // 3, "#7b241c")

    return img


class CardsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Карточная игра — нестандартная колода")

        self.names = ["Вы", "Нанди", "Триджата", "Нарада"]
        self.scores = [0, 0, 0, 0]
        self.hands = [[], [], [], []]
        self.table = []
        self.turn = 0
        self.phase = "play"
        self.selected_hand = None
        self.selected_table = []
        self.last_pair_player = None
        self.reserve = []
        self.deal_stage = 1
        self._computer_actions = 0
        self._card_icons = {}

        top = tk.Frame(root, padx=8, pady=6)
        top.pack(fill="x")
        self.info = tk.Label(top, text="", font=("TkDefaultFont", 11, "bold"))
        self.info.pack(side="left")
        self.score_label = tk.Label(top, text="", font=("TkDefaultFont", 11))
        self.score_label.pack(side="right")
        tk.Button(top, text="Новая игра", command=self.new_game).pack(side="right", padx=6)

        mid = tk.Frame(root, padx=8, pady=4)
        mid.pack(fill="x")
        self.action_label = tk.Label(mid, text="", fg="#333333")
        self.action_label.pack(side="left")
        self.action_buttons = tk.Frame(mid)
        self.action_buttons.pack(side="left", padx=8)

        self.canvas = tk.Canvas(root, bg="#1e5c3a", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.canvas.bind("<Button-1>", self.on_click)

        self.log = tk.Text(root, height=6, state="disabled", font=("TkDefaultFont", 9))
        self.log.pack(fill="x", padx=8, pady=(0, 8))

        self.deal()

    # ---------- Утилиты ----------
    def log_msg(self, text):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def update_score(self):
        self.score_label.config(
            text="   |   ".join(f"{self.names[i]}: {self.scores[i]}" for i in range(4))
        )

    def set_actions(self, label, buttons):
        self.action_label.config(text=label)
        for w in self.action_buttons.winfo_children():
            w.destroy()
        for text, cmd in buttons:
            tk.Button(self.action_buttons, text=text, command=cmd).pack(side="left", padx=2)

    def new_game(self):
        if not messagebox.askyesno("Новая игра", "Начать заново? Текущая партия будет потеряна."):
            return
        self.deal()

    # ---------- Раздача ----------
    def deal(self):
        deck = make_deck()
        self.hands = [[], [], [], []]
        self.table = []
        self.reserve = deck[:]

        self.scores = [0, 0, 0, 0]
        self.turn = 0
        self.phase = "play"
        self.deal_stage = 1
        self.selected_hand = None
        self.selected_table = []
        self.last_pair_player = None

        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")

        # Этап 1: по 4 на руки, 4 на стол
        for _ in range(4):
            for p in range(4):
                self.hands[p].append(self.reserve.pop())
        self.table = [self.reserve.pop() for _ in range(4)]
        self.log_msg("Этап 1: по 4 карты на руки, 4 на стол. Ходит: Вы")
        self.update_score()
        self.draw()
        self.begin_turn()

    def next_deal(self):
        self.deal_stage += 1
        for _ in range(4):
            for p in range(4):
                if self.reserve:
                    self.hands[p].append(self.reserve.pop())
        self.log_msg(f"Этап {self.deal_stage}: по 4 карты из остатка")
        self.update_score()
        self.draw()

    # ---------- Ход ----------
    def begin_turn(self):
        self.selected_hand = None
        self.selected_table = []

        if all(len(h) == 0 for h in self.hands):
            self.finish()
            return
        while len(self.hands[self.turn]) == 0:
            self.turn = (self.turn + 1) % 4
        self.info.config(text=f"Ход: {self.names[self.turn]}")
        self.update_score()
        self.draw()

        if self.turn == 0:
            self.player_turn_ui()
        else:
            self.set_actions(f"{self.names[self.turn]} думает…", [])
            self._computer_actions = 0
            self.root.after(500, self.computer_move)

    def player_turn_ui(self):
        for w in self.action_buttons.winfo_children():
            w.destroy()
        self.action_label.config(text="Выберите действие:")
        tk.Button(self.action_buttons, text="🗑 Сбросить",
                  command=self.player_discard).pack(side="left", padx=2)
        if self.can_merge_available():
            tk.Button(self.action_buttons, text="🔗 Объединить",
                      command=self.player_merge).pack(side="left", padx=2)
        if self.selected_hand is not None and len(self.selected_table) == 1:
            tk.Button(self.action_buttons, text="🤝 Взять пару",
                      command=self.player_take_pair).pack(side="left", padx=2)
        if len(self.selected_table) == 2:
            i, j = sorted(self.selected_table)
            if is_pair(self.table[i], self.table[j]):
                tk.Button(self.action_buttons, text="🤝 Взять пару со стола",
                          command=lambda: self.take_pair_from_table(0, i, j)).pack(side="left", padx=2)

    def player_take_pair(self):
        if self.selected_hand is None or len(self.selected_table) != 1:
            return
        hc = self.hands[0][self.selected_hand]
        tc = self.table[self.selected_table[0]]
        if is_pair(hc, tc):
            self.take_pair(0, self.selected_hand, self.selected_table[0])
        else:
            self.log_msg("Эти карты не образуют пару")

    def on_click(self, event):
        if self.phase != "play" or self.turn != 0:
            return
        changed = False
        idx = self.card_at(event.x, event.y, self.hands[0], bottom=True)
        if idx is not None:
            self.selected_hand = None if self.selected_hand == idx else idx
            changed = True
        tidx = self.table_card_at(event.x, event.y)
        if tidx is not None:
            if tidx in self.selected_table:
                self.selected_table.remove(tidx)
                changed = True
            else:
                total = (1 if self.selected_hand is not None else 0) + len(self.selected_table)
                if len(self.selected_table) < 2 and total < 2:
                    self.selected_table.append(tidx)
                    changed = True
        if changed:
            self.draw()
            self.player_turn_ui()

    def player_discard(self):
        if self.selected_hand is None:
            self.log_msg("Сначала выберите карту в руке")
            return
        self.discard(0, self.selected_hand)

    def take_pair(self, player, hand_idx, table_idx):
        card = self.hands[player].pop(hand_idx)
        target = self.table.pop(table_idx)
        w = card[1] + target[1]
        self.scores[player] += w
        self.last_pair_player = player
        self.log_msg(
            f"{self.names[player]} берёт пару: {self.card_str(card)} + "
            f"{self.card_str(target)} (+{w})"
        )
        self.selected_hand = None
        self.selected_table = []
        self.next_turn()

    def take_pair_from_table(self, player, i, j):
        a = self.table[i]
        b = self.table[j]
        for idx in sorted([i, j], reverse=True):
            self.table.pop(idx)
        w = a[1] + b[1]
        self.scores[player] += w
        self.last_pair_player = player
        self.log_msg(
            f"{self.names[player]} берёт пару со стола: {self.card_str(a)} + "
            f"{self.card_str(b)} (+{w})"
        )
        self.selected_hand = None
        self.selected_table = []
        self.draw()
        if self.turn == 0:
            self.player_turn_ui()
        else:
            self.root.after(300, self.computer_move)

    def discard(self, player, hand_idx):
        card = self.hands[player].pop(hand_idx)
        self.table.append(card)
        self.log_msg(f"{self.names[player]} кладёт на стол: {self.card_str(card)}")
        self.selected_hand = None
        self.selected_table = []
        self.next_turn()

    def computer_move(self):
        p = self.turn
        hand = self.hands[p]

        self._computer_actions += 1
        if self._computer_actions > 20:
            self.log_msg(f"{self.names[p]}: слишком много действий — принудительный сброс")
            if hand:
                self.discard(p, random.randrange(len(hand)))
            else:
                self.next_turn()
            return

        for i, c in enumerate(hand):
            for j, t in enumerate(self.table):
                res = merge_result(c, t)
                if res is not None:
                    self.do_merge(p, i, j, res)
                    return

        for i, c in enumerate(hand):
            for j, t in enumerate(self.table):
                if is_pair(c, t):
                    self.take_pair(p, i, j)
                    return

        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                if is_pair(self.table[i], self.table[j]):
                    self.take_pair_from_table(p, i, j)
                    return

        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                res = merge_result(self.table[i], self.table[j])
                if res is not None:
                    self.do_merge_table(i, j, res)
                    return

        if hand:
            self.discard(p, random.randrange(len(hand)))
        else:
            self.next_turn()

    def can_merge_available(self):
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                if merge_result(self.table[i], self.table[j]) is not None:
                    return True
        for t in self.table:
            for c in self.hands[0]:
                if merge_result(t, c) is not None:
                    return True
        return False

    def player_merge(self):
        if self.selected_hand is not None and len(self.selected_table) == 1:
            hc = self.hands[0][self.selected_hand]
            tc = self.table[self.selected_table[0]]
            res = merge_result(hc, tc)
            if res is not None:
                self.do_merge(0, self.selected_hand, self.selected_table[0], res)
                return
        if len(self.selected_table) == 2:
            i, j = sorted(self.selected_table)
            res = merge_result(self.table[i], self.table[j])
            if res is not None:
                self.do_merge_table(i, j, res)
                return
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                res = merge_result(self.table[i], self.table[j])
                if res is not None:
                    self.do_merge_table(i, j, res)
                    return
        self.log_msg("Нет доступного объединения")

    def do_merge(self, player, hand_idx, table_idx, result_rank):
        hc = self.hands[player].pop(hand_idx)
        tc = self.table.pop(table_idx)
        new_w = min(MAX_WEIGHT, hc[1] + tc[1])
        self.table.append((result_rank, new_w))
        self.log_msg(
            f"{self.names[player]} объединяет {self.card_str(hc)} + {self.card_str(tc)} "
            f"→ {self.card_str((result_rank, new_w))}"
        )
        self.selected_hand = None
        self.selected_table = []
        self.next_turn()

    def do_merge_table(self, i, j, result_rank):
        a = self.table[i]
        b = self.table[j]
        for idx in sorted([i, j], reverse=True):
            self.table.pop(idx)
        new_w = min(MAX_WEIGHT, a[1] + b[1])
        self.table.append((result_rank, new_w))
        self.log_msg(
            f"Объединение на столе: {self.card_str(a)} + {self.card_str(b)} "
            f"→ {self.card_str((result_rank, new_w))}"
        )
        self.selected_hand = None
        self.selected_table = []
        self.draw()
        if self.turn == 0:
            self.player_turn_ui()
        else:
            self.root.after(300, self.computer_move)

    def next_turn(self):
        if all(len(h) == 0 for h in self.hands):
            if self.deal_stage < 3 and self.reserve:
                self.next_deal()
            else:
                self.finish()
                return
        self.turn = (self.turn + 1) % 4
        self.begin_turn()

    def finish(self):
        self.phase = "over"
        if self.table:
            if self.last_pair_player is not None:
                p = self.last_pair_player
                add = sum(c[1] for c in self.table)
                self.scores[p] += add
                self.log_msg(
                    f"Остаток стола ({len(self.table)} карт, вес {add}) уходит {self.names[p]}"
                )
            self.table = []
            self.draw()
        best = max(self.scores)
        winners = [self.names[i] for i in range(4) if self.scores[i] == best]
        msg = "Игра окончена!\n" + "\n".join(
            f"{self.names[i]}: {self.scores[i]}" for i in range(4)
        ) + f"\n\nПобедитель: {', '.join(winners)}"
        messagebox.showinfo("Итог", msg)
        self.set_actions("", [("Новая игра", self.deal)])

    # ---------- Отрисовка ----------
    def card_str(self, card):
        rank, weight = card
        return f"R{rank}" + (f"x{weight}" if weight > 1 else "")

    def draw(self):
        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), 800)
        h = max(self.canvas.winfo_height(), 520)
        cw, ch = 70, 100

        self.canvas.create_text(w // 2, 20, text=f"{self.names[1]} (карт: {len(self.hands[1])})",
                                fill="white", font=("TkDefaultFont", 10, "bold"))
        self.canvas.create_text(20, h // 2, text=f"{self.names[2]} ({len(self.hands[2])})",
                                fill="white", font=("TkDefaultFont", 10, "bold"), angle=90)
        self.canvas.create_text(w - 20, h // 2, text=f"{self.names[3]} ({len(self.hands[3])})",
                                fill="white", font=("TkDefaultFont", 10, "bold"), angle=270)
        self.canvas.create_text(w // 2, h - 20, text=f"{self.names[0]} (карт: {len(self.hands[0])})",
                                fill="white", font=("TkDefaultFont", 10, "bold"))

        n = len(self.table)
        if n:
            tw = n * (cw + 8)
            x0 = (w - tw) // 2
            y0 = h // 2 - ch // 2
            for k, card in enumerate(self.table):
                self.draw_card(x0 + k * (cw + 8), y0, card, cw, ch,
                               highlight=(k in self.selected_table), table=True)

        for p, (px, py, horiz) in {
            1: (w // 2 - len(self.hands[1]) * 12, 40, True),
            2: (50, h // 2 - len(self.hands[2]) * 10, False),
            3: (w - 80, h // 2 - len(self.hands[3]) * 10, False),
        }.items():
            cnt = len(self.hands[p])
            for k in range(cnt):
                if horiz:
                    self.draw_back(px + k * 24, py, 20, 30)
                else:
                    self.draw_back(px, py + k * 20, 30, 20)

        hand = self.hands[0]
        n = len(hand)
        if n:
            total_w = n * (cw + 4)
            x0 = (w - total_w) // 2
            y0 = h - ch - 30
            for k, card in enumerate(hand):
                cx = x0 + k * (cw + 4)
                self.draw_card(cx, y0, card, cw, ch,
                               highlight=(self.selected_hand == k))

    def draw_card(self, x, y, card, w, h, highlight=False, table=False):
        rank, weight = card
        kind, bg_name, _ = RANKS[rank]
        fill = RANK_BG.get(bg_name, "#f5f5f5")

        outline = "#e67e22" if highlight else ("#f1c40f" if table else "#333333")
        width = 3 if (highlight or table) else 2

        self.canvas.create_rectangle(x, y, x + w, y + h, fill=fill,
                                     outline=outline, width=width)

        # иконка по центру
        key = (rank, fill)
        if key not in self._card_icons:
            self._card_icons[key] = make_card_icon(kind, 28, fill)
        self.canvas.create_image(x + w // 2, y + h // 2 + 6, image=self._card_icons[key])

        # ранг в левом верхнем углу на подложке
        self.canvas.create_rectangle(x + 3, y + 3, x + 25, y + 21,
                                     fill="#ffffff", outline="#333333", width=1)
        self.canvas.create_text(x + 14, y + 12, text=str(rank),
                                fill="#000000", font=("TkDefaultFont", 11, "bold"))

        if weight > 1:
            self.canvas.create_text(x + w - 6, y + 6, text=f"x{weight}",
                                    fill="#c0392b",
                                    font=("TkDefaultFont", 10, "bold"),
                                    anchor="ne")

    def draw_back(self, x, y, w, h):
        self.canvas.create_rectangle(x, y, x + w, y + h, fill="#2c3e50",
                                     outline="#1a252f", width=1)

    def card_at(self, x, y, hand, bottom=False):
        if not hand:
            return None
        w = max(self.canvas.winfo_width(), 800)
        h = max(self.canvas.winfo_height(), 520)
        cw, ch = 70, 100
        n = len(hand)
        total_w = n * (cw + 4)
        x0 = (w - total_w) // 2
        y0 = h - ch - 30
        for k in range(n):
            cx = x0 + k * (cw + 4)
            if cx <= x <= cx + cw and y0 <= y <= y0 + ch:
                return k
        return None

    def table_card_at(self, x, y):
        w = max(self.canvas.winfo_width(), 800)
        h = max(self.canvas.winfo_height(), 520)
        cw, ch = 70, 100
        n = len(self.table)
        if not n:
            return None
        tw = n * (cw + 8)
        x0 = (w - tw) // 2
        y0 = h // 2 - ch // 2
        for k in range(n):
            cx = x0 + k * (cw + 8)
            if cx <= x <= cx + cw and y0 <= y <= y0 + ch:
                return k
        return None


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x680")
    app = CardsApp(root)
    root.bind("<Configure>", lambda e: app.draw() if e.widget is root else None)
    root.mainloop()