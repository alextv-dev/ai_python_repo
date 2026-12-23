import tkinter as tk
from tkinter import messagebox
import random

ANIMALS = ["🐘", "🦁", "🐻", "🦌", "🐬",
           "🐵", "🐰", "🐧", "🦉", "🐢",
           "🐷", "🦜", "🐍", "🦘"]

ANIMAL_NAMES = {
    "🐘": "Слон", "🦁": "Лев", "🐻": "Медведь", "🦌": "Олень",
    "🐬": "Дельфин", "🐵": "Обезьяна", "🐰": "Заяц", "🐧": "Пингвин",
    "🦉": "Сова", "🐢": "Черепаха",
    "🐷": "Свинья", "🦜": "Попугай", "🐍": "Змея", "🦘": "Кенгуру",
}

BG_ASPHALT = "#0b1026"
CHIP = "#c8a97e"
CHIP_LIGHT = "#e8d5b0"
RING = "#8b6b3d"
CHIP_DARK = "#a67c52"
BACK = "#4a3520"

SIZE = 90
GAP = 18
COLS = 7
ROWS = 2
SIDE_W = 260
LOG_HEIGHT = 120


def attempt_plan(closed):
    if closed >= 11:
        return 3, [3, 2, 1], True
    if closed >= 8:
        return 2, [2, 1], True
    if closed >= 5:
        return 1, [1], True
    return 1, [1], False


class IntuitionAnimalsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Intuition Animals")

        self.score = 0
        self.opened = [False] * 14
        self.board = []
        self.selected_chip = None
        self.phase = "choose_chip"

        self.attempt = 0
        self.max_attempts = 1
        self.points = [1]
        self.penalty_open = False
        self.used_animals = set()
        self.current_list = []
        self.available = []
        self._first_attempt_animal = None

        self.stats = {
            "games": 0,
            "first": 0,
            "second": 0,
            "third": 0,
            "penalty": 0,
            "miss": 0,
        }

        self._build_ui()
        self.new_game()

    # ---------- UI ----------
    def _build_ui(self):
        top = tk.Frame(self.root, padx=8, pady=6)
        top.pack(fill="x")
        self.info = tk.Label(top, text="", font=("TkDefaultFont", 12, "bold"))
        self.info.pack(side="left")
        self.score_label = tk.Label(top, text="", font=("TkDefaultFont", 12, "bold"))
        self.score_label.pack(side="right")
        tk.Button(top, text="Справка", command=self.show_help).pack(side="right", padx=6)
        tk.Button(top, text="Показать все", command=self.reveal_all).pack(side="right", padx=6)
        tk.Button(top, text="Новая игра", command=self.new_game).pack(side="right", padx=6)

        self.stats_label = tk.Label(top, text="", font=("TkDefaultFont", 10))
        self.stats_label.pack(side="right", padx=12)

        mid = tk.Frame(self.root, padx=8, pady=4)
        mid.pack(fill="x")
        self.action_label = tk.Label(mid, text="", fg="#333333")
        self.action_label.pack(anchor="w")

        # лог — фиксированная высота, внизу
        log_frame = tk.Frame(self.root, height=LOG_HEIGHT)
        log_frame.pack(side="bottom", fill="x", padx=8, pady=(0, 8))
        log_frame.pack_propagate(False)
        self.log = tk.Text(log_frame, state="disabled", font=("TkDefaultFont", 9))
        self.log.pack(fill="both", expand=True)

        main = tk.Frame(self.root)
        main.pack(fill="both", expand=True, padx=10, pady=10)

        self.side_panel = tk.Frame(main, width=SIDE_W, bg=BG_ASPHALT)
        self.side_panel.pack(side="left", fill="y", padx=(0, 10))
        self.side_panel.pack_propagate(False)

        self.side_canvas = tk.Canvas(self.side_panel, bg=BG_ASPHALT,
                                     highlightthickness=0)
        self.side_canvas.pack(fill="both", expand=True)

        w = COLS * (SIZE + GAP) + GAP
        h = ROWS * (SIZE + GAP) + GAP
        self.canvas = tk.Canvas(main, width=w, height=max(h, 480),
                                bg=BG_ASPHALT, highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<Button-1>", self.on_click)

    def log_msg(self, text):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def update_score(self):
        self.score_label.config(text=f"Счёт: {self.score}")

    def update_stats(self):
        s = self.stats
        self.stats_label.config(
            text=f"Партий: {s['games']} | 1-я: {s['first']} | 2-я: {s['second']} | "
                 f"3-я: {s['third']} | штраф: {s['penalty']} | промах: {s['miss']}"
        )

    def draw_side_pattern(self):
        self.side_canvas.delete("pattern")
        random.seed(7)
        for _ in range(90):
            x = random.randint(0, SIDE_W)
            y = random.randint(0, 700)
            r = random.choice([1, 1, 2])
            shade = random.choice(["#ffffff", "#cfe8ff", "#fff4c2"])
            self.side_canvas.create_oval(x, y, x + r, y + r, fill=shade,
                                         outline="", tags="pattern")
        self.side_canvas.tag_lower("pattern")

    def clear_side_panel(self):
        self.side_canvas.delete("btn")
        self.draw_side_pattern()

    # ---------- Игра ----------
    def new_game(self):
        self.board = ANIMALS[:]
        random.shuffle(self.board)
        self.score = 0
        self.opened = [False] * 14
        self.selected_chip = None
        self.phase = "choose_chip"
        self.attempt = 0
        self.max_attempts = 1
        self.points = [1]
        self.penalty_open = False
        self.used_animals = set()
        self.current_list = []
        self.available = []
        self._first_attempt_animal = None

        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")
        self.log_msg("Новая игра. Выберите фишку.")

        self.update_score()
        self.update_stats()
        self.action_label.config(text="Выберите закрытую фишку")
        self.clear_side_panel()
        self.draw()

    def closed_count(self):
        return sum(1 for x in self.opened if not x)

    def on_click(self, event):
        if self.phase not in ("choose_chip", "attempt_0"):
            return
        if self.phase == "attempt_0" and self.attempt != 0:
            return
        idx = self.chip_at(event.x, event.y)
        if idx is None or self.opened[idx]:
            return
        if self.phase == "attempt_0":
            if idx == self.selected_chip:
                return  # клик по той же фишке — ничего не делаем
            # сброс текущего выбора и выбор новой фишки
            self.selected_chip = idx
            self.first_list_was_empty = True
            self.used_animals = set()
            self.current_list = []
            self._first_attempt_animal = None
            self.start_attempt()
            self.draw()
            return
        self.choose_chip(idx)

    def chip_at(self, x, y):
        for i in range(14):
            col = i % COLS
            row = i // COLS
            cx = GAP + col * (SIZE + GAP)
            cy = GAP + row * (SIZE + GAP)
            if cx <= x <= cx + SIZE and cy <= y <= cy + SIZE:
                return i
        return None

    # ---------- Ход ----------
    def choose_chip(self, idx):
        closed = self.closed_count()
        if closed == 1:
            self.auto_open_last()
            return

        self.selected_chip = idx
        self.attempt = 0
        self.max_attempts, self.points, self.penalty_open = attempt_plan(closed)
        self.used_animals = set()
        self.current_list = []
        self._first_attempt_animal = None
        self.start_attempt()
        self.draw()

    def start_attempt(self):
        opened_animals = {self.board[i] for i in range(14) if self.opened[i]}
        self.available = [a for a in ANIMALS
                          if a not in opened_animals and a not in self.used_animals]
        self.current_list = []
        need = 1 if self.attempt == 0 else 3
        self.phase = f"attempt_{self.attempt}"
        self.log_msg(f"Попытка {self.attempt + 1}/{self.max_attempts}: "
                     f"выберите {need} животных.")
        self.show_attempt_buttons()

    def show_attempt_buttons(self):
        need = 1 if self.attempt == 0 else 3
        self.side_canvas.delete("btn")
        self.draw_side_pattern()

        btn_w, btn_h = 72, 56
        for i, a in enumerate(self.available):
            selected = a in self.current_list
            bg = "#1e5a99" if selected else "#e0e0e0"
            fg = "#ffffff" if selected else "#000000"
            btn = tk.Button(self.side_canvas, text=a,
                            command=lambda animal=a: self.toggle_animal(animal),
                            font=("TkDefaultFont", 18), padx=4, pady=2,
                            bg=bg, fg=fg, activebackground=bg)
            col = i % 3
            row = i // 3
            x = 8 + col * (btn_w + 4)
            y = 8 + row * (btn_h + 4)
            self.side_canvas.create_window(x, y, window=btn, anchor="nw",
                                           width=btn_w, height=btn_h,
                                           tags="btn")

        btn_done = tk.Button(self.side_canvas, text="Готово ✅",
                             command=self.confirm_attempt,
                             font=("TkDefaultFont", 12), padx=6, pady=2)
        row = len(self.available) // 3 + 1
        y = 8 + row * (btn_h + 4) + 6
        self.side_canvas.create_window(8, y, window=btn_done, anchor="nw",
                                       width=btn_w * 2, height=btn_h - 10,
                                       tags="btn")

        self.action_label.config(
            text=f"Попытка {self.attempt + 1}: выберите {need} животных "
                 f"(выбрано {len(self.current_list)})"
        )

    def toggle_animal(self, animal):
        if animal in self.current_list:
            self.current_list.remove(animal)
        else:
            need = 1 if self.attempt == 0 else 3
            if len(self.current_list) >= need:
                self.log_msg(f"На этой попытке можно выбрать ровно {need}")
                return
            self.current_list.append(animal)

        names = ", ".join(ANIMAL_NAMES[a] for a in self.current_list)
        if names:
            self.log_msg(f"Выбрано: {names}")
        else:
            self.log_msg("Ничего не выбрано")

        self.show_attempt_buttons()

    def confirm_attempt(self):
        need = 1 if self.attempt == 0 else 3
        if len(self.current_list) != need:
            messagebox.showwarning("Выбор",
                                   f"На этой попытке нужно выбрать ровно {need} животных")
            return
        real = self.board[self.selected_chip]
        if real in self.current_list:
            pts = self.points[self.attempt]
            self.score += pts
            self.log_msg(f"Угадал на попытке {self.attempt + 1}! "
                         f"{ANIMAL_NAMES[real]} {real} — +{pts}")
            if self.attempt == 0:
                self.stats["first"] += 1
            elif self.attempt == 1:
                self.stats["second"] += 1
            else:
                self.stats["third"] += 1
            self.opened[self.selected_chip] = True
            self.finish_move()
            return

        self.used_animals.update(self.current_list)
        if self.attempt == 0:
            self._first_attempt_animal = self.current_list[0] if self.current_list else None
        self.log_msg(f"Попытка {self.attempt + 1} не удалась.")
        self.attempt += 1

        if self.attempt < self.max_attempts:
            self.start_attempt()
            return

        if self.penalty_open:
            self.do_penalty_open()
        else:
            real_name = f"{ANIMAL_NAMES[real]} {real}"
            messagebox.showinfo(
                "Результат",
                f"Не верно!\nВерно: {real_name}."
            )
            self.opened[self.selected_chip] = True
            self.stats["miss"] += 1
            self.log_msg(f"Фишка открыта: {real_name}. 0 очков.")
            self.finish_move()

    def do_penalty_open(self):
        first_animal = self._first_attempt_animal
        real_animal = self.board[self.selected_chip]

        # собираем имена для сообщения
        real_name = f"{ANIMAL_NAMES[real_animal]} {real_animal}"
        extra_name = (f"{ANIMAL_NAMES[first_animal]} {first_animal}"
                      if first_animal else "—")

        messagebox.showinfo(
            "Результат",
            f"Не верно!\nВерно: {real_name}.\nДоп. открыто: {extra_name}"
        )

        # открываем штрафную фишку (животное из 1-й попытки)
        if first_animal:
            for i in range(14):
                if self.board[i] == first_animal and not self.opened[i]:
                    self.opened[i] = True
                    self.log_msg(f"Штрафное открытие: "
                                 f"{ANIMAL_NAMES[first_animal]} {first_animal}")
                    break

        # открываем изначально выбранную фишку
        if self.selected_chip is not None and not self.opened[self.selected_chip]:
            self.opened[self.selected_chip] = True
            self.log_msg(f"Открыта выбранная фишка: {real_name}")

        self.stats["penalty"] += 1
        self.finish_move()

    def auto_open_last(self):
        if self.closed_count() != 1:
            return False
        for i in range(14):
            if not self.opened[i]:
                self.opened[i] = True
                self.log_msg(f"Осталась одна фишка — открывается: "
                             f"{ANIMAL_NAMES[self.board[i]]} {self.board[i]}")
                break
        self.draw()
        self.check_finish()
        return True

    def finish_move(self):
        self.selected_chip = None
        self.attempt = 0
        self.max_attempts = 1
        self.points = [1]
        self.penalty_open = False
        self.used_animals = set()
        self.current_list = []
        self.available = []
        self._first_attempt_animal = None
        self.phase = "choose_chip"
        self.update_score()
        self.update_stats()
        self.action_label.config(text="Выберите закрытую фишку")
        self.clear_side_panel()
        self.draw()
        if not self.auto_open_last():
            self.check_finish()

    def check_finish(self):
        if self.closed_count() == 0:
            self.phase = "over"
            self.stats["games"] += 1
            self.update_stats()
            self.action_label.config(text="Игра окончена")
            self.clear_side_panel()
            messagebox.showinfo("Игра окончена", f"Итоговый счёт: {self.score}")

    def reveal_all(self):
        if self.phase == "over":
            return
        if not messagebox.askyesno(
            "Показать все",
            "Все достижения будут потеряны. Счёт обнулится, все фишки откроются. "
            "Продолжить?"
        ):
            return
        self.opened = [True] * 14
        self.score = 0
        self.selected_chip = None
        self.phase = "over"
        self.update_score()
        self.action_label.config(text="Показаны все фишки")
        self.clear_side_panel()
        self.log_msg("Показаны все фишки. Счёт обнулён.")
        self.draw()

    def show_help(self):
        messagebox.showinfo(
            "Справка",
            "Цель — набрать максимум очков, открывая фишки с животными.\n\n"
            "• Выберите закрытую фишку.\n"
            "• На 1-й попытке выберите ровно 1 животное, на 2-й и 3-й — ровно 3.\n"
            "• Угадали с первой попытки — 3 очка, со второй — 2, с третьей — 1.\n"
            "• Не угадали — штрафное открытие: открываются две фишки "
            "(животное из 1-й попытки и выбранная).\n"
            "• Если закрыто 4 или меньше фишек — одна попытка, без штрафного открытия.\n"
            "• Последняя фишка открывается автоматически.\n\n"
            "Число попыток и очки за попытку зависят от числа закрытых фишек."
        )

    # ---------- Отрисовка ----------
    def draw(self):
        self.canvas.delete("all")
        w = COLS * (SIZE + GAP) + GAP
        h = max(ROWS * (SIZE + GAP) + GAP, 480)

        random.seed(42)
        for _ in range(180):
            x = random.randint(0, w - 1)
            y = random.randint(0, h - 1)
            r = random.choice([1, 1, 1, 2, 2, 3])
            shade = random.choice(["#ffffff", "#f5f5dc", "#cfe8ff", "#fff4c2"])
            self.canvas.create_oval(x, y, x + r, y + r, fill=shade, outline="")

        for i in range(14):
            col = i % COLS
            row = i // COLS
            x = GAP + col * (SIZE + GAP)
            y = GAP + row * (SIZE + GAP)

            self.canvas.create_oval(x + 4, y + 6, x + SIZE + 4, y + SIZE + 6,
                                    fill="#2a2a2a", outline="")
            self.canvas.create_oval(x, y, x + SIZE, y + SIZE, fill=RING, outline="")
            self.canvas.create_oval(x + 4, y + 4, x + SIZE - 4, y + SIZE - 4,
                                    fill=CHIP, outline="")

            if self.opened[i]:
                self.canvas.create_oval(x + 24, y + 24, x + SIZE - 24, y + SIZE - 24,
                                        fill=CHIP_LIGHT, outline="")
                self.canvas.create_text(x + SIZE // 2, y + SIZE // 2 + 2,
                                        text=self.board[i],
                                        font=("TkDefaultFont", 38))
            else:
                self.draw_back(x, y, SIZE)

            if i == self.selected_chip:
                self.canvas.create_oval(x - 3, y - 3, x + SIZE + 3, y + SIZE + 3,
                                        outline="#00e676", width=4)

        for i in range(14):
            col = i % COLS
            row = i // COLS
            x = GAP + col * (SIZE + GAP)
            y = GAP + row * (SIZE + GAP)
            self.canvas.create_arc(x + 8, y + 8, x + SIZE - 8, y + SIZE - 8,
                                   start=110, extent=70, style="arc",
                                   outline=CHIP_LIGHT, width=3)

    def draw_back(self, x, y, size):
        cx = x + size // 2
        cy = y + size // 2
        r = size // 2 - 4

        self.canvas.create_oval(x + 4, y + 4, x + size - 4, y + size - 4,
                                fill=BACK, outline="")

        step = 12
        for dy in range(-r, r + 1, step):
            for dx in range(-r, r + 1, step):
                if dx * dx + dy * dy <= (r - 6) ** 2:
                    px, py = cx + dx, cy + dy
                    s = 4
                    self.canvas.create_polygon(
                        px, py - s, px + s, py, px, py + s, px - s, py,
                        fill=CHIP_DARK, outline=""
                    )

        self.canvas.create_oval(x + 4, y + 4, x + size - 4, y + size - 4,
                                fill="", outline=RING, width=2)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Intuition Animals")
    app = IntuitionAnimalsApp(root)
    root.geometry("1200x640")
    root.mainloop()