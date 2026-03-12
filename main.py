import tkinter as tk
from tkinter import font
import random

MILESTONES = {
    1:    "You pressed the cheeseburger.",
    5:    "Five cheeseburgers. You're committed.",
    10:   "Double digits. Impressive appetite.",
    25:   "25 cheeseburgers. You're basically a fast food restaurant.",
    50:   "50 cheeseburgers. Are you okay?",
    100:  "100 cheeseburgers. LEGEND.",
    250:  "250?! Someone call a doctor.",
    500:  "500 cheeseburgers. This is your life now.",
    1000: "1000 CHEESEBURGERS. You have achieved enlightenment.",
}

IDLE_TAUNTS = [
    "Press the cheeseburger.",
    "The cheeseburger awaits.",
    "Go on. Press it.",
    "You know you want to.",
    "It's just sitting there...",
    "One little press won't hurt.",
    "Press. The. Cheeseburger.",
]


class CheeseburgerGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Project Cheeseburger")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1a1a")

        self.score = 0
        self.message = "Press the cheeseburger."
        self._build_ui()
        self._idle_taunt()

    def _build_ui(self):
        title_font = font.Font(family="Segoe UI", size=14, weight="bold")
        score_font = font.Font(family="Segoe UI", size=22, weight="bold")
        burger_font = font.Font(family="Segoe UI Emoji", size=80)
        msg_font   = font.Font(family="Segoe UI", size=11, slant="italic")

        # Title
        tk.Label(
            self.root, text="PROJECT CHEESEBURGER",
            font=title_font, bg="#1a1a1a", fg="#f5a623"
        ).pack(pady=(20, 0))

        # Score
        self.score_var = tk.StringVar(value="0")
        tk.Label(
            self.root, textvariable=self.score_var,
            font=score_font, bg="#1a1a1a", fg="#ffffff"
        ).pack(pady=(5, 0))

        tk.Label(
            self.root, text="cheeseburgers",
            font=font.Font(family="Segoe UI", size=9),
            bg="#1a1a1a", fg="#888888"
        ).pack()

        # Cheeseburger button
        self.btn = tk.Button(
            self.root, text="🍔",
            font=burger_font,
            bg="#1a1a1a", fg="#f5a623",
            activebackground="#2a2a2a", activeforeground="#ffcc55",
            relief="flat", bd=0, cursor="hand2",
            command=self._press
        )
        self.btn.pack(pady=20)

        # Message
        self.msg_var = tk.StringVar(value=self.message)
        tk.Label(
            self.root, textvariable=self.msg_var,
            font=msg_font, bg="#1a1a1a", fg="#aaaaaa",
            wraplength=300
        ).pack(pady=(0, 25))

    def _press(self):
        self.score += 1
        self.score_var.set(str(self.score))
        self._animate()

        if self.score in MILESTONES:
            self.msg_var.set(MILESTONES[self.score])
        else:
            self.msg_var.set(f"Cheeseburger #{self.score}.")

    def _animate(self):
        """Quick scale bounce on the button."""
        original = 80
        big = 95

        def grow():
            self.btn.config(font=font.Font(family="Segoe UI Emoji", size=big))
            self.root.after(80, shrink)

        def shrink():
            self.btn.config(font=font.Font(family="Segoe UI Emoji", size=original))

        grow()

    def _idle_taunt(self):
        """Every 8 seconds with no press, show a taunt."""
        current = self.score

        def check():
            if self.score == current:
                self.msg_var.set(random.choice(IDLE_TAUNTS))
            self._idle_taunt()

        self.root.after(8000, check)


def main():
    root = tk.Tk()
    root.geometry("340x420")
    CheeseburgerGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
