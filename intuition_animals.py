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

BG_ASPHALT = "#3a3a3a"
CHIP = "#c8a97e"
CHIP_LIGHT = "#e8d5b0"
RING = "#8b6b3d"
CHIP_DARK = "#a67c52"
BACK = "#4a3520"

SIZE = 90
GAP = 18
COLS = 7
ROWS = 2


def list_bonus(size):
    if size == 1:
        return 3
    if size <= 3:
        return 2
    return 1


def second_bonus(first_size, closed_count):
    if first_size == 1 and closed_count >= 7:
        return 2
    return 1


class IntuitionAnimalsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Intuition Animals")

        self.score = 0
        self.opened = [False] * 14
        self.board = []
        self.selected_chip = None
        self.phase = "choose_chip"

        self.first_list = []
        self.available_first = []
        self.remaining_second = []
        self.penalty_choices = []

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

    def set_actions(self, label, buttons, columns=0):
        self.action_label.config(text=label)
        for w in self.action_buttons.winfo_children():
            w.destroy()
        if columns and len(buttons) > columns:
            for i, (text, cmd) in enumerate(buttons):
                r, c = divmod(i, columns)
                tk.Button(self.action_buttons, text=text, command=cmd,
                          padx=8, pady=4).grid(row=r, column=c, padx=2, pady=2, sticky="w")
        else:
            for text, cmd in buttons:
                tk.Button(self.action_buttons, text=text, command=cmd,
                          padx=8, pady=4).pack(side="left", padx=2)

    # ---------- Игра ----------
    def new_game(self):
        self.board = ANIMALS[:]
        random.shuffle(self.board)
        self.score = 0
        self.opened = [False] * 14
        self.selected_chip = None
        self.phase = "choose_chip"
        self.first_list = []
        self.available_first = []
        self.remaining_second = []
        self.penalty_choices = []

        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")
        self.log_msg("Новая игра. Выберите фишку.")

        self.update_score()
        self.set_actions("Выберите закрытую фишку", [])
        self.draw()

    def closed_count(self):
        return sum(1 for x in self.opened if not x)

    def max_first(self):
        n = self.closed_count()
        return min(7, max(1, n // 2))

    # ---------- Клик ----------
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
        self.first_list = []
        self.available_first = []
        self.remaining_second = []
        self.penalty_choices = []
        self.phase = "over"
        self.update_score()
        self.set_actions("", [("Новая игра", self.new_game)])
        self.log_msg("Показаны все фишки. Счёт обнулён.")
        self.draw()

    # ---------- Ход ----------
    def choose_chip(self, idx):
        if self.closed_count() == 1:
            self.opened[idx] = True
            self.log_msg(f"Осталась одна фишка — открывается: "
                         f"{ANIMAL_NAMES[self.board[idx]]} {self.board[idx]}")
            self.selected_chip = None
            self.phase = "choose_chip"
            self.draw()
            self.check_finish()
            return

        self.selected_chip = idx
        opened_animals = {self.board[i] for i in range(14) if self.opened[i]}
        self.available_first = [a for a in ANIMALS if a not in opened_animals]
        self.first_list = []
        self.phase = "first_list"
        self.log_msg(f"Выбрана фишка. Выберите до {self.max_first()} животных.")
        self.show_first_buttons()
        self.draw()

    def show_first_buttons(self):
        btns = []
        for a in self.available_first:
            mark = "✓ " if a in self.first_list else ""
            label = f"{mark}{ANIMAL_NAMES[a]} {a}"
            btns.append((label, lambda animal=a: self.toggle_first(animal)))
        btns.append(("Подтвердить", self.confirm_first))
        bonus = list_bonus(len(self.first_list)) if self.first_list else 0
        extra = f"  (при удаче +{bonus})" if self.first_list else ""
        self.set_actions(f"Выберите до {self.max_first()} животных:{extra}",
                         btns, columns=4)

    def toggle_first(self, animal):
        if self.phase != "first_list":
            return
        if animal in self.first_list:
            self.first_list.remove(animal)
        else:
            if len(self.first_list) >= self.max_first():
                self.log_msg("Достигнут лимит выбора")
                return
            self.first_list.append(animal)
        if self.first_list:
            self.log_msg("Выбрано: " + ", ".join(ANIMAL_NAMES[a] for a in self.first_list))
        else:
            self.log_msg("Ничего не выбрано")
        self.show_first_buttons()

    def confirm_first(self):
        if self.phase != "first_list":
            return
        if not self.first_list:
            self.log_msg("Нужно выбрать хотя бы одно животное")
            return
        real = self.board[self.selected_chip]
        if real in self.first_list:
            b = list_bonus(len(self.first_list))
            self.score += b
            self.log_msg(f"Угадал! {ANIMAL_NAMES[real]} {real} — +{b} "
                         f"(список {len(self.first_list)})")
            self.opened[self.selected_chip] = True
            self.finish_move()
        else:
            if self.closed_count() <= 3:
                self.log_msg("Не угадал. Закрытых фишек мало — вторая попытка не даётся, "
                             "фишка открывается.")
                self.opened[self.selected_chip] = True
                self.finish_move()
                return
            self.log_msg("Не угадал. Вторая попытка.")
            self.phase = "second_list"
            self.remaining_second = [a for a in self.available_first
                                     if a not in self.first_list]
            self.show_second_buttons()

    def show_second_buttons(self):
        if not self.remaining_second:
            self.log_msg("Вторая попытка невозможна — фишка открывается")
            self.opened[self.selected_chip] = True
            self.finish_move()
            return
        btns = [(f"{ANIMAL_NAMES[a]} {a}", lambda animal=a: self.choose_second(animal))
                for a in self.remaining_second]
        self.set_actions("Вторая попытка — выберите 1 животное:", btns, columns=4)

    def choose_second(self, animal):
        if self.phase != "second_list":
            return
        real = self.board[self.selected_chip]
        if animal == real:
            b = second_bonus(len(self.first_list), self.closed_count())
            self.score += b
            self.log_msg(f"Вторая попытка удалась! {ANIMAL_NAMES[real]} {real} — +{b}")
            self.opened[self.selected_chip] = True
            self.finish_move()
        else:
            self.log_msg(f"Вторая попытка не удалась (было {ANIMAL_NAMES[real]} {real}). "
                         f"Выберите 1 из своих версий — фишка откроется.")
            self.penalty_choices = list(self.first_list) + [animal]
            self.phase = "penalty_choice"
            self.show_penalty_buttons()

    def show_penalty_buttons(self):
        if not self.penalty_choices:
            self.opened[self.selected_chip] = True
            self.finish_move()
            return
        btns = [(f"{ANIMAL_NAMES[a]} {a}", lambda animal=a: self.choose_penalty(animal))
                for a in self.penalty_choices]
        self.set_actions("Выберите 1 из своих версий — откроется фишка:",
                         btns, columns=4)

    def choose_penalty(self, animal):
        if self.phase != "penalty_choice":
            return
        for i in range(14):
            if self.board[i] == animal and not self.opened[i]:
                self.opened[i] = True
                self.log_msg(f"Открыта фишка: {ANIMAL_NAMES[animal]} {animal}")
                break
        if self.selected_chip is not None and not self.opened[self.selected_chip]:
            self.opened[self.selected_chip] = True
            self.log_msg(f"Открыта выбранная фишка: "
                         f"{ANIMAL_NAMES[self.board[self.selected_chip]]} "
                         f"{self.board[self.selected_chip]}")
        self.finish_move()

    def finish_move(self):
        self.selected_chip = None
        self.first_list = []
        self.available_first = []
        self.remaining_second = []
        self.penalty_choices = []
        self.phase = "choose_chip"
        self.update_score()
        self.set_actions("Выберите закрытую фишку", [])
        self.draw()
        self.check_finish()

    def check_finish(self):
        if self.closed_count() == 0:
            self.phase = "over"
            self.set_actions("", [("Новая игра", self.new_game)])
            messagebox.showinfo("Игра окончена", f"Итоговый счёт: {self.score}")

    # ---------- Отрисовка ----------
    def draw(self):
        self.canvas.delete("all")
        w = COLS * (SIZE + GAP) + GAP
        h = ROWS * (SIZE + GAP) + GAP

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