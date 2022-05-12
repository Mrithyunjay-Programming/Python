from ast import In
from tkinter import *   
root = Tk()
root.title("Calculator")

Input = Entry(root, borderwidth=4, width=30)
Input.grid(row=0, column=0, columnspan=3)

def btn0():
    current = Input.get()
    Input.delete(0, END)
    Input.insert(0,current + "0")
def btn1():
    current = Input.get()
    Input.delete(0, END)
    Input.insert(0,current + "1")
def btn2():
    current = Input.get()
    Input.delete(0, END)
    Input.insert(0,current + "2")
def btn3():
    current = Input.get()
    Input.delete(0, END)
    Input.insert(0,current + "3")
def btn4():
    current = Input.get()
    Input.delete(0, END)
    Input.insert(0,current + "4")
def btn5():
    current = Input.get()
    Input.delete(0, END)
    Input.insert(0,current + "5")
def btn6():
    current = Input.get()
    Input.delete(0, END)
    Input.insert(0,current + "6")
def btn7():
    current = Input.get()
    Input.delete(0, END)
    Input.insert(0,current + "7")
def btn8():
    current = Input.get()
    Input.delete(0, END)
    Input.insert(0,current + "8")
def btn9():
    current = Input.get()
    Input.delete(0, END)
    Input.insert(0,current + "9")


BTN0 = Button(root, text="0", padx=25, pady=25, command=btn0)
BTN1 = Button(root, text="1", padx=25, pady=25, command=btn1)
BTN2 = Button(root, text="2", padx=25, pady=25, command=btn2)
BTN3 = Button(root, text="3", padx=25, pady=25, command=btn3)
BTN4 = Button(root, text="4", padx=25, pady=25, command=btn4)
BTN5 = Button(root, text="5", padx=25, pady=25, command=btn5)
BTN6 = Button(root, text="6", padx=25, pady=25, command=btn6)
BTN7 = Button(root, text="7", padx=25, pady=25, command=btn7)
BTN8 = Button(root, text="8", padx=25, pady=25, command=btn8)
BTN9 = Button(root, text="9", padx=25, pady=25, command=btn9)


BTN9.grid(row=1, column=0)
BTN8.grid(row=1, column=1)
BTN7.grid(row=1, column=2)
BTN6.grid(row=2, column=0)
BTN5.grid(row=2, column=1)
BTN4.grid(row=2, column=2)
BTN3.grid(row=3, column=0)
BTN2.grid(row=3, column=1)
BTN1.grid(row=3, column=2)
BTN0.grid(row=4, column=0)

root.mainloop()