from tkinter import *
from PIL import ImageTk, Image
import time

screen = Tk()
screen.geometry("700x600")
screen.title("Pomodoro")

TEXT_FONT = ("Courier New", 40)
TIME_FONT = ("Courier", 30, "bold")

work_time_min = 25
break_time_min = 5
big_break_time_min = 20

completed = 0

tomato_img = ImageTk.PhotoImage(Image.open("images/tomato.png"))
tick_img = ImageTk.PhotoImage(Image.open("images/tick.png").resize((20, 20)))


def game():
    def count(amount_of_time):
        while amount_of_time >= 0:
            minute, sec = divmod(amount_of_time, 60)
            time_text.config(text=f"{minute}:{sec}")

            screen.update()
            time.sleep(1)

            amount_of_time -= 1

    def timer():
        title_text.config(text="Work")

        work_count = work_time_min * 60
        count(work_count)

        title_text.config(text="Break")

        break_count = break_time_min * 60
        count(break_count)

    def countdown():
        global completed

        start_btn.config(state=DISABLED)
        for x in range(0, 4):
            timer()
            tick = Label(image=tick_img)
            x = 250 + x * 20
            tick.place(x=x, y="430")

        title_text.config(text="Big Break!")
        count(big_break_time_min * 60)
        countdown()

    def reset():
        game()

    tomato = Label(image=tomato_img)
    tomato.place(x="95", y="40")

    title_text = Label(text="Timer", font=TEXT_FONT)
    title_text.place(x="280", y="25")

    start_btn = Button(text="Start", width=10, borderwidth=2, bg="#a9f5ad", command=countdown)
    start_btn.place(x="230", y="400")

    reset_btn = Button(text="Reset", width=10, borderwidth=2, bg="#a9f5ad", command=reset)
    reset_btn.place(x="390", y="400")

    time_text = Label(font=TIME_FONT, bg="#df4118", fg="white")
    time_text.place(x="290", y="300")


game()
screen.mainloop()
