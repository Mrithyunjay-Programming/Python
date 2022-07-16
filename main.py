i = True
while i:
    inp = input(">")
    command = inp.lower()
    if command == "help":
        print("""
        start - to start the car
        stop - to stop the car
        quit - to quit
        """)
    elif command == "stop":
        print("Car Stopped")
    elif command == "start":
        print("Car started... Ready to go!!")
    elif command == "quit":
        break
    else:
        print("Sorry i cant understand")

