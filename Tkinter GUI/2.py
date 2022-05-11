from tkinter import *
#creating a window
root = Tk()

#creating a hello world and hey text label
myLabel = Label(root, text="Hello World")
myLabel2 = Label(root, text="Hey")

myLabel.grid(column=0, row=0)
myLabel2.grid(column=0, row=1)

root.mainloop()