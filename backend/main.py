from weather import get_weather
from scoring import score_weather


def main():

    start_hour = int(input("Enter starting hour: "))
    duration = int(input("Enter shift duration: "))

    weather_data = get_weather(start_hour, duration)

    scored_data = score_weather(weather_data)

    for hour in scored_data:
        print(hour)


if __name__ == "__main__":
    main()