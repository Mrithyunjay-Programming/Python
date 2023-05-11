from turtle import Turtle, Screen
import random

screen = Screen()
screen.colormode(255)

def random_color():
    r = random.randint(0, 255)
    g = random.randint(0, 255)
    b = random.randint(0, 255)
    color = (r, g, b)
    return color


class Car:
    def __init__(self):
        self.create_cars()
        self.my_cars = []

    def create_cars(self):
        y_pos = -200
        for x in range(0, 25):
            random_choice = random.choice((True, False, False))
            if random_choice:
                car = Turtle(shape="square")
                car.setheading(180)
                car.shapesize(1, 3)
                car.color(random_color())
                car.penup()
                car.goto(300, y_pos)
                self.my_cars.append(car)
            y_pos += 20

    def move(self):
        for car in self.my_cars:
            random_position_increase = random.randint(30)
            car.forward(random_position_increase)
