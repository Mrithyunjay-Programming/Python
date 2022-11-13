def factors():
    num = int(input("Enter a number: "))
    add = 1
    while True:
        if num % add == 0:
            print(add)
        if add == num:
            break        
        add += 1
factors()