from tkinter import ttk
import tkinter as tk

# Create a window
root = tk.Tk()
root.geometry("500x500")

# Create style Object
style = ttk.Style()
style.configure("TButton", font=("Calibri", 20, "bold"), borderwidth=4)
# Changes will be reflected
# by the movement of mouse.
style.map("TButton", foreground=[("active", "disabled", "green")],
          background=[("active", "black")])

# Button 1
btn1 = ttk.Button(root, text="Quit!", command=root.destroy)
btn1.grid(row=0, column=3, padx=100)

# Button 2
btn2 = ttk.Button(root, text="Click me!")
btn2.grid(row=1, column=3, pady=10, padx=100)

# Start tkinter's main loop
root.mainloop()