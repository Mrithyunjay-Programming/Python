from tkinter import *
from PIL import ImageTk, Image

screen = Tk()
screen.title("Manager")
screen.geometry("600x600")
screen.config(background="white")

LOCK_IMG_FILE_PATH = "lock.jpg"
TEXT_FONT = ("Arial", 15)
PADDING_X = (30, 0)
PADDING_Y = 10
ENTRY_WIDTH = 40
ENTRY_FONT = ("Arial", 13)

resized_img = Image.open(LOCK_IMG_FILE_PATH).resize((270, 270))
lock_img = ImageTk.PhotoImage(resized_img)

lock = Label(image=lock_img)
lock.grid(column=0, row=0, pady=40)

website_text = Label(text="Website", font=TEXT_FONT, bg="white")
website_text.grid(column=0, row=1, padx=PADDING_X, pady=PADDING_Y)

email_username_text = Label(text="Email/Username", font=TEXT_FONT, bg="white")
email_username_text.grid(column=0, row=2, padx=PADDING_X, pady=PADDING_Y)

password_text = Label(text="Password", font=TEXT_FONT, bg="white")
password_text.grid(column=0, row=3, padx=PADDING_X, pady=PADDING_Y)

website_input = Entry(width=ENTRY_WIDTH, font=ENTRY_FONT)
website_input.grid(column=1, row=1, padx=10)

email_username_input = Entry(width=ENTRY_WIDTH, font=ENTRY_FONT)
email_username_input.grid(column=1, row=2)

password_input = Entry(width=ENTRY_WIDTH, font=ENTRY_FONT)
password_input.grid(column=1, row=3)

screen.mainloop()
