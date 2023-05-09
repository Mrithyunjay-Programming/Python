from turtle import Turtle, Screen
from my_turtle import MyTurtle
from car import Car

my_screen = Screen()
my_screen.setup(600, 600)
my_screen.tracer(0)

turtle = MyTurtle()

my_screen.listen()
my_screen.onkey(turtle.up, 'w')
my_screen.onkey(turtle.down, 's')

car = Car()


run = True
while run:
    my_screen.update()
my_screen.exitonclick()