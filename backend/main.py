import math
import requests

from weather import get_weather
from scoring import score_weather
from scheduler import generate_schedule


def main():

    try:

        # -----------------------------
        # GUARD REGISTRATION
        # -----------------------------

        guards = []

        n = int(input("Enter number of guards: "))

        if n <= 0:
            print("Invalid number of guards")
            return

        for i in range(n):

            name = input(
                f"Enter guard {i+1} name: "
            ).strip()

            while not name or name.lower() in [
                guard.lower() for guard in guards
            ]:

                name = input(
                    "Enter a unique non-empty name: "
                ).strip()

            guards.append(name)

        # -----------------------------
        # LOCATION REGISTRATION
        # -----------------------------

        locations = {}

        number_of_locations = int(
            input("\nEnter number of locations: ")
        )

        if number_of_locations <= 0:
            print("Invalid number of locations")
            return

        for i in range(number_of_locations):

            print(f"\n--- Location {i+1} ---")

            location_name = input(
                "Enter location name: "
            ).strip()

            while not location_name or location_name.lower() in [
                name.lower() for name in locations
            ]:

                location_name = input(
                    "Enter a unique location name: "
                ).strip()

            count = int(
                input("Enter guards required per hour: ")
            )

            if count <= 0:
                print("Invalid guard requirement")
                return

            multiplier = float(
                input("Enter workload multiplier: ")
            )

            if not math.isfinite(multiplier) or multiplier <= 0:
                print("Invalid workload multiplier")
                return

            locations[location_name] = {
                "count": count,
                "multiplier": multiplier
            }

        # -----------------------------
        # SHIFT DETAILS
        # -----------------------------

        start_hour = int(
            input("\nEnter starting hour (0-23): ")
        )

        duration = int(
            input("Enter shift duration: ")
        )

        if not (0 <= start_hour <= 23):
            print("Invalid starting hour")
            return

        if duration <= 0 or start_hour + duration > 48:
            print("Invalid shift duration")
            return

        # -----------------------------
        # STAFFING VALIDATION
        # -----------------------------

        required_guards = sum(
            location["count"]
            for location in locations.values()
        )

        if duration > 1:
            minimum_guards = required_guards * 2
        else:
            minimum_guards = required_guards

        if len(guards) < minimum_guards:

            print("\n--- INSUFFICIENT STAFF ---")
            print("Available guards:", len(guards))
            print("Required guards:", minimum_guards)
            print("Shortage:", minimum_guards - len(guards))

            return

        # -----------------------------
        # WEATHER API
        # -----------------------------

        weather_data = get_weather(
            start_hour, duration
        )

        # -----------------------------
        # WEATHER SCORING
        # -----------------------------

        scored_data = score_weather(weather_data)

        # -----------------------------
        # SCHEDULE GENERATION
        # -----------------------------

        result = generate_schedule(
            guards,
            scored_data,
            locations
        )

        # -----------------------------
        # DISPLAY DUTY SCHEDULE
        # -----------------------------

        print("\n" + "=" * 70)
        print("                 WINTERSHIFT DUTY SCHEDULE")
        print("=" * 70)

        print(
            f"{'Time':<20}"
            f"{'Location':<20}"
            f"{'Guard':<18}"
            f"{'Score':<10}"
        )

        print("-" * 70)

        for duty in result["schedule"]:

            print(
                f"{duty['time']:<20}"
                f"{duty['location']:<20}"
                f"{duty['guard']:<18}"
                f"{duty['score']:<10.2f}"
            )

        # -----------------------------
        # DISPLAY FINAL WORKLOAD
        # -----------------------------

        print("\n" + "=" * 40)
        print("           FINAL WORKLOAD")
        print("=" * 40)

        for guard, workload in result["workload"].items():

            print(f"{guard:<20} {workload:.2f}")

        # -----------------------------
        # DISPLAY SUMMARY
        # -----------------------------

        print("\n--- SCHEDULE SUMMARY ---")

        print("Total guards:", len(guards))
        print("Total locations:", len(locations))
        print("Shift duration:", duration, "hours")
        print("Outdoor guards per hour:", required_guards)
        print("Workload spread:", result["spread"])

    except requests.exceptions.RequestException as error:

        print("Weather API Error:", error)

    except ValueError as error:

        print("Input Error:", error)


if __name__ == "__main__":
    main()