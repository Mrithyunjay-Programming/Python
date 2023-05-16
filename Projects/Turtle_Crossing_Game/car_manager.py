import random
from turtle import Turtle

# The colors which are randomly chosen to be the car's color
COLORS = ["red", "orange", "yellow", "green", "blue", "purple"]


# Creates class CarManager
class CarManager:
    def __init__(self):
        # Create attributes
        self.cars = []
        self.STARTING_MOVE_DISTANCE = 5
        self.MOVE_INCREMENT = 7

    def create_car(self):
        """Creates a car obstacle and positions it in the rightside corner of the screen"""
        # Chooses a random color
        random_color = random.choice(COLORS)
        # Chooses a random y position for the car to be created
        random_y_position = random.randint(-220, 280)
        # Creates the car turtle
        car = Turtle()
        car.shape("square")
        car.color(random_color)
        car.penup()
        car.shapesize(1, 2)
        car.setheading(180)
        car.goto(320, random_y_position)
        # Appends this car object to the cars list
        self.cars.append(car)

    def move(self):
        """Move all the car which are present in the cars list"""
        # Loops through the cars list and move them forward
        for car in self.cars:
            car.forward(self.STARTING_MOVE_DISTANCE)

    def next_level(self):
        """Increase the speed of cars as the level increases"""
        # Increases the STARTING_MOVE_DISTANCE variable by the MOVE_INCREMENT
        self.STARTING_MOVE_DISTANCE += self.MOVE_INCREMENT
