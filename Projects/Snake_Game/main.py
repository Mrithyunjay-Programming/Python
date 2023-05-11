from turtle import Screen, Turtle
from time import sleep
from snake import Snake
from food import Food

# Initialise the screen
my_screen = Screen()
my_screen.bgcolor("black")
my_screen.setup(width=600, height=600)
my_screen.title("Snake Game")
my_screen.tracer(0)

snake = Snake()

# Arrange the turtles in place when the game starts
for x in range(0, 3):
    snake.turtles[x].goto(-20 * x, 0)

my_screen.listen()

# Create the food turtle
apple = Food()
apple.create_food()
apple.go_to_random_place()

# Create the text turtle
text = Turtle()
text.color("white")
text.penup()
text.goto(-230, 275)
text.hideturtle()

score = 0

run = True
def update_score():
    """Updates the score by adding 1 to it and clearing the screen"""
    global score
    score += 1
    text.undo()
    text.write(f"Score: {score}", True, align="right", font=('arial', 10, 'normal'))


# Write Score to the screen
text.write(f"Score: {score}", True, align="right", font=('arial', 10, 'normal'))

while run:
    my_screen.update()
    sleep(0.1)

    # detect collision with food
    if snake.turtles[0].distance(apple) < 15:
        apple.go_to_random_place()
        snake.create_new_snake()
        update_score()

    # detect collision with the walls
    if snake.turtles[0].xcor() > 270 or snake.turtles[0].xcor() < -270 or snake.turtles[0].ycor() > 280 or \
            snake.turtles[0].ycor() < -270:
        run = False

    # detect collision with turtle tail
    for turtle in snake.turtles[1:]:
        if snake.turtles[0].distance(turtle) < 10:
            run = False

    # move the turtle
    snake.move()
    # Detect keypresser and move it accordingly
    my_screen.onkey(snake.up, "Up")
    my_screen.onkey(snake.left, "Left")
    my_screen.onkey(snake.down, "Down")
    my_screen.onkey(snake.right, 'Right')

text.goto(0, 0)
text.write("Game Over!", align="center", font=("arial", 30, 'normal'))
my_screen.exitonclick()
