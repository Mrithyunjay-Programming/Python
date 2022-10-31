money = 1000
withdraw_no = 0
transaction_no = 0
def login():
    print("Welcome to JAY's BANK,")
    while True:
        username = input("Enter your username: ")
        pin = int(input("Enter your pin: "))
        if username == "jay123" and pin == 123:
            print("Login Success")
            print("Welcome Jay \n")
            break
        else:
            print("Login failed, Try again ! \n")

def check_money():
    print("You have $", money,"in you account")

def check_balance():
    withdraw_check_balance = input("Do you want to check your balance (Y/N) ? ")
    if withdraw_check_balance.lower() == "y":
        check_money()
    elif withdraw_check_balance.lower() == "n":
        pass

def withdraw(WM):
    global money
    global withdraw_no
    money -= WM
    withdraw_no += 1
    

def add_money(AM):
    global money
    global transaction_no
    money += AM
    transaction_no += 1
    

def main():
    global money
    global transaction_no
    global withdraw_no    
    login()
    while True:
        print("")
        print("\nWithdraw(1)\nCheck balance(2)\nAccount statement(3)\nAdd money(4)\nQuit(5)\n")
        task = int(input("What do you want to do ? "))

        if task == 1:
            withdraw_money = int(input("How much money do you want to withdraw ? "))
            print("Ok...")
            withdraw(withdraw_money)
            if money < 0:
                print("Sorry, Transaction failed. Your withdraw money is higher than the balance...")
                money += withdraw_money
            else:
                check_balance()

        elif task == 4:
            add_money_transaction = int(input("How much money do you want to add ? "))
            print("Ok...")
            add_money(add_money_transaction)

        elif task == 2:
            check_money()

        elif task == 5:
            print("Please come again...")
            break
        
        elif task == 3:
            print("You have made", withdraw_no, "withdrawals")
            print("You have made", transaction_no, "transactions")

        
               
        

if __name__ == "__main__":
    main()