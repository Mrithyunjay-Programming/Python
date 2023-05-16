from turtle import Turtle

# Variables needed for the text
FONT = ("Courier", 15, "normal")
ALIGN = "center"


# Creates class Scoreboard
class Scoreboard(Turtle):
    def __init__(self):
        # Initializes the super class Turtle
        super().__init__()
        self.level = 1

        self.penup()
        self.hideturtle()
        self.color("black")
        self.write_level()

    def write_level(self):
        """Writes level text onto the screen"""
        self.goto(-240, 270)
        self.write(f"Level: {self.level}", True, ALIGN, FONT)

    def next_level(self):
        """Clears the level text and rewrites it again with level increased by 1"""
        self.level += 1
        self.clear()
        self.write_level()

    def game_over(self):
        """Writes Game Over text in the center of the screen"""
        self.goto(0, 0)
        self.write("Game Over!", True, ALIGN, FONT)
