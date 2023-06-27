import requests
from datetime import datetime

api_key = "d131d68431fa42aa0a75eb66749363fe"
ERODE_LAT = 11.341002108133337
ERODE_LONG = 77.70356657356258

PARAMETERS = {
    "lat": ERODE_LAT,
    "lon": ERODE_LONG,
    "appid": api_key
}


def weather_forecast(index):
    time = datetime.fromtimestamp(data[index]["dt"]).strftime("%d-%m %I:%M %p")
    weather = data[index]["weather"][0]["description"]

    return weather, time


def detailed_version():
    text = ""
    for x in range(16):
        weather_info = weather_forecast(x)[0]
        time_info = weather_forecast(x)[1]
        temperature = round(data[x]["main"]["temp"] - 272.15, 2)

        text += f"{time_info}: {weather_info}, {temperature}℃\n"

    return text

api_endpoint = "https://api.openweathermap.org/data/2.5/forecast"
telegram_api_endpoint = "https://api.telegram.org/bot5620279831:AAF0JrOlTi3v9peAhpyHLVgCDDDRi4EVAxE/sendMessage"

response = requests.get(url=api_endpoint, params=PARAMETERS)
response_json = response.json()

data = response_json["list"]

forecast_now = weather_forecast(0)
forecast_next = weather_forecast(1)
forecast_tomorrow = weather_forecast(8)

string = f"""\n\nThe weather is {forecast_now[0]} today at {forecast_now[1]}, and it will be {forecast_next[0]} at {forecast_next[1]}\n
The weather will be {forecast_tomorrow[0]} tomorrow at {forecast_tomorrow[1]}

Details:\n{detailed_version()}"""

TELEGRAM_PARAMETERS = {
    "chat_id": 5110791143,
    "text": string
}
send_message = requests.get(url=telegram_api_endpoint, params=TELEGRAM_PARAMETERS)
