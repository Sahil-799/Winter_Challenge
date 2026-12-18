import requests


def get_weather(start_hour, duration):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": 30.97,
        "longitude": 76.47,
        "hourly": "temperature_2m,wind_speed_10m",
        "timezone": "Asia/Kolkata",
        "forecast_days": 2
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()
    # print(data)
    time = data["hourly"]["time"]
    temperature = data["hourly"]["temperature_2m"]
    wind_speed = data["hourly"]["wind_speed_10m"]
    # print(time)
    # print(temperature)
    # print(wind_speed)
    end_index = start_hour + duration 

    if not (0 <= start_hour <= 23 and duration > 0
            and end_index <= len(time)):
        raise ValueError("Invalid shift timing")

    weather_data = []
    
    for i in range(start_hour, end_index):

        weather_data.append({
            "time": time[i],
            "temperature": temperature[i],
            "wind_speed": wind_speed[i]
        })

    return weather_data


if __name__ == "__main__":

    start_hour = int(input("Enter starting hour: "))
    duration = int(input("Enter shift duration: "))

    result = get_weather(start_hour, duration)

    for hour in result:
        print(hour)

