import pandas

data = pandas.read_csv("C:/Users/Mrithyunjay A/Downloads/squirrel_data.csv")
squirrel_data = {
    "Fur Color": ["gray", "cinnamon", "black"],
    "Count": []
}

gray_count = 0
cinnamon_count = 0
black_count = 0
fur_colors = data["Primary Fur Color"]
for color in fur_colors:
    if color == "Gray":
        gray_count += 1

    elif color == "Cinnamon":
        cinnamon_count += 1

    else:
        black_count += 1

squirrel_data["Count"].append(gray_count)
squirrel_data["Count"].append(cinnamon_count)
squirrel_data["Count"].append(black_count)


print(squirrel_data)
squirrel_data_frame = pandas.DataFrame(squirrel_data)
print(squirrel_data_frame)