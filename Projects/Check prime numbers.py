n = []
for y in range(0, 5):
    num = int(input("Enter a number: "))
    for x in range(2, num):
        if num % x == 0:
            break
    else:
        n.append(num)
print(n)