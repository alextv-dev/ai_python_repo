import tkinter as tk
from tkinter import messagebox
import random

RANKS = {
    0:  ("🐍", "blue",   [1, 1, 1, 2]),
    1:  ("🥈", "silver", [1, 1, 1, 2]),
    2:  ("🥇", "gold",   [1, 1, 1, 2]),
    3:  ("🍃", "green",  [1, 1, 1, 2]),
    4:  ("⭐", "silver", [1, 1, 1, 2]),
    5:  ("🌟", "gold",   [1, 1, 1, 2]),
    6:  ("🍃🍃", "green", [1, 1, 1, 2]),
    7:  ("🖤", "silver", [2, 2, 2, 4]),
    8:  ("👑", "gold",   [4, 4, 4, 8]),
    9:  ("🍃🍃🍃", "green", [1, 1, 1, 2]),
    10: ("⭐⭐", "gold",  [1, 1, 1, 2]),
    -10:("🐍", "red",    [1, 1, 1, 2]),
    15: ("⭐⭐⭐", "gold", [1, 1, 1, 2]),
}

RANK_BG = {
    "white":  "#f5f5f5",
    "silver": "#bdc3c7",
    "gold":   "#d4af37",
    "green":  "#a9dfbf",
    "blue":   "#aed6f1",
    "red":    "#f5b7b1",
}

SYMBOL_LAYOUT = {
    6:  [(-8, -8, "🍃"), (8, 8, "🍃")],
    9:  [(0, -12, "🍃"), (-10, 8, "🍃"), (10, 8, "🍃")],
    10: [(-8, -8, "⭐"), (8, 8, "⭐")],
    15: [(0, -12, "⭐"), (-10, 8, "⭐"), (10, 8, "⭐")],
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
    s = r1 + r2
    if 0 <= s <= 10:
        return s
    return None


def merge3_result(card1, card2, card3):
    ranks = [card1[0], card2[0], card3[0]]
    if ranks.count(-10) != 1:
        return None
    s = sum(ranks)
    if 0 <= s <= 10:
        return s
    return None


def is_pair(card1, card2):
    return card1[0] + card2[0] == 15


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

        self._anim_queue = []
        self._anim_running = False
        self.anim_delay = 450
        self.anim_pause = 250

        top = tk.Frame(root, padx=8, pady=6)
        top.pack(fill="x")
        self.info = tk.Label(top, text="", font=("TkDefaultFont", 11, "bold"))
        self.info.pack(side="left")
        self.score_label = tk.Label(top, text="", font=("TkDefaultFont", 11))
        self.score_label.pack(side="right")
        tk.Button(top, text="Новая игра", command=self.new_game).pack(side="right", padx=6)

        tk.Button(top, text="Применить", command=self.apply_anim_settings).pack(side="right", padx=4)
        self.pause_var = tk.StringVar(value=str(self.anim_pause))
        tk.Entry(top, textvariable=self.pause_var, width=5).pack(side="right")
        tk.Label(top, text="Пауза:").pack(side="right", padx=(8, 2))
        self.delay_var = tk.StringVar(value=str(self.anim_delay))
        tk.Entry(top, textvariable=self.delay_var, width=5).pack(side="right")
        tk.Label(top, text="Шаг:").pack(side="right", padx=(8, 2))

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

    def apply_anim_settings(self):
        try:
            self.anim_delay = max(50, int(self.delay_var.get()))
            self.anim_pause = max(0, int(self.pause_var.get()))
            self.log_msg(f"Скорость: пауза {self.anim_pause} мс, шаг {self.anim_delay} мс")
        except ValueError:
            self.log_msg("Скорость: введите целые числа")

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
        self._anim_queue = []
        self._anim_running = False
        self._computer_actions = 0

        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")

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
            self.root.after(self.anim_pause, self.computer_move)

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
        if self._anim_running:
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
                max_total = 3  # допускаем до 3 карт (для тройного слияния)
                if len(self.selected_table) < 3 and total < max_total:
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
            self.root.after(self.anim_pause, self.computer_move)

    def discard(self, player, hand_idx):
        card = self.hands[player].pop(hand_idx)
        self.table.append(card)
        self.log_msg(f"{self.names[player]} кладёт на стол: {self.card_str(card)}")
        self.selected_hand = None
        self.selected_table = []
        self.next_turn()

    # ---------- Анимация компьютера ----------
    def _schedule_steps(self, steps, delay=None):
        if delay is None:
            delay = self.anim_delay
        self._anim_queue = list(steps)
        self._anim_running = True
        self.root.after(self.anim_pause, lambda: self._run_next_step(delay))

    def _run_next_step(self, delay):
        if not self._anim_queue:
            self._anim_running = False
            return
        step = self._anim_queue.pop(0)
        step()
        self.draw()
        if self._anim_queue:
            self.root.after(delay, lambda: self._run_next_step(delay))
        else:
            self._anim_running = False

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

        # тройные: 2 на столе + 1 в руке
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                for hi, c in enumerate(hand):
                    res = merge3_result(c, self.table[i], self.table[j])
                    if res is not None:
                        self._anim_merge3_hand(p, hi, i, j, res)
                        return

        # тройные: 3 на столе
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                for k in range(j + 1, len(self.table)):
                    res = merge3_result(self.table[i], self.table[j], self.table[k])
                    if res is not None:
                        self._anim_merge3_table(p, i, j, k, res)
                        return

        # двойные: рука + стол
        for i, c in enumerate(hand):
            for j, t in enumerate(self.table):
                res = merge_result(c, t)
                if res is not None:
                    self._anim_merge_hand(p, i, j, res)
                    return

        # двойные: стол + стол
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                res = merge_result(self.table[i], self.table[j])
                if res is not None:
                    self._anim_merge_table(p, i, j, res)
                    return

        # пары: рука + стол
        for i, c in enumerate(hand):
            for j, t in enumerate(self.table):
                if is_pair(c, t):
                    self._anim_take_pair_hand(p, i, j)
                    return

        # пары: стол + стол
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                if is_pair(self.table[i], self.table[j]):
                    self._anim_take_pair_table(p, i, j)
                    return

        # сброс
        if hand:
            self.discard(p, random.randrange(len(hand)))
        else:
            self.next_turn()

    # --- двойные анимации (как раньше) ---
    def _anim_merge_hand(self, player, hand_idx, table_idx, result_rank):
        hand_card = self.hands[player].pop(hand_idx)
        w = min(MAX_WEIGHT, hand_card[1] + self.table[table_idx][1])
        result_card = (result_rank, w)

        def step_show():
            self.table.append(hand_card)
            self.selected_table = [len(self.table) - 1]
            self.log_msg(f"{self.names[player]} выкладывает {self.card_str(hand_card)}")

        def step_select():
            self.selected_table = [table_idx, len(self.table) - 1]

        def step_merge():
            a = self.table[table_idx]
            b = self.table[-1]
            for idx in sorted([table_idx, len(self.table) - 1], reverse=True):
                self.table.pop(idx)
            self.table.append(result_card)
            self.selected_table = []
            self.log_msg(
                f"{self.names[player]} объединяет {self.card_str(a)} + {self.card_str(b)} "
                f"→ {self.card_str(result_card)}"
            )
            self.next_turn()

        self._schedule_steps([step_show, step_select, step_merge])

    def _anim_take_pair_hand(self, player, hand_idx, table_idx):
        hand_card = self.hands[player].pop(hand_idx)
        target_card = self.table[table_idx]

        def step_show():
            self.table.append(hand_card)
            self.selected_table = [len(self.table) - 1]

        def step_select():
            self.selected_table = [table_idx, len(self.table) - 1]

        def step_take():
            for idx in sorted([table_idx, len(self.table) - 1], reverse=True):
                self.table.pop(idx)
            w = hand_card[1] + target_card[1]
            self.scores[player] += w
            self.last_pair_player = player
            self.selected_table = []
            self.log_msg(
                f"{self.names[player]} берёт пару: {self.card_str(hand_card)} + "
                f"{self.card_str(target_card)} (+{w})"
            )
            self.next_turn()

        self._schedule_steps([step_show, step_select, step_take])

    def _anim_take_pair_table(self, player, i, j):
        a = self.table[i]
        b = self.table[j]

        def step_select():
            self.selected_table = [i, j]

        def step_take():
            for idx in sorted([i, j], reverse=True):
                self.table.pop(idx)
            w = a[1] + b[1]
            self.scores[player] += w
            self.last_pair_player = player
            self.selected_table = []
            self.log_msg(
                f"{self.names[player]} берёт пару со стола: {self.card_str(a)} + "
                f"{self.card_str(b)} (+{w})"
            )
            self.root.after(self.anim_pause, self.computer_move)

        self._schedule_steps([step_select, step_take])

    def _anim_merge_table(self, player, i, j, result_rank):
        a = self.table[i]
        b = self.table[j]
        w = min(MAX_WEIGHT, a[1] + b[1])
        result_card = (result_rank, w)

        def step_select():
            self.selected_table = [i, j]

        def step_merge():
            for idx in sorted([i, j], reverse=True):
                self.table.pop(idx)
            self.table.append(result_card)
            self.selected_table = []
            self.log_msg(
                f"Объединение на столе: {self.card_str(a)} + {self.card_str(b)} "
                f"→ {self.card_str(result_card)}"
            )
            self.root.after(self.anim_pause, self.computer_move)

        self._schedule_steps([step_select, step_merge])

    # --- тройные анимации ---
    def _anim_merge3_hand(self, player, hand_idx, i, j, result_rank):
        hand_card = self.hands[player].pop(hand_idx)
        a, b = self.table[i], self.table[j]
        w = min(MAX_WEIGHT, hand_card[1] + a[1] + b[1])
        result_card = (result_rank, w)

        def step_show():
            self.table.append(hand_card)
            self.selected_table = [len(self.table) - 1]
            self.log_msg(f"{self.names[player]} выкладывает {self.card_str(hand_card)}")

        def step_select():
            self.selected_table = [i, j, len(self.table) - 1]

        def step_merge():
            for idx in sorted([i, j, len(self.table) - 1], reverse=True):
                self.table.pop(idx)
            self.table.append(result_card)
            self.selected_table = []
            self.log_msg(
                f"{self.names[player]} объединяет тройку: {self.card_str(hand_card)} + "
                f"{self.card_str(a)} + {self.card_str(b)} → {self.card_str(result_card)}"
            )
            self.next_turn()

        self._schedule_steps([step_show, step_select, step_merge])

    def _anim_merge3_table(self, player, i, j, k, result_rank):
        a, b, c = self.table[i], self.table[j], self.table[k]
        w = min(MAX_WEIGHT, a[1] + b[1] + c[1])
        result_card = (result_rank, w)

        def step_select():
            self.selected_table = [i, j, k]

        def step_merge():
            for idx in sorted([i, j, k], reverse=True):
                self.table.pop(idx)
            self.table.append(result_card)
            self.selected_table = []
            self.log_msg(
                f"Объединение тройки на столе: {self.card_str(a)} + {self.card_str(b)} + "
                f"{self.card_str(c)} → {self.card_str(result_card)}"
            )
            self.root.after(self.anim_pause, self.computer_move)

        self._schedule_steps([step_select, step_merge])

    # ---------- Доступность действий ----------
    def can_merge_available(self):
        # двойные: стол+стол
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                if merge_result(self.table[i], self.table[j]) is not None:
                    return True
        # двойные: рука+стол
        for t in self.table:
            for c in self.hands[0]:
                if merge_result(t, c) is not None:
                    return True
        # тройные: 2 на столе + 1 в руке
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                for c in self.hands[0]:
                    if merge3_result(self.table[i], self.table[j], c) is not None:
                        return True
        # тройные: 3 на столе
        for i in range(len(self.table)):
            for j in range(i + 1, len(self.table)):
                for k in range(j + 1, len(self.table)):
                    if merge3_result(self.table[i], self.table[j], self.table[k]) is not None:
                        return True
        return False

    def player_merge(self):
        # тройные: 3 на столе
        if len(self.selected_table) == 3:
            i, j, k = sorted(self.selected_table)
            res = merge3_result(self.table[i], self.table[j], self.table[k])
            if res is not None:
                self.do_merge3_table(i, j, k, res)
                return
        # тройные: 2 на столе + 1 в руке
        if self.selected_hand is not None and len(self.selected_table) == 2:
            hc = self.hands[0][self.selected_hand]
            i, j = sorted(self.selected_table)
            res = merge3_result(hc, self.table[i], self.table[j])
            if res is not None:
                self.do_merge3_hand(0, self.selected_hand, i, j, res)
                return
        # двойные: рука + стол
        if self.selected_hand is not None and len(self.selected_table) == 1:
            hc = self.hands[0][self.selected_hand]
            tc = self.table[self.selected_table[0]]
            res = merge_result(hc, tc)
            if res is not None:
                self.do_merge(0, self.selected_hand, self.selected_table[0], res)
                return
        # двойные: стол + стол
        if len(self.selected_table) == 2:
            i, j = sorted(self.selected_table)
            res = merge_result(self.table[i], self.table[j])
            if res is not None:
                self.do_merge_table(i, j, res)
                return
        # авто-поиск двойных на столе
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
            self.root.after(self.anim_pause, self.computer_move)

    def do_merge3_table(self, i, j, k, result_rank):
        a, b, c = self.table[i], self.table[j], self.table[k]
        for idx in sorted([i, j, k], reverse=True):
            self.table.pop(idx)
        new_w = min(MAX_WEIGHT, a[1] + b[1] + c[1])
        self.table.append((result_rank, new_w))
        self.log_msg(
            f"Объединение тройки на столе: {self.card_str(a)} + {self.card_str(b)} + "
            f"{self.card_str(c)} → {self.card_str((result_rank, new_w))}"
        )
        self.selected_hand = None
        self.selected_table = []
        self.draw()
        if self.turn == 0:
            self.player_turn_ui()
        else:
            self.root.after(self.anim_pause, self.computer_move)

    def do_merge3_hand(self, player, hand_idx, i, j, result_rank):
        hc = self.hands[player].pop(hand_idx)
        a, b = self.table[i], self.table[j]
        for idx in sorted([i, j], reverse=True):
            self.table.pop(idx)
        new_w = min(MAX_WEIGHT, hc[1] + a[1] + b[1])
        self.table.append((result_rank, new_w))
        self.log_msg(
            f"{self.names[player]} объединяет тройку: {self.card_str(hc)} + "
            f"{self.card_str(a)} + {self.card_str(b)} → {self.card_str((result_rank, new_w))}"
        )
        self.selected_hand = None
        self.selected_table = []
        self.next_turn()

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
        sym, bg_name, _ = RANKS[rank]
        fill = RANK_BG.get(bg_name, "#f5f5f5")

        if table:
            outline = "#f1c40f"
            width = 2
        else:
            outline = "#333333"
            width = 2

        if highlight:
            x, y = x, y - 8
            outline = "#00e676"
            width = 4

        self.canvas.create_rectangle(x, y, x + w, y + h, fill=fill,
                                     outline=outline, width=width)

        cx, cy = x + w // 2, y + h // 2 + 6
        if rank in SYMBOL_LAYOUT:
            for dx, dy, s in SYMBOL_LAYOUT[rank]:
                self.canvas.create_text(cx + dx, cy + dy, text=s,
                                        fill="#333333",
                                        font=("TkDefaultFont", 16, "bold"))
        else:
            self.canvas.create_text(cx, cy, text=sym, fill="#333333",
                                    font=("TkDefaultFont", 22, "bold"))

        self.canvas.create_rectangle(x + 3, y + 3, x + 25, y + 21,
                                     fill="#ffffff", outline="#333333", width=1)
        self.canvas.create_text(x + 14, y + 12, text=str(rank),
                                fill="#000000", font=("TkDefaultFont", 11, "bold"))

        if weight > 1:
            self.canvas.create_text(x + w - 6, y + 6, text=f"x{weight}",
                                    fill="#c0392b",
                                    font=("TkDefaultFont", 10, "bold"),
                                    anchor="ne")

        if highlight:
            self.canvas.create_oval(x + w - 22, y + h - 22, x + w - 4, y + h - 4,
                                    fill="#00e676", outline="#00695c", width=2)
            self.canvas.create_text(x + w - 13, y + h - 13, text="✓",
                                    fill="#ffffff", font=("TkDefaultFont", 11, "bold"))

    def draw_back(self, x, y, w, h):
        self.canvas.create_rectangle(x, y, x + w, y + h, fill="#2c3e50",
                                     outline="#1a252f", width=1)

    def card_at(self, x, y, hand, bottom=False, pad=12):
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
            if cx <= x <= cx + cw and (y0 - pad) <= y <= (y0 + ch):
                return k
        return None

    def table_card_at(self, x, y, pad=12):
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
            if cx <= x <= cx + cw and (y0 - pad) <= y <= (y0 + ch):
                return k
        return None


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x680")
    app = CardsApp(root)
    root.bind("<Configure>", lambda e: app.draw() if e.widget is root else None)
    root.mainloop()