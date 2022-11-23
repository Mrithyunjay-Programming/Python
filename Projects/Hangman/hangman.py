from words import *
import random

def get_word():
    global word
    word = random.choice(words)
    while " " in word or "-" in word:
        word = random.choice(words)
    print(word)

def game():
    get_word()

    letters = []
    y = 0
    for l in word:
        n = word[y]
        letters.append("_")
        y+=1
    run = True
    while run:
        letter = input("Enter the letter: ")
        print("")
        if letter in word:
            print("Right !!!")
            index = word.index(letter)
            letters[index] = letter
        else:
            print("Wrong !!!")
        print(letters)
game()
