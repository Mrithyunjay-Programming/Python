import random
from tkinter import *
import pandas
import time

BACKGROUND_COLOR = "#B1DDC6"

screen = Tk()
screen.config(bg=BACKGROUND_COLOR)
screen.title("Flash Card")
screen.config(padx=50, pady=50)

card_front_img_loc = "images/card_front.png"
card_back_img_loc = "images/card_back.png"
right_img_loc = "images/right.png"
wrong_img_loc = "images/wrong.png"

card_front_img = PhotoImage(file=card_front_img_loc)
card_back_img = PhotoImage(file=card_back_img_loc)

right_img = PhotoImage(file=right_img_loc)
wrong_img = PhotoImage(file=wrong_img_loc)

chosen_index = []

words_csv = pandas.read_csv("data/french_words.csv")
french_words = words_csv["French"].to_list()
english_words = words_csv["English"].to_list()


def random_word():
    global chosen_index
    while True:
        index = random.randint(0, 100)
        if index not in chosen_index:
            french_word = french_words[index]
            english_word = english_words[index]
            return french_word, english_word


words = ()


def card_front():
    global words

    words = random_word()
    right.config(state=DISABLED)
    wrong.config(state=DISABLED)
    canvas.itemconfig(image, image=card_front_img)
    canvas.itemconfig(language_text, text="French")
    canvas.itemconfig(word, text=words[0])


def card_back():
    right.config(state=ACTIVE)
    wrong.config(state=ACTIVE)
    canvas.itemconfig(image, image=card_back_img)
    canvas.itemconfig(language_text, text="English")
    canvas.itemconfig(word, text=words[1])


def game():
    if len(chosen_index) < len(french_words):
        card_front()
        screen.update()
        time.sleep(3)
        card_back()
        screen.update()

    else:
        screen.destroy()
        print("Wow, You completed all the words and now you are ready to speak French!!")


def already_knew():
    global chosen_index
    chosen_index.append(french_words.index(words[0]))
    game()


canvas = Canvas(width=800, height=526, bg=BACKGROUND_COLOR, highlightbackground=BACKGROUND_COLOR)
canvas.grid(column=0, row=0, columnspan=2)

image = canvas.create_image(400, 263)

language_text = canvas.create_text(400, 150, font=("Arial", 40, "italic"))
word = canvas.create_text(400, 263, font=("Arial", 60, "bold"))

right = Button(image=right_img, bg=BACKGROUND_COLOR, borderwidth=0, command=already_knew)
right.grid(column=1, row=1)

wrong = Button(image=wrong_img, bg=BACKGROUND_COLOR, borderwidth=0, command=game)
wrong.grid(column=0, row=1)

game()

screen.mainloop()
