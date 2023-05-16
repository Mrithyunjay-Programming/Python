from turtle import Turtle

# Creates variables for the
STARTING_POSITION = (0, -280)
MOVE_DISTANCE = 10


# Creates class Player
class Player(Turtle):
    def __init__(self):
        # Initializes the super class Turtle
        super().__init__()
        # Initializes the player
        self.shape("turtle")
        self.setheading(90)
        self.penup()
        self.goto(0, -250)

    def move(self):
        """Moves the turtle forward by 10 pixels"""
        self.forward(MOVE_DISTANCE)
