from turtle import Screen
from time import sleep
from snake import Snake
from food import Food

my_screen = Screen()
my_screen.bgcolor("black")
my_screen.setup(width=600, height=600)
my_screen.title("Snake Game")
my_screen.tracer(0)

snake = Snake()

for x in range(0, 3):
    snake.turtles[x].goto(-20*x, 0)

run = True
my_screen.listen()

apple = Food()
apple.create_food()
apple.go_to_random_place()
while run:
    my_screen.update()
    sleep(0.08)

    snake.move()
    my_screen.onkey(snake.up, 'w')
    my_screen.onkey(snake.left, 'a')
    my_screen.onkey(snake.down, 's')
    my_screen.onkey(snake.right, 'd')
