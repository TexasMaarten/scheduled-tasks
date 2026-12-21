import requests
import os
from dotenv import load_dotenv
from datetime import datetime, timezone
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def my_coordinates():

    load_dotenv()

    my_latitude = float(os.environ.get("MY_LAT"))
    my_longitude = float(os.environ.get("MY_LNG"))

    return (my_latitude, my_longitude)


def is_iss_overhead():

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
        "formatted": 0,
    }

    response = requests.get(url="https://api.sunrise-sunset.org/v2", params=parameters)
    response.raise_for_status()

    data = response.json()

    sunrise = data["sunrise"].split("T")[1].split("+")[0]
    sunset = data["sunset"].split("T")[1].split("+")[0]

    sunrise_hour = int(sunrise.split(":")[0])
    sunset_hour = int(sunset.split(":")[0])

    time_now = datetime.now(timezone.utc)

    return sunrise_hour <= time_now.hour <= sunset_hour


def send_telegram_alert(message: str) -> None:

    load_dotenv()

    token = os.environ.get("BOT_TOKEN")
    chat_id = os.environ.get("CHAT_ID")

    base_url = "https://" + "api." + "telegram.org"
    endpoint = f"/bot{token}/sendMessage"
    url = base_url + endpoint

    payload = {"chat_id": chat_id, "text": message, "parse_mode": "Markdown"}
    response = requests.post(url, json=payload, timeout=10)
    response.raise_for_status()
    print("Telegram alert sent!")


def is_sky_clear(max_cloud_cover: int = 30) -> bool:

    my_latitude, my_longitude = my_coordinates()

    parameters = {
        "latitude": my_latitude,
        "longitude": my_longitude,
        "current": "cloud_cover",
    }

    url = "https://" + "api." + "open-meteo.com" + "/v1/forecast"
    response = requests.get(url, params=parameters, timeout=10)
    response.raise_for_status()
    data = response.json()
    cloud_cover = data["current"]["cloud_cover"]

    return cloud_cover <= max_cloud_cover


def main() -> None:
    if (night_time() and is_sky_clear(max_cloud_cover=30) and is_iss_overhead()):
        send_telegram_alert("*Alert:* The ISS is currently visible in your sky.")

if __name__ == "__main__":
    main()
