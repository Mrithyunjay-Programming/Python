from tkinter import *
from tkinter import messagebox
from PIL import ImageTk, Image
import random
import json

screen = Tk()
screen.title("Manager")
screen.geometry("600x600")
screen.config(background="white")
screen.resizable(False, False)

LOCK_IMG_FILE_PATH = "lock.jpg"
TEXT_FONT = ("Arial", 15)
PADDING_X = (30, 0)
PADDING_Y = 10
ENTRY_WIDTH = 40
ENTRY_FONT = ("Arial", 14)

LETTERS = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v',
           'w', 'x', 'y', 'z', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R',
           'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
NUMBERS = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
SYMBOLS = ['!', '#', '$', '%', '&', '(', ')', '*', '+']


def add_credentials():
    gen_password_btn.config(state=ACTIVE)

    website = website_input.get()
    username_email = email_username_input.get()
    password = password_input.get()

    data = {
        website.title(): {
            "username/email": username_email,
            "password": password
        }
    }

    if len(website.replace(" ", "")) == "" or username_email.replace(" ", "") == "" or password.replace(" ", "") == "":
        messagebox.showerror("Error", "Please fill all the required information!")

    else:
        try:
            with open("data.json", 'r') as file:
                try:
                    new_data = json.load(file)

                except json.decoder.JSONDecodeError:
                    new_data = data

        except FileNotFoundError:
            open("data.json", 'w')

        else:
            new_data.update(data)

        with open("data.json", 'w') as file:
            json.dump(new_data, file, indent=3)



        website_input.delete(0, END)
        email_username_input.delete(0, END)
        password_input.delete(0, END)


def gen_password():
    gen_password_btn.config(state=DISABLED)
    password = ""
    for x in range(50):
        letter = random.choice(LETTERS)
        number = random.choice(NUMBERS)
        symbol = random.choice(SYMBOLS)
        if random.choice((True, False)):
            password += random.choice([letter, number, symbol])

    password_input.delete(0, END)
    password_input.insert(0, password)
    screen.clipboard_clear()
    screen.clipboard_append(password)


def search():
    website = website_input.get().title()

    if website.replace(" ", "") == "":
        messagebox.showerror("Error", "Please fill the website's name information!")

    else:
        with open("data.json") as file:
            try:
                data = json.load(file)
                info = data[website]

            except KeyError or json.decoder.JSONDecodeError:
                messagebox.showerror("Error", "No credentials found, Please add it or check your website name")

            else:
                messagebox.showinfo("Credentials",
                                    f"Username/Email: {info['username/email']}\nPassword: {info['password']}")


resized_img = Image.open(LOCK_IMG_FILE_PATH).resize((270, 270))
lock_img = ImageTk.PhotoImage(resized_img)

lock = Label(image=lock_img)
lock.grid(column=1, row=0, pady=40, sticky='w')

website_text = Label(text="Website", font=TEXT_FONT, bg="white")
website_text.grid(column=0, row=1)
email_username_text = Label(text="Username/Email", font=TEXT_FONT, bg="white")
email_username_text.grid(column=0, row=2, padx=(9, 19), pady=15)
password_text = Label(text="Password", font=TEXT_FONT, bg="white")
password_text.grid(column=0, row=3)

website_input = Entry(width=19, font=ENTRY_FONT, borderwidth=2)
website_input.grid(column=1, row=1, sticky='w')
website_input.focus()
email_username_input = Entry(width=35, font=ENTRY_FONT, borderwidth=2)
email_username_input.grid(column=1, row=2)
password_input = Entry(width=19, font=ENTRY_FONT, borderwidth=2)
password_input.grid(column=1, row=3, sticky='w')

gen_password_btn = Button(text="Generate Password", width=20, font=("Arial", 10), borderwidth=3, command=gen_password)
gen_password_btn.grid(column=1, row=3, sticky='e')
create_btn = Button(text="Create", width=20, font=("Arial", 13), borderwidth=3, command=add_credentials)
create_btn.grid(column=1, row=4, pady=20, sticky='w')
search_btn = Button(text="Search", width=20, font=("Arial", 10), borderwidth=3, command=search)
search_btn.grid(column=1, row=1, sticky='e')

screen.mainloop()
