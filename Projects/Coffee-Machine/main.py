MENU = {
    "espresso": {
        "ingredients": {
            "water": 50,
            "coffee": 18,
        },
        "cost": 1.5,
    },
    "latte": {
        "ingredients": {
            "water": 200,
            "milk": 150,
            "coffee": 24,
        },
        "cost": 2.5,
    },
    "cappuccino": {
        "ingredients": {
            "water": 250,
            "milk": 100,
            "coffee": 24,
        },
        "cost": 3.0,
    }
}

resources = {
    "water": 300,
    "milk": 200,
    "coffee": 100,
}


def print_report():
    print(f"Water: {resources['water']}ml")
    print(f"Milk: {resources['milk']}ml")
    print(f"Coffee: {resources['coffee']}g")
    print(f"Money: {total_money}")


def resources_efficient(coffee):
    global milk_amount
    global coffee_amount
    global water_amount

    water_amount = MENU[f"{coffee}"]["ingredients"]["water"]
    if coffee != "espresso":
        milk_amount = MENU[f"{coffee}"]["ingredients"]["milk"]
    coffee_amount = MENU[f"{coffee}"]["ingredients"]["coffee"]

    if water_amount > resources["water"]:
        return "water"
    elif coffee != "espresso" and milk_amount > resources["milk"]:
        return "milk"
    elif coffee_amount > resources["coffee"]:
        return "coffee"
    else:

        return True


def make_coffee(coffee):
    resources["water"] -= water_amount
    if coffee != "espresso":
        resources["milk"] -= milk_amount
    resources["coffee"] -= coffee_amount


total_money = 0.


def get_change(coffee):
    global total_money
    global user_money
    user_quarter = int(input("Quarters: "))
    user_dimes = int(input("Dimes: "))
    user_nickles = int(input("Nickles: "))
    user_pennies = int(input("Pennies: "))

    user_money = (user_quarter * 0.25) + (user_dimes * 0.1) + (user_nickles * 0.05) + (user_pennies * 0.01)

    user_change = user_money - MENU[f"{coffee}"]["cost"]
    user_change_rounded = round(user_change, 4)
    return user_change_rounded


def coffee_machine():
    global total_money
    user_choice = input("What would you like? (espresso/latte/cappuccino) ")

    if user_choice == "report":
        print_report()

    else:
        resources_efficient_feedback = resources_efficient(user_choice)

        if resources_efficient_feedback == True:
            change = get_change(user_choice)
            if change >= 0:
                make_coffee(user_choice)
                total_money += user_money
                print(f"Here is your {user_choice}. Enjoy!")
                if change != 0:
                    print(f"Your change: {change}")
                print("Thank you come visit us again")
            elif change < 0:
                print(f"Sorry, money not enough to buy {user_choice}, money refunded")

        else:
            print(f"Not enough {resources_efficient_feedback}. Please come visit us again")
            return
    coffee_machine()


coffee_machine()
