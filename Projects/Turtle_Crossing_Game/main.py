import time
from turtle import Screen
from player import Player
from car_manager import CarManager
from scoreboard import Scoreboard

# Create the screen object and set it up
my_screen = Screen()
my_screen.setup(width=600, height=600)
my_screen.tracer(0)

# Create our turtle object
my_turtle = Player()

# Listen for keystrokes from the keyboard
my_screen.listen()
# assign a function to call if 'w' key is pressed
my_screen.onkey(my_turtle.move, 'w')

# Create Car obstacle object
car = CarManager()
# Create our scoreboard for level and game over text
scoreboard = Scoreboard()

choices = (True, False)

divisible_no = 10
delay = 0.1

refreshed_no = 0
game_is_on = True
while game_is_on:
    # Create a time delay to refresh/update the screen
    time.sleep(delay)
    my_screen.update()

    # Create an obstacle every 'divisible_no' times the screen refreshes
    if refreshed_no % divisible_no == 0:
        car.create_car()

    # Check if the player has gone to the finish line and continue to the next level
    if my_turtle.ycor() > 280:
        my_turtle.goto(0, -250)
        car.next_level()
        scoreboard.next_level()
        divisible_no -= 2

    # Check if player has collided with any of the car obstacles
    for obstacle in car.cars:
        if my_turtle.distance(obstacle) < 28 and my_turtle.xcor() <= obstacle.xcor() + 25:
            game_is_on = False

    # Move all the car obstacles
    car.move()

    refreshed_no += 1

    # Check if the game is over or all the levels are completed and if True, write Game Over text
    if not game_is_on or divisible_no == 0:
        scoreboard.game_over()

my_screen.exitonclick()
