from random import randint
from turtle import Turtle


class Ball(Turtle):
    def __init__(self):
        super().__init__()
        self.shape("circle")
        self.color("white")
        self.penup()
        self.x_increase = randint(-15, 15)
        self.y_increase = randint(-15, 15)

    def move(self):
        new_x = self.xcor() + self.x_increase
        new_y = self.ycor() + self.y_increase

        self.goto(new_x, new_y)

    def bounce(self):
        self.y_increase *= -1

