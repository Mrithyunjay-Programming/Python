from turtle import Turtle, Screen
import random


# Create the class Food
class Food(Turtle):
    # Makes the Turtle Class its parent Class
    def __init__(self):
        super().__init__()

    def create_food(self):
        """Creates food"""
        super().shape("circle")
        super().color("blue")
        super().shapesize(0.5, 0.5, 1)
        super().penup()

    def go_to_random_place(self):
        """Changes the position of the food randomly"""
        position_x = random.randrange(-240, 260, 20)
        position_y = random.randrange(-240, 260, 20)

        super().goto(position_x, position_y)

