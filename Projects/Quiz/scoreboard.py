from tkinter import *


class Score(Label):
    def __init__(self):
        super().__init__()
        self.score = 0
        self.initialise()
        self.grid(column=0, row=0, sticky='w', padx=5, pady=5)
        self.config(fg="#146C94")

    def initialise(self):
        self.config(text=f"Score: {self.score}", font=("Ariel", 15), bg="#AFD3E2")

    def update_score(self):
        self.score += 1
        self.initialise()
