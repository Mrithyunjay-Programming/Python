f = open("demo.txt", 'r')
f2 = open("acb", "a")
for data in f:
    f2.write(data)