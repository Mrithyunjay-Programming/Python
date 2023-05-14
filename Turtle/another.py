import turtle
from turtle import Turtle, Screen

a = Turtle()

print(a.pos())

a.back(200)
a.right(90)
a.forward(200)

print(a.pos())
screen = Screen()
screen.exitonclick()