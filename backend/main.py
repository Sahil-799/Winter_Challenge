import math
import requests

from weather import get_weather
from scoring import score_weather
from scheduler import generate_schedule
from storage import load_workload, save_workload
from emergency import emergency_reschedule


def display_schedule(result, guards):

    print("\n" + "=" * 75)
    print("                 WINTERSHIFT DUTY SCHEDULE")
    print("=" * 75)

    print(
        f"{'Time':<20}"
        f"{'Location':<20}"
        f"{'Guard':<18}"
        f"{'Score':<10}"
    )

    print("-" * 75)

    for duty in result["schedule"]:

        print(
            f"{duty['time']:<20}"
            f"{duty['location']:<20}"
            f"{duty['guard']:<18}"
            f"{duty['score']:<10.2f}"
        )

    print("\n--- WORKLOAD COMPARISON ---")

    print(
        f"{'Guard':<16}"
        f"{'Previous':<14}"
        f"{'Current':<14}"
        f"{'Total':<14}"
    )

    print("-" * 58)

    for guard in guards:

        print(
            f"{guard:<16}"
            f"{result['initial_workload'][guard]:<14.2f}"
            f"{result['shift_workload'][guard]:<14.2f}"
            f"{result['workload'][guard]:<14.2f}"
        )

    print(
        "\nCumulative workload spread:",
        result["spread"]
    )


def main():

    try:

        # Guard registration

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

        # Location registration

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
                input("Guards required per hour: ")
            )

            if count <= 0:
                print("Invalid guard count")
                return

            multiplier = float(
                input("Enter workload multiplier: ")
            )

            if not math.isfinite(multiplier) or multiplier <= 0:
                print("Invalid multiplier")
                return

            locations[location_name] = {
                "count": count,
                "multiplier": multiplier
            }

        # Shift details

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

        # Staffing validation

        required_guards = sum(
            location["count"]
            for location in locations.values()
        )

        minimum_guards = (
            required_guards * 2
            if duration > 1
            else required_guards
        )

        if len(guards) < minimum_guards:

            print("\n--- INSUFFICIENT STAFF ---")
            print("Available guards:", len(guards))
            print("Required guards:", minimum_guards)
            print("Shortage:", minimum_guards - len(guards))

            return

        # Load historical workload

        previous_workload = load_workload()

        print("\n--- PREVIOUS WORKLOAD ---")

        for guard in guards:

            print(
                guard,
                previous_workload.get(guard, 0)
            )

        # Fetch weather

        weather_data = get_weather(
            start_hour, duration
        )

        # Calculate weather scores

        scored_data = score_weather(weather_data)

        # Generate original schedule

        result = generate_schedule(
            guards,
            scored_data,
            locations,
            previous_workload
        )

        display_schedule(result, guards)

        # Emergency rescheduling

        unavailable_guards = set()

        last_completed_hours = 0

        while True:

            emergency = input(
                "\nEmergency rescheduling required? (y/n): "
            ).strip().lower()

            if emergency == "n":
                break

            if emergency != "y":
                print("Please enter y or n")
                continue

            completed_hours = int(
                input("Enter completed duty hours: ")
            )

            if not last_completed_hours <= completed_hours < duration:

                print("Invalid completed hours")
                continue

            print("\nRegistered guards:")

            for guard in guards:
                print("-", guard)

            unavailable_input = input(
                "\nEnter unavailable guards separated by commas: "
            )

            entered_names = [
                name.strip()
                for name in unavailable_input.split(",")
                if name.strip()
            ]

            guard_lookup = {
                guard.lower(): guard
                for guard in guards
            }

            if not entered_names:
                print("Enter at least one guard")
                continue

            if any(
                name.lower() not in guard_lookup
                for name in entered_names
            ):
                print("Invalid guard name")
                continue

            new_unavailable = {
                guard_lookup[name.lower()]
                for name in entered_names
            }

            proposed_unavailable = (
                unavailable_guards | new_unavailable
            )

            try:

                updated_result = emergency_reschedule(
                    guards,
                    scored_data,
                    locations,
                    result,
                    completed_hours,
                    proposed_unavailable
                )

            except ValueError as error:

                print("\n--- EMERGENCY STAFF SHORTAGE ---")
                print(error)

                print(
                    "Additional staff required. "
                    "Schedule cannot be approved."
                )

                return

            result = updated_result

            unavailable_guards = proposed_unavailable

            last_completed_hours = completed_hours

            print("\n--- EMERGENCY RESCHEDULING SUCCESSFUL ---")

            print(
                "Unavailable guards:",
                ", ".join(sorted(unavailable_guards))
            )

            print(
                "Locked duty hours:",
                completed_hours
            )

            print(
                "Remaining duty hours:",
                duration - completed_hours
            )

            display_schedule(result, guards)

        # Supervisor approval

        approval = input(
            "\nApprove and save final workload? (y/n): "
        ).strip().lower()

        if approval == "y":

            previous_workload.update(
                result["workload"]
            )

            save_workload(previous_workload)

            print("\nWorkload saved successfully!")

        else:

            print("\nSchedule discarded.")
            print("Previous workload unchanged.")

    except requests.exceptions.RequestException as error:

        print("Weather API Error:", error)

    except ValueError as error:

        print("Input or data error:", error)

    except OSError as error:

        print("Storage error:", error)


if __name__ == "__main__":
    main()