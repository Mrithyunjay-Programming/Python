import time
from turtle import Screen
from player import Player
from car_manager import CarManager
import random
from scoreboard import Scoreboard

my_screen = Screen()
my_screen.setup(width=600, height=600)
my_screen.tracer(0)

my_turtle = Player()


my_screen.listen()
my_screen.onkey(my_turtle.move, 'w')

cars = []

choices = (True, False)

game_is_on = True
while game_is_on:
    time.sleep(0.1)
    my_screen.update()
    if random.choice(choices):
        car = CarManager()
        cars.append(car)
        car.move()
