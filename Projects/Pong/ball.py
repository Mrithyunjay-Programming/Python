from turtle import Turtle


class Ball(Turtle):
    def __init__(self):
        super().__init__()
        self.shape("circle")
        self.color("white")
        self.penup()
        self.x_increase = -10
        self.y_increase = 10

    def move(self):
        new_x = self.xcor() + self.x_increase
        new_y = self.ycor() + self.y_increase

        self.goto(new_x, new_y)

    def bounce(self):
        self.y_increase *= -1

