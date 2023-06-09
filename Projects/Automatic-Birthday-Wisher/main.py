import pandas
import smtplib
import datetime
import random

# Get the current time
now = datetime.datetime.now()
csv_data = pandas.read_csv("birthdays.csv")

today_month = now.month
today_day = now.day

months = csv_data["month"].to_dict()
days = csv_data["day"].to_dict()

# print(months)
# print(days)

MAIL_USERNAME = "AMrithyunjay@outlook.com"
MAIL_PASSWORD = "tlbmijzrcsmasywy"


def get_email(person):
    name = person["name"]
    email = person["email"]

    letter_loc = f"letter_templates/letter_{random.randint(1, 3)}.txt"
    with open(letter_loc) as letter:
        new_letter = letter.read().replace("[NAME]", name)
        send_email(email, new_letter, name)


def send_email(to_mail, letter, name):
    with smtplib.SMTP("smtp-mail.outlook.com") as connection:
        connection.starttls()
        connection.login(MAIL_USERNAME, MAIL_PASSWORD)
        connection.sendmail(MAIL_USERNAME, to_mail, f"Subject:Happy Birthday {name}\n\n{letter}")
    print(f"Sent Email to {name}")


for x in range(0, len(months)):
    if months[x] == today_month and days[x] == today_day:
        person_df = csv_data.iloc[x]
        # print(person_df)
        person_dict = person_df.to_dict()
        # print(person_dict)
        get_email(person_dict)
