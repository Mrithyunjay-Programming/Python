import random


def game():
    global number
    number = random.randint(0, 10)
    a = 1
    while a <= 5:

        guess = int(input("Guess the number between 0 - 10? "))
        if guess == number:
            print("You guessed it right... HOORAY")
            break
        elif a == 5:
            print("Your chance is over now...")
            no = input("Want to know the number (Y/N)? ").lower()
            if no == "y":
                print("The number was ", number)
            else:
                print("OK")
        else:
            print("Wrong")
        a += 1


game()
