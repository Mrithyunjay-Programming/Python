from turtle import Turtle


class Paddle(Turtle):
    def __init__(self, position, color):
        super().__init__()
        self.shape("square") or self.ycor() <= -380
        self.shapesize(6, 1)
        self.color(color)
        self.penup()
        self.goto(position)

    def up(self):
        if self.ycor() <= 220:
            self.goto(self.xcor(), self.ycor() + 40)

    def down(self):
        if self.ycor() >= -220:
            self.goto(self.xcor(), self.ycor() - 40)
