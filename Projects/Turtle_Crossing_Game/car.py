from turtle import Turtle


class Car(Turtle):
    def __init__(self, position):
        super().__init__()
        self.shape("square")
        self.shapesize(1, 3)
        self.goto(position)



