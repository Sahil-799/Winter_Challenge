import heapq


def generate_schedule(
    guards,
    scored_data,
    locations,
    previous_workload=None
):

    if previous_workload is None:
        previous_workload = {}

    if not guards:
        raise ValueError("No guards available")

    if not locations:
        raise ValueError("No locations provided")

    required_guards = 0

    for location in locations.values():
        required_guards += location["count"]

    if len(scored_data) > 1:
        minimum_guards = 2 * required_guards
    else:
        minimum_guards = required_guards

    if len(guards) < minimum_guards:
        raise ValueError(
            f"Minimum {minimum_guards} guards required"
        )

    # Load historical workload

    workload = {
        guard: previous_workload.get(guard, 0)
        for guard in guards
    }

    # Store starting workload for comparison

    initial_workload = workload.copy()

    # Initialise heap using previous workload

    heap = [
        (workload[guard], guard)
        for guard in guards
    ]

    heapq.heapify(heap)

    schedule = []

    previous_guards = []

    # Sort locations by difficulty

    sorted_locations = sorted(
        locations.items(),
        key=lambda item: item[1]["multiplier"],
        reverse=True
    )

    for hour in scored_data:

        current_guards = []

        for location_name, details in sorted_locations:

            count = details["count"]

            multiplier = details["multiplier"]

            location_score = round(
                hour["score"] * multiplier, 2
            )

            for i in range(count):

                current_workload, guard = heapq.heappop(heap)

                updated_workload = round(
                    current_workload + location_score, 2
                )

                workload[guard] = updated_workload

                schedule.append({
                    "time": hour["time"],
                    "location": location_name,
                    "guard": guard,
                    "score": location_score
                })

                current_guards.append(
                    (updated_workload, guard)
                )

        for guard_data in previous_guards:
            heapq.heappush(heap, guard_data)

        previous_guards = current_guards

    # Calculate current shift workload

    shift_workload = {
        guard: round(
            workload[guard] - initial_workload[guard], 2
        )
        for guard in guards
    }

    # Calculate cumulative workload spread

    spread = round(
        max(workload.values()) - min(workload.values()),
        2
    )

    return {
        "schedule": schedule,
        "initial_workload": initial_workload,
        "shift_workload": shift_workload,
        "workload": workload,
        "spread": spread
    }