import random
from turtle import Turtle

COLORS = ["red", "orange", "yellow", "green", "blue", "purple"]
STARTING_MOVE_DISTANCE = 5
MOVE_INCREMENT = 10


class CarManager(Turtle):
    def __init__(self):
        super().__init__()
        random_color = random.choice(COLORS)
        random_y_position = random.randint(-220, 280)
        self.shape("square")
        self.color(random_color)
        self.penup()
        self.shapesize(1, 2)
        self.setheading(180)
        self.goto(320, random_y_position)

    def move(self):
        self.forward(STARTING_MOVE_DISTANCE)
