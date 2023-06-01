from tkinter import *

window = Tk()
window.title("Kilometer, Miles converter")
window.geometry("320x100")

padding = (100, 5)
FONT_INPUT = ("Arial", 10)
FONT_LABEL = ("Arial", 14)


def miles_to_km(event):
    user_input_kilometers.delete(0, END)

    user_input_kilometers.insert(0, str(round(float(user_input_miles.get()) * 1.609344, 2)))


def km_to_miles(event):
    user_input_miles.delete(0, END)
    user_input_miles.insert(0, str(round(float(user_input_kilometers.get()) * 0.621371, 2)))


user_input_miles = Entry(width=10, font=FONT_INPUT)
user_input_miles.insert(0, 0)
user_input_miles.grid(column=0, row=0, padx=padding)
user_input_miles.bind("<Return>", miles_to_km)

miles_text = Label(text="Miles", font=FONT_LABEL)
miles_text.grid(column=1, row=0)

user_input_kilometers = Entry(width=10, font=FONT_INPUT)
user_input_kilometers.insert(0, 0)
user_input_kilometers.grid(column=0, row=1, padx=padding)
user_input_kilometers.bind("<Return>", km_to_miles)

miles_text = Label(text="Kilometres", font=FONT_LABEL)
miles_text.grid(column=1, row=1)

# convert_button = Button(text="Convert", command=convert)
# convert_button.grid(column=1, row=2, pady=2)

window.mainloop()
