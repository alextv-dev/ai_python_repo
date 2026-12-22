import tkinter as tk
from tkinter import messagebox
import random

# Виды карт: (код, цвет, символ)
# color: red / black / gold
CARD_TYPES = [
    ("R_M", "red",   "🐭"),   # красная мышь
    ("B_M", "black", "🐭"),   # чёрная мышь
    ("R_H", "red",   "🐴"),   # красный конь
    ("B_H", "black", "🐴"),   # чёрный конь
    ("R_K", "red",   "👑"),   # красная корона
    ("B_K", "black", "👑"),   # чёрная корона
    ("R_C", "red",   "🏰"),   # красный замок
    ("B_C", "black", "🏰"),   # чёрный замок
    ("G_K", "gold",  "👑"),   # золотая корона
    ("G_C", "gold",  "🏰"),   # золотой замок
]

TYPE_INFO = {t[0]: t for t in CARD_TYPES}

# Роль карты: мышь / конь / корона / замок
ROLE = {
    "R_M": "mouse", "B_M": "mouse",
    "R_H": "horse", "B_H": "horse",
    "R_K": "crown", "B_K": "crown",
    "R_C": "castle", "B_C": "castle",
    "G_K": "crown", "G_C": "castle",
}

# Противоположный цвет для мыши
OPPOSITE = {
    "R_M": "B_M", "B_M": "R_M",
    "R_H": "B_H", "B_H": "R_H",
    "R_K": "B_K", "B_K": "R_K",
    "R_C": "B_C", "B_C": "R_C",
}

MAX_WEIGHT = 20
MAX_COMPUTER_ACTIONS = 20   # предохранитель от зацикливания


def make_icon(kind, size=20, bg="#f0f0f0", fg="#333333"):
    img = tk.PhotoImage(width=size, height=size)
    img.put(bg, to=(0, 0, size, size))
    c = size // 2
    if kind == "take":
        img.put(fg, to=(3, 4, 9, 16))
        img.put(fg, to=(9, 6, 15, 18))
        img.put(bg, to=(10, 8, 14, 16))
    elif kind == "discard":
        for y in range(3, size - 6):
            img.put(fg, (c, y))
        for x in range(c - 4, c + 5):
            img.put(fg, (x, size - 6))
        for i in range(4):
            img.put(fg, (c - i, size - 6 - i))
            img.put(fg, (c + i, size - 6 - i))
    elif kind == "merge":
        img.put(fg, (4, 4))
        img.put(fg, (size - 5, size - 5))
        for i in range(5, size - 4):
            img.put(fg, (i, i))
    return img


def merge_result(code1, code2):
    """Возвращает код результата слияния или None."""
    t1, c1, _ = TYPE_INFO[code1]
    t2, c2, _ = TYPE_INFO[code2]
    r1, r2 = ROLE[code1], ROLE[code2]

    # золото нельзя сливать с другими цветами
    if ("gold" in (c1, c2)) and c1 != c2:
        return None

    # мышь + мышь
    if r1 == "mouse" and r2 == "mouse":
        if c1 != c2:
            return None
        return ("R_H" if c1 == "red" else "B_H")

    # мышь + не-мышь (не золотая)
    if r1 == "mouse" and r2 != "mouse" and c2 != "gold":
        return OPPOSITE.get(code2)
    if r2 == "mouse" and r1 != "mouse" and c1 != "gold":
        return OPPOSITE.get(code1)

    # конь + конь
    if r1 == "horse" and r2 == "horse":
        if c1 == c2:
            return "R_K" if c1 == "red" else "B_K"
        if {c1, c2} == {"red", "black"}:
            return "G_K"
        return None

    # корона + корона
    if r1 == "crown" and r2 == "crown":
        # две золотые короны — запрещено
        if c1 == "gold" and c2 == "gold":
            return None
        if c1 == c2:
            return "R_C" if c1 == "red" else "B_C"
        if {c1, c2} == {"red", "black"}:
            return "G_C"
        return None

    return None


def make_deck():
    deck = []
    for code, color, sym in CARD_TYPES:
        if code == "G_K":
            copies = [(code, 2) for _ in range(3)] + [(code, 4)]
        elif code == "G_C":
            copies = [(code, 4) for _ in range(3)] + [(code, 8)]
        else:
            copies = [(code, 1) for _ in range(3)] + [(code, 2)]
        random.shuffle(copies)
        deck.extend(copies)
    random.shuffle(deck)
    return deck


def is_pair(a, b):
    """Пара: Корона + Замок одного цвета (включая золотые)."""
    ra, rb = ROLE[a[0]], ROLE[b[0]]
    if {ra, rb} != {"crown", "castle"}:
        return False
    ca, cb = TYPE_INFO[a[0]][1], TYPE_INFO[b[0]][1]
    return ca == cb

def is_gold_pair_on_table(a, b):
    """Золотая корона + золотой замок — пара, которую можно взять со стола."""
    return {a[0], b[0]} == {"G_K", "G_C"}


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
        self._icons = {}
        self._computer_actions = 0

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
        for _ in range(4):
            for p in range(4):
                self.hands[p].append(deck.pop())
        self.table = [deck.pop() for _ in range(4)]
        self.reserve = deck[:]
        self.deck = []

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
        self.log_msg("Новая игра. Первая раздача: по 4 карты. Ходит: Вы")
        self.update_score()
        self.draw()
        self.begin_turn()

    def next_deal(self):
        self.deal_stage = 2
        for _ in range(5):
            for p in range(4):
                if self.reserve:
                    self.hands[p].append(self.reserve.pop())
        self.log_msg("Вторая раздача: по 5 карт (сколько осталось)")
        self.update_score()
        self.draw()

    def card_weight(self, card):
        return card[1]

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
            tk.Button(self.action_buttons, text="🤝 Взять",
                      command=self.player_take_pair).pack(side="left", padx=2)
        # новая кнопка: золотая пара со стола
        if len(self.selected_table) == 2:
            i, j = sorted(self.selected_table)
            if is_gold_pair_on_table(self.table[i], self.table[j]):
                tk.Button(self.action_buttons, text="🤝 Взять золотую пару",
                          command=lambda: self.take_gold_pair_from_table(0, i, j)).pack(side="left", padx=2)

    def player_take_pair(self):
        if self.selected_hand is None or len(self.selected_table) != 1:
            return
        hc = self.hands[0][self.selected_hand]
        tc = self.table[self.selected_table[0]]
        if is_pair(hc, tc):
            self.take_pair(0, self.selected_hand, self.selected_table[0])
        else:
            self.log_msg("Эти карты не образуют пару")

    def take_gold_pair_from_table(self, player, i, j):
        """Взять золотую пару (G_K + G_C) со стола. Ход остаётся у игрока."""
        a = self.table[i]
        b = self.table[j]
        for idx in sorted([i, j], reverse=True):
            self.table.pop(idx)
        w = self.card_weight(a) + self.card_weight(b)
        self.scores[player] += w
        self.last_pair_player = player
        self.log_msg(
            f"{self.names[player]} берёт золотую пару со стола: "
            f"{self.card_str(a)} + {self.card_str(b)} (+{w})"
        )
        self.selected_hand = None
        self.selected_table = []
        self.draw()
        # ход остаётся у того же игрока
        if self.turn == 0:
            self.player_turn_ui()
        else:
            self.root.after(300, self.computer_move)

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
        w = self.card_weight(card) + self.card_weight(target)
        self.scores[player] += w
        self.last_pair_player = player
        self.log_msg(
            f"{self.names[player]} берёт пару: {self.card_str(card)} + "
            f"{self.card_str(target)} (+{w})"
        )
        self.selected_hand = None
        self.selected_table = []
        self.next_turn()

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

        # предохранитель от зацикливания
        self._computer_actions += 1
        if self._computer_actions > MAX_COMPUTER_ACTIONS:
            self.log_msg(f"{self.names[p]}: слишком много действий подряд — принудительный сброс")
            if hand:
                self.discard(p, random.randrange(len(hand)))
            else:
                self.next_turn()
            return

        # 1) объединение рука + стол (ход перейдёт)
        for i, c in enumerate(hand):
            for j, t in enumerate(self.table):
                res = merge_result(c[0], t[0])
                if res:
                    self.do_merge(p, i, j, res)
                    return

        # 2) взятие пары
        for i, c in enumerate(hand):
            for j, t in enumerate(self.table):
                if is_pair(c, t):
                    self.take_pair(p, i, j)
                    return

        # 2.5) золотая пара на столе — взять, ход остаётся
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                if is_gold_pair_on_table(self.table[i], self.table[j]):
                    self.take_gold_pair_from_table(p, i, j)
                    return

        # 3) объединение двух карт на столе (ход остаётся у компьютера)
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                res = merge_result(self.table[i][0], self.table[j][0])
                if res:
                    self.do_merge_table(i, j, res)
                    return

        # 4) сброс карты
        if hand:
            self.discard(p, random.randrange(len(hand)))
        else:
            self.next_turn()

    def can_merge_available(self):
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                if merge_result(self.table[i][0], self.table[j][0]):
                    return True
        for i, t in enumerate(self.table):
            for c in self.hands[0]:
                if merge_result(t[0], c[0]):
                    return True
        return False

    def player_merge(self):
        if self.selected_hand is not None and len(self.selected_table) == 1:
            hc = self.hands[0][self.selected_hand]
            tc = self.table[self.selected_table[0]]
            res = merge_result(hc[0], tc[0])
            if res:
                self.do_merge(0, self.selected_hand, self.selected_table[0], res)
                return
        if len(self.selected_table) == 2:
            i, j = sorted(self.selected_table)
            res = merge_result(self.table[i][0], self.table[j][0])
            if res:
                self.do_merge_table(i, j, res)
                return
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                res = merge_result(self.table[i][0], self.table[j][0])
                if res:
                    self.do_merge_table(i, j, res)
                    return
        self.log_msg("Нет доступного объединения")

    def do_merge(self, player, hand_idx, table_idx, result_code):
        hc = self.hands[player].pop(hand_idx)
        tc = self.table.pop(table_idx)
        new_w = min(MAX_WEIGHT, hc[1] + tc[1])
        self.table.append((result_code, new_w))
        self.log_msg(
            f"{self.names[player]} объединяет {self.card_str(hc)} + {self.card_str(tc)} "
            f"→ {self.card_str((result_code, new_w))}"
        )
        self.selected_hand = None
        self.selected_table = []
        self.next_turn()

    def do_merge_table(self, i, j, result_code):
        a = self.table[i]
        b = self.table[j]
        for idx in sorted([i, j], reverse=True):
            self.table.pop(idx)
        new_w = min(MAX_WEIGHT, a[1] + b[1])
        self.table.append((result_code, new_w))
        self.log_msg(
            f"Объединение на столе: {self.card_str(a)} + {self.card_str(b)} "
            f"→ {self.card_str((result_code, new_w))}"
        )
        self.selected_hand = None
        self.selected_table = []
        self.draw()
        # ход остаётся у того же игрока
        if self.turn == 0:
            self.player_turn_ui()
        else:
            self.root.after(300, self.computer_move)

    def next_turn(self):
        if all(len(h) == 0 for h in self.hands):
            if self.deal_stage == 1 and self.reserve:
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
                add = sum(self.card_weight(c) for c in self.table)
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
        code, weight = card
        role = ROLE[code]
        color = TYPE_INFO[code][1]
        name = {
            "mouse": "Мышь", "horse": "Конь",
            "crown": "Корона", "castle": "Замок",
        }[role]
        cname = {"red": "Кр", "black": "Ч", "gold": "З"}[color]
        return f"{cname}{name}" + (f"x{weight}" if weight > 1 else "")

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
        code, weight = card
        _, color, sym = TYPE_INFO[code]

        if color == "red":
            fill, sym_color = "#c0392b", "#f1c40f"
        elif color == "black":
            fill, sym_color = "#1c1c1c", "#bdc3c7"
        else:  # gold
            fill, sym_color = "#d4af37", "#000000"

        outline = "#e67e22" if highlight else ("#f1c40f" if table else "#333333")
        width = 3 if (highlight or table) else 2

        self.canvas.create_rectangle(x, y, x + w, y + h, fill=fill,
                                     outline=outline, width=width)
        self.canvas.create_text(x + w // 2, y + h // 2, text=sym,
                                fill=sym_color, font=("TkDefaultFont", 26, "bold"))
        if weight > 1:
            label_color = "#ffffff" if color in ("red", "black") else "#c0392b"
            self.canvas.create_text(x + w - 6, y + 6, text=f"x{weight}",
                                    fill=label_color,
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