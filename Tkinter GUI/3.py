from cgitb import text
from struct import pack
from tkinter import *
#creating a window
root = Tk()

def myFunction():
    MyLabel = Label(root, text="Hi " + e.get())
    MyLabel.grid(column=0, row=2)

myButton = Button(root, text="Who Are You", padx=10, pady=5, command=myFunction)
e = Entry(root)

e.grid(column=0, row=0)
myButton.grid(column=0, row=1)

root.mainloop()