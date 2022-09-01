import random

Nice

loop = 1
player_score = 0
computer_score = 0

while loop <= 5:
    user_input = input("Rock! Paper! Scissors! Shoot - ").lower()

    choices = ["rock", "paper", "scissors"]
    computer_choice = random.choice(choices)
    r = "rock"
    p = "paper"
    s = "scissors"
    print("Player -", user_input)
    print("Computer -", computer_choice)
    if user_input == r and computer_choice == r:
        print("Draw")
        print("")
    elif user_input == r and computer_choice == p:
        print("Computer wins !!!")
        print("")
        computer_score += 1
    elif user_input == r and computer_choice == s:
        print("Player wins !!!")
        print("")
        player_score += 1
    elif user_input == p and computer_choice == r:
        print("Player wins !!!")
        print("")
        player_score += 1
    elif user_input == p and computer_choice == p:
        print("Draw")
        print("")
    elif user_input == p and computer_choice == s:
        print("Computer wins !!!")
        print("")
        computer_score += 1
    elif user_input == s and computer_choice == r:
        print("Computer wins !!!")
        print("")
        computer_score += 1
    elif user_input == s and computer_choice == p:
        print("Player wins !!!")
        print("")
        player_score += 1
    elif user_input == s and computer_choice == s:
        print("Draw")
        print("")
    else:
        print("Sorry I can't understand that...")
        print("")
    print("Player score:", player_score)
    print("Computer score:", computer_score)
    print("")
    if loop == 5:
        a = input("Want to play more(Y/N) ?? ").lower()
        if a == "y":
            print("Ok")
            loop = 0
        else:
            print("Bye Bye")
            break
    loop+=1