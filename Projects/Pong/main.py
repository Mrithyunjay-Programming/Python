from turtle import Screen, Turtle
from paddle import Paddle
from ball import Ball
from time import sleep
from scoreboard import Scoreboard

my_screen = Screen()
my_screen.bgcolor("black")
my_screen.title("Pong")
my_screen.setup(width=800, height=600)
my_screen.tracer(0)

GAME_OVER_TEXT_ALIGN = "center"
GAME_OVER_TEXT_FONT = ("arial", 50, "normal")


def create_center_line():
    center_line = Turtle()
    center_line.color("white")
    center_line.penup()
    center_line.goto(0, 300)
    center_line.pendown()
    center_line.width(3)
    center_line.goto(0, -300)


def gameOver(winner):
    text = Turtle()
    text.color("white")
    text.penup()
    text.write("Game Over", True, align=GAME_OVER_TEXT_ALIGN, font=GAME_OVER_TEXT_FONT)
    text.goto(0, 100)
    text.color(winner)
    text.write(f"The Winner is {winner}", True, align=GAME_OVER_TEXT_ALIGN, font=("arial", 30, "normal"))


def reset():
    ball.goto(0, 0)
    r_paddle.goto(364, 0)
    l_paddle.goto(-370, 0)
    ball.x_increase *= -1


r_paddle = Paddle((364, 0), "red")
l_paddle = Paddle((-370, 0), "blue")

r_score = Scoreboard((100, 250))
l_score = Scoreboard((-100, 250))

r_score.write_score()
l_score.write_score()

my_screen.listen()
my_screen.onkey(r_paddle.up, "Up")
my_screen.onkey(r_paddle.down, "Down")
my_screen.onkey(l_paddle.up, 'w')
my_screen.onkey(l_paddle.down, 's')

ball = Ball()

create_center_line()

delay = 0.1

run = True
while run:
    if delay < 0.03:
        delay = 0.07
    sleep(delay)
    my_screen.update()
    if ball.ycor() > 280 or ball.ycor() < -280:
        ball.bounce()
        delay -= 0.003

    if ball.xcor() > 344 and ball.distance(r_paddle) < 65 or ball.xcor() < -350 and ball.distance(l_paddle) < 65:
        ball.x_increase *= -1
        delay -= 0.001

    if ball.xcor() > 400:
        sleep(3)
        reset()
        delay = 0.1
        l_score.update_score()

    elif ball.xcor() < -400:
        sleep(3)
        reset()
        delay = 0.1
        r_score.update_score()

    ball.move()

my_screen.exitonclick()
