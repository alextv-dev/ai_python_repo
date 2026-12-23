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

BG_ASPHALT = "#0b1026"   # тёмно-синее небо
CHIP = "#c8a97e"
CHIP_LIGHT = "#e8d5b0"
RING = "#8b6b3d"
CHIP_DARK = "#a67c52"
BACK = "#4a3520"

SIZE = 90
GAP = 18
COLS = 7
ROWS = 2


def attempt_plan(closed):
    """Возвращает (число попыток, [очки за каждую], есть ли штрафное открытие)."""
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
        tk.Button(top, text="Новая игра", command=self.new_game).pack(side="right", padx=6)
        tk.Button(top, text="Показать все", command=self.reveal_all).pack(side="right", padx=6)

        mid = tk.Frame(self.root, padx=8, pady=4)
        mid.pack(fill="x")
        self.action_label = tk.Label(mid, text="", fg="#333333")
        self.action_label.pack(anchor="w")
        self.action_buttons = tk.Frame(mid)
        self.action_buttons.pack(fill="x", pady=(4, 0))
        self.confirm_frame = tk.Frame(mid)
        self.confirm_frame.pack(fill="x", pady=(4, 0))

        w = COLS * (SIZE + GAP) + GAP
        h = ROWS * (SIZE + GAP) + GAP
        self.canvas = tk.Canvas(self.root, width=w, height=h,
                                bg=BG_ASPHALT, highlightthickness=0)
        self.canvas.pack(padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.on_click)

        self.log = tk.Text(self.root, height=6, state="disabled",
                           font=("TkDefaultFont", 9))
        self.log.pack(fill="x", padx=8, pady=(0, 8))

    def log_msg(self, text):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def update_score(self):
        self.score_label.config(text=f"Счёт: {self.score}")

    def set_actions(self, label, buttons, columns=0, emoji=False):
        self.action_label.config(text=label)
        for w in self.action_buttons.winfo_children():
            w.destroy()
        for w in self.confirm_frame.winfo_children():
            w.destroy()
        font = ("TkDefaultFont", 18) if emoji else ("TkDefaultFont", 10)
        if columns and len(buttons) > columns:
            for i, (text, cmd) in enumerate(buttons):
                r, c = divmod(i, columns)
                tk.Button(self.action_buttons, text=text, command=cmd,
                          font=font, padx=10, pady=6).grid(
                    row=r, column=c, padx=3, pady=3, sticky="w")
        else:
            for text, cmd in buttons:
                tk.Button(self.action_buttons, text=text, command=cmd,
                          font=font, padx=10, pady=6).pack(side="left", padx=2)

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
        self.set_actions("Выберите закрытую фишку", [])
        self.draw()

    def closed_count(self):
        return sum(1 for x in self.opened if not x)

    def on_click(self, event):
        if self.phase != "choose_chip":
            return
        idx = self.chip_at(event.x, event.y)
        if idx is None or self.opened[idx]:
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
            self.opened[idx] = True
            self.log_msg(f"Осталась одна фишка — открывается: "
                         f"{ANIMAL_NAMES[self.board[idx]]} {self.board[idx]}")
            self.selected_chip = None
            self.phase = "choose_chip"
            self.draw()
            self.check_finish()
            return

        self.selected_chip = idx
        self.attempt = 0
        self.max_attempts, self.points, self.penalty_open = attempt_plan(closed)
        self.used_animals = set()
        self.current_list = []
        self.start_attempt()
        self.draw()

    def start_attempt(self):
        # какие животные доступны: ещё не открытые, кроме уже выбранных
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

        # кнопки животных
        for w in self.action_buttons.winfo_children():
            w.destroy()
        for w in self.confirm_frame.winfo_children():
            w.destroy()

        for i, a in enumerate(self.available):
            selected = a in self.current_list
            bg = "#2e7d32" if selected else "#e0e0e0"  # зелёный / серый
            fg = "#ffffff" if selected else "#000000"
            relief = "sunken" if selected else "raised"
            tk.Button(self.action_buttons, text=a,
                      command=lambda animal=a: self.toggle_animal(animal),
                      font=("TkDefaultFont", 18), padx=10, pady=6,
                      bg=bg, fg=fg, relief=relief,
                      activebackground=bg).grid(
                row=i // 6, column=i % 6, padx=3, pady=3, sticky="w")

        # «Готово» на отдельной строке
        tk.Button(self.confirm_frame, text="Готово ✅",
                  command=self.confirm_attempt,
                  font=("TkDefaultFont", 12), padx=12, pady=6).pack(side="left")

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
            messagebox.showwarning("Выбор", f"На этой попытке нужно выбрать ровно {need} животных")
            return
        real = self.board[self.selected_chip]
        if real in self.current_list:
            pts = self.points[self.attempt]
            self.score += pts
            self.log_msg(f"Угадал на попытке {self.attempt + 1}! "
                         f"{ANIMAL_NAMES[real]} {real} — +{pts}")
            self.opened[self.selected_chip] = True
            self.finish_move()
            return

        # не угадал
        self.used_animals.update(self.current_list)
        if self.attempt == 0:
            self._first_attempt_animal = self.current_list[0] if self.current_list else None
        self.log_msg(f"Попытка {self.attempt + 1} не удалась.")
        self.attempt += 1

        if self.attempt < self.max_attempts:
            self.start_attempt()
            return

        # попытки кончились
        if self.penalty_open:
            self.do_penalty_open()
        else:
            # ≤ 4: штрафного открытия нет
            self.opened[self.selected_chip] = True
            self.log_msg(f"Фишка открыта: {ANIMAL_NAMES[real]} {real}. 0 очков.")
            self.finish_move()

    def auto_open_last(self):
        """Если осталась одна закрытая фишка — открыть её и завершить игру."""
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

    def do_penalty_open(self):
        # открываются две фишки: с животным из 1-й попытки и изначально выбранная
        first_animal = self.first_attempt_animal()
        if first_animal:
            for i in range(14):
                if self.board[i] == first_animal and not self.opened[i]:
                    self.opened[i] = True
                    self.log_msg(f"Штрафное открытие: {ANIMAL_NAMES[first_animal]} {first_animal}")
                    break
        if self.selected_chip is not None and not self.opened[self.selected_chip]:
            self.opened[self.selected_chip] = True
            self.log_msg(f"Открыта выбранная фишка: "
                         f"{ANIMAL_NAMES[self.board[self.selected_chip]]} "
                         f"{self.board[self.selected_chip]}")
        self.finish_move()

    def first_attempt_animal(self):
        # первое животное, выбранное на 1-й попытке
        # (used_animals хранит все выбранные, но нужно именно из 1-й)
        # сохраним отдельно
        return getattr(self, "_first_attempt_animal", None)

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
        self.set_actions("Выберите закрытую фишку", [])
        self.draw()
        if not self.auto_open_last():
            self.check_finish()

    def check_finish(self):
        if self.closed_count() == 0:
            self.phase = "over"
            self.set_actions("", [("Новая игра", self.new_game)])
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
        self.set_actions("", [("Новая игра", self.new_game)])
        self.log_msg("Показаны все фишки. Счёт обнулён.")
        self.draw()

    # ---------- Отрисовка ----------
    def draw(self):
        self.canvas.delete("all")
        w = COLS * (SIZE + GAP) + GAP
        h = ROWS * (SIZE + GAP) + GAP

        # звёздное небо
        random.seed(42)
        for _ in range(180):
            x = random.randint(0, w - 1)
            y = random.randint(0, h - 1)
            r = random.choice([1, 1, 1, 2, 2, 3])
            shade = random.choice(["#ffffff", "#f5f5dc", "#cfe8ff", "#fff4c2"])
            self.canvas.create_oval(x, y, x + r, y + r, fill=shade, outline="")

        random.seed(42)
        for _ in range(1200):
            x = random.randint(0, w - 1)
            y = random.randint(0, h - 1)
            shade = random.choice(["#333333", "#404040", "#474747", "#2f2f2f"])
            self.canvas.create_oval(x, y, x + 1, y + 1, fill=shade, outline="")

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
    root.mainloop()