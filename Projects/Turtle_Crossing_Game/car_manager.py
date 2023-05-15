import random
from turtle import Turtle

COLORS = ["red", "orange", "yellow", "green", "blue", "purple"]


class CarManager:
    def __init__(self):
        super().__init__()
        self.cars = []
        self.STARTING_MOVE_DISTANCE = 5
        self.MOVE_INCREMENT = 10

    def create_car(self):
        random_color = random.choice(COLORS)
        random_y_position = random.randint(-220, 280)
        car = Turtle()
        car.shape("square")
        car.color(random_color)
        car.penup()
        car.shapesize(1, 2)
        car.setheading(180)
        car.goto(320, random_y_position)
        self.cars.append(car)

    def move(self):
        for car in self.cars:
            car.forward(self.STARTING_MOVE_DISTANCE)

    def next_level(self, level):
        self.STARTING_MOVE_DISTANCE += self.MOVE_INCREMENT
