from turtle import Turtle, Screen

my_screen = Screen()
my_screen.setup(width=500, height=400)

colors = ["red", "orange", "yellow", "green", "blue", "purple"]

turtles = []

pos_x = -230
pos_y = -130

user_bet = my_screen.textinput("Make your bet", "You bet: ")

for x in range(0, 5 + 1):
    turtle = Turtle(shape="turtle")
    turtle.penup()
    turtle.color(colors[x])
    turtles.append(turtle)
    turtle.goto(pos_x, pos_y)
    pos_y += 50



my_screen.exitonclick()
