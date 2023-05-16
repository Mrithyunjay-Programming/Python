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

car = CarManager()
scoreboard = Scoreboard()

choices = (True, False)

divisible_no = 10
delay = 0.1

refreshed_no = 0
game_is_on = True
while game_is_on:
    time.sleep(delay)
    my_screen.update()
    if refreshed_no % divisible_no == 0:
        car.create_car()

    if my_turtle.ycor() > 280:
        my_turtle.goto(0, -250)
        car.next_level()
        scoreboard.next_level()
        divisible_no -= 2

    for obstacle in car.cars:
        if my_turtle.distance(obstacle) < 28 and my_turtle.xcor() <= obstacle.xcor() + 25:
            game_is_on = False

    car.move()

    refreshed_no += 1

    if not game_is_on or divisible_no == 0:
        scoreboard.game_over()

my_screen.exitonclick()
