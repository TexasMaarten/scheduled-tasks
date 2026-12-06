
import smtplib
from dotenv import load_dotenv
import os
import random
import datetime as dt
import pandas as pd


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BIRTHDAYS_FILE = os.path.join(BASE_DIR, "birthdays.csv")


def generate_text():

    RANDOM_LETTER = os.path.join(
        BASE_DIR, f"./letter_templates/letter_{random.randint(1, 3)}.txt"
    )

    with open(RANDOM_LETTER, "r", encoding="utf-8") as file:
        return file.read()


def check_matches():

    data = pd.read_csv(BIRTHDAYS_FILE)
    data["full date"] = pd.to_datetime(data[["year", "month", "day"]])

    now = dt.datetime.now()

    matches = data[
        (data["full date"].dt.month == now.month)
        & (data["full date"].dt.day == now.day)
    ]

    if not matches.empty:
        send_email(matches)


def send_email(matches):

    load_dotenv()

    email_3 = os.environ.get("MY_EMAIL")
    app_password = os.environ.get("MY_PASSWORD")

    for index, row in matches.iterrows():
        name = row["name"].strip()
        email_birthday = row["email"].strip()

        email_1 = os.environ.get(str(email_birthday))

        personalized_content = generate_text().replace("[NAME]", name)

        with smtplib.SMTP_SSL("smtp.gmail.com") as connection:
            connection.login(user=email_3, password=app_password)
            connection.sendmail(
                from_addr=email_3,
                to_addrs=email_1,
                msg=f"Subject:Congratulations!\n\n{personalized_content}",
            )


check_matches()
