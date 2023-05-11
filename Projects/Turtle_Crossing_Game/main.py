from turtle import Screen, Turtle
from car import Car
from time import sleep

my_screen = Screen()
my_screen.setup(600, 600)
my_screen.tracer(0)


def up():
    my_turtle.forward(20)


def down():
    my_turtle.backward(20)


my_turtle = Turtle(shape="turtle")
my_turtle.penup()
my_turtle.setheading(90)
my_turtle.goto(0, -250)

my_screen.listen()
my_screen.onkey(up, 'w')
my_screen.onkey(down, 's')

obstacles = Car()


while True:
    sleep(0.1)
    my_screen.update()

    obstacles.move()


