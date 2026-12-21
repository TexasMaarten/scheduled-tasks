import requests
import os
from dotenv import load_dotenv
from datetime import datetime
import smtplib
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def my_coordinates():

    # retrieve my_coordinates

    load_dotenv()

    my_latitude = float(os.environ.get("MY_LAT"))
    my_longitude = float(os.environ.get("MY_LNG"))

    return (my_latitude, my_longitude)


def is_iss_overhead():

    # compare iss_coordinates to my_coordinates

    # retrieve iss coordinates

    iss_response = requests.get(url="http://api.open-notify.org/iss-now.json")
    iss_response.raise_for_status()
    iss_data = iss_response.json()

    iss_longitude = float(iss_data["iss_position"]["longitude"])
    iss_latitude = float(iss_data["iss_position"]["latitude"])

    my_latitude, my_longitude = my_coordinates()

    return (
        -5 <= my_latitude - iss_latitude <= 5
        and -5 <= my_longitude - iss_longitude <= 5
    )


def night_time():

    # retrieve local sunrise and sunset times

    my_latitude, my_longitude = my_coordinates()

    parameters = {
        "lat": my_latitude,
        "lng": my_longitude,
    }

    response = requests.get(url="https://api.sunrise-sunset.org/v2", params=parameters)
    response.raise_for_status()

    data = response.json()

    sunrise = data["sunrise"].split("T")[1].split("+")[0]
    sunset = data["sunset"].split("T")[1].split("+")[0]

    sunrise_hour = int(sunrise.split(":")[0])
    sunset_hour = int(sunset.split(":")[0])

    time_now = datetime.now().strftime("%H:%M:%S")

    return sunrise_hour <= time_now.hour <= sunset_hour


def send_telegram_alert(message: str) -> None:

    load_dotenv()

    token = os.environ.get("BOT_TOKEN")
    chat_id = os.environ.get("CHAT_ID")

    url = f"https://telegram.org{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message, "parse_mode": "Markdown"}
    response = requests.post(url, json=payload, timeout=10)
    response.raise_for_status()
    print("Telegram alert sent!")


def send_email(subject: str, body: str) -> None:

    load_dotenv()

    email_1 = os.environ.get("EMAIL_1")
    email_3 = os.environ.get("EMAIL_3")
    app_password = os.environ.get("APP_PASSWORD")

    with smtplib.SMTP_SSL("smtp.gmail.com") as connection:
        connection.starttls()
        connection.login(user=email_3, password=app_password)
        connection.sendmail(
            from_addr=email_3,
            to_addrs=email_1,
            msg=f"{subject}\n\n{body}",
        )


SECONDS_IN_1_MINUTE = 60  # 24 * 60 * 60


def main() -> None:

    print("Monitoring started. Press Ctrl+C to stop.")

    while True:
        time.sleep(SECONDS_IN_1_MINUTE)  # Wait 60 seconds before the next check

        try:
            if is_iss_overhead() and night_time():
                send_email(
                    Subject="ISS Visibility",
                    body="The ISS is currently visible in your sky.",
                )

                send_telegram_alert(
                    "*Alert:* The ISS is currently visible in your sky."
                )

                print(
                    "email & telegram alert was sent as notifications for current visibility of the ISS in your sky."
                )

                # break  # Remove 'break' if you want it to keep monitoring after sending

        except Exception as e:
            print(f"Error during check: {e}")


if __name__ == "__main__":
    main()
