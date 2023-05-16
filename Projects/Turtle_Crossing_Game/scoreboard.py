from turtle import Turtle

FONT = ("Courier", 15, "normal")
ALIGN = "center"


class Scoreboard(Turtle):
    def __init__(self):
        super().__init__()
        self.level = 1

        self.penup()
        self.hideturtle()
        self.color("black")
        self.write_level()

    def write_level(self):
        self.goto(-240, 270)
        self.write(f"Level: {self.level}", True, ALIGN, FONT)

    def next_level(self):
        self.level += 1
        self.clear()
        self.write_level()

    def game_over(self):
        self.goto(0, 0)
        self.write("Game Over!", True, ALIGN, FONT)
