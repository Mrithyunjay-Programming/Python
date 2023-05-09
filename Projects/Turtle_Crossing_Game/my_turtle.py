from turtle import Turtle


class MyTurtle(Turtle):
    def __init__(self):
        super().__init__()
        self.penup()
        self.shape("turtle")
        self.goto(0, -250)
        self.setheading(90)

    def up(self):
        self.setheading(90)
        self.forward(20)

    def down(self):
        # self.setheading(270)
        self.backward(20)
