from turtle import Turtle

TEXT_ALIGN = "center"
TEXT_FONT = ('arial', 20, 'normal')


class Scoreboard(Turtle):
    def __init__(self, text_position):
        super().__init__()
        self.text_position = text_position
        self.score = 0

    def write_score(self):
        self.color("white")
        self.penup()
        self.hideturtle()
        self.goto(self.text_position)
        self.write(f"Score: {self.score}", True, align=TEXT_ALIGN, font=TEXT_FONT)

    def update_score(self):
        self.score += 1
        self.clear()
        self.write_score()
