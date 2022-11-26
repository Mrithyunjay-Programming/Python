from tkinter import *

root = Tk()
myLabel = Label(root, text="Hello World!")
label = Label(root, text="Hey there!")

myLabel.grid(row=1,column=0)
label.grid(row=0,column=1)

root.mainloop()