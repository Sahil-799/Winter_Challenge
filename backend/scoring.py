def calculate_score(temperature, wind_speed):

    base_score = 1
    reference_temperature = 15

    temperature_weight = 0.5
    wind_weight = 0.1

    temperature_score = max(
        0, reference_temperature - temperature
    ) * temperature_weight

    wind_score = wind_speed * wind_weight

    total_score = base_score + temperature_score + wind_score

    return round(total_score, 2)


def score_weather(weather_data):

    scored_data = []

    for hour in weather_data:

        score = calculate_score(
            hour["temperature"],
            hour["wind_speed"]
        )

        scored_data.append({
            "time": hour["time"],
            "temperature": hour["temperature"],
            "wind_speed": hour["wind_speed"],
            "score": score
        })

    return scored_data