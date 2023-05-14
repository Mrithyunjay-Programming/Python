from turtle import Turtle


class Snake:
    def __init__(self):
        self.turtles = []
        for x in range(0, 3):
            t = Turtle(shape="square")
            t.color("white")
            t.penup()
            t.speed("slowest")
            self.turtles.append(t)

    def move(self):
        for x in range(len(self.turtles) - 1, 0, -1):
            x_cord = self.turtles[x - 1].xcor()
            y_cord = self.turtles[x - 1].ycor()
            self.turtles[x].goto(x_cord, y_cord)

        self.turtles[0].forward(20)

    def up(self):
        if self.turtles[0].heading() != 270:
            self.turtles[0].setheading(90)

    def down(self):
        if self.turtles[0].heading() != 90:
            self.turtles[0].setheading(270)

    def left(self):
        if self.turtles[0].heading() != 0:
            self.turtles[0].setheading(180)

    def right(self):
        if self.turtles[0].heading() != 180:
            self.turtles[0].setheading(0)

