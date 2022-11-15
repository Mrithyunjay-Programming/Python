import math

print("Hey, do you want to find which day it is by only the date ??")
date = int(input("Enter the date: "))
month = input("Enter the month: ")
year = int(input("Enter the year: "))

last_two_digits = str(year)[2:]
a = int(last_two_digits)/4
div = math.floor(a)
if year >= 1600 and year <= 1699:
    no_of_year = 6
elif year >= 1700 and year <= 1799:
    no_of_year = 4
elif year >= 1800 and year <= 1899:
    no_of_year = 2
elif year >= 1900 and year <= 1999:
    no_of_year = 0
elif year >= 2000 and year <= 2099:
    no_of_year = 6
else:
    print("WRONG YEAR")


if month.lower() == "january" or month == "1":
    no_of_month = 0
elif month.lower() == "february" or month == "2":
    no_of_month = 3
elif month.lower() == "march" or month == "3":
    no_of_month = 3
elif month.lower() == "april" or month == "4":
    no_of_month = 6
elif month.lower() == "may" or month == "5":
    no_of_month = 1
elif month.lower() == "june" or month == "6":
    no_of_month = 4
elif month.lower() == "july" or month == "7":
    no_of_month = 6
elif month.lower() == "august" or month == "8":
    no_of_month = 2
elif month.lower() == "september" or month == "9":
    no_of_month = 5
elif month.lower() == "october" or month == "10":
    no_of_month = 0
elif month.lower() == "november" or month == "11":
    no_of_month = 3
elif month.lower() == "december" or month == "12":
    no_of_month = 5
else:
    print("MONTH WRONG")
c = int(last_two_digits) + int(div) + date + no_of_month + no_of_year
tot = c % 7
if tot == 0:
    print("The day is sunday")
elif tot == 1:
    print("The day is monday")
elif tot == 2:
    print("The day is tuesday")
elif tot == 3:
    print("The day is wednesday")
elif tot == 4:
    print("The day is thursday")
elif tot == 5:
    print("The day is friday")
elif tot == 6:
    print("The day is saturday")
else:
    print("ERROR")