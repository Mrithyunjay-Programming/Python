from turtle import Turtle, Screen
import random

class Food(Turtle):
    def __init__(self):
        super().__init__()

    def create_food(self):
        super().shape("circle")
        super().color("blue")
        super().shapesize(0.5, 0.5, 1)
        super().penup()

    def go_to_random_place(self):
        run_x = True
        while run_x:
            position_x = random.randint(-250, 250)
            if position_x % 20 == 0:
                run_x = False

        run_y = True
        while run_y:
            position_y = random.randint(-250, 250)
            if position_y % 20 == 0:
                run_y = False

        super().goto(position_x, position_y)

    def get_position(self):
        coordinates = (super().xcor(), super().ycor())
        return coordinates
