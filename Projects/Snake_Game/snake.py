from turtle import Turtle


# Create the Snake class
class Snake:
    def __init__(self):
        self.turtles = []
        for x in range(0, 3):
            t = Turtle(shape="square")
            t.color("white")
            t.penup()
            t.speed("fastest")
            self.turtles.append(t)

    def move(self):
        """Moves the turtle"""
        for x in range(len(self.turtles) - 1, 0, -1):
            x_cord = self.turtles[x - 1].xcor()
            y_cord = self.turtles[x - 1].ycor()
            self.turtles[x].goto(x_cord, y_cord)

        self.turtles[0].forward(20)

    def create_new_snake(self):
        """Creates a new snake tail"""
        t = Turtle(shape="square")
        t.color("white")
        t.penup()
        t.speed("fastest")
        t.goto(self.turtles[-1].pos())
        self.turtles.append(t)

    def up(self):
        """Goes upwards"""
        if self.turtles[0].heading() != 270:
            self.turtles[0].setheading(90)

    def down(self):
        """Goes down"""
        if self.turtles[0].heading() != 90:
            self.turtles[0].setheading(270)

    def left(self):
        """Goes left"""
        if self.turtles[0].heading() != 0:
            self.turtles[0].setheading(180)

    def right(self):
        """Goes right"""
        if self.turtles[0].heading() != 180:
            self.turtles[0].setheading(0)
