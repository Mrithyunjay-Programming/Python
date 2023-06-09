from tkinter import *
from PIL import ImageTk, Image
from data import Data
from scoreboard import Score

screen = Tk()
screen.title("Quiz - Computers")
screen.geometry("430x600")
screen.config(bg="#AFD3E2")

my_data = Data()

question_index = 0


def next_question():
    question_text.config(text=f"{my_data.get_questions()[question_index]}")


def change_bg_color(color):
    bg_text_frame.config(bg=color)
    question_text.config(bg=color)
    screen.update()
    screen.after(3000)
    bg_text_frame.config(bg="#19A7CE")
    question_text.config(bg="#19A7CE")
    screen.update()


def completed():
    question_text.config(text="You completed the test !")
    screen.update()
    screen.after(3000)
    screen.destroy()


def check_right():
    global question_index

    if question_index == 9:
        completed()

    elif my_data.get_answer()[question_index] == "True":
        # correct()
        print("Correct")
        my_score.update_score()

        change_bg_color("green")

    else:
        change_bg_color("red")

    question_index += 1
    next_question()


def check_wrong():
    global question_index

    if my_data.get_answer()[question_index] == "False":
        # correct()
        print("Correct")
        my_score.update_score()

        change_bg_color("green")

    else:
        change_bg_color("red")

    if question_index == 9:
        completed()

    question_index += 1
    next_question()


right_img_loc = "images/right.png"
right_img = ImageTk.PhotoImage(Image.open(right_img_loc).resize((85, 85)))
wrong_img_loc = "images/wrong.png"
wrong_img = ImageTk.PhotoImage(Image.open(wrong_img_loc).resize((85, 85)))

my_score = Score()

bg_text_frame = Frame(width=320, height=450, borderwidth=2, relief=GROOVE, bg="#19A7CE")
bg_text_frame.grid(column=0, row=1, columnspan=2, padx=(55, 0), pady=4)
bg_text_frame.pack_propagate(False)

question_text = Label(bg_text_frame, text=f"{my_data.get_questions()[question_index]}", font=("Ariel", 20),
                      wraplength=310, bg="#19A7CE", fg="#F6F1F1")
question_text.pack(expand=True)

right_btn = Button(image=right_img, borderwidth=0, bg="#AFD3E2", command=check_right)
right_btn.grid(column=0, row=2, padx=(110, 0))

wrong_btn = Button(image=wrong_img, borderwidth=0, bg="#AFD3E2", command=check_wrong)
wrong_btn.grid(column=1, row=2, padx=(0, 60))

screen.mainloop()
