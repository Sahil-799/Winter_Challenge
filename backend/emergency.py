import heapq


def emergency_reschedule(
    guards,
    scored_data,
    locations,
    original_result,
    completed_hours,
    unavailable_guards
):

    if not 0 <= completed_hours < len(scored_data):
        raise ValueError("Invalid completed hours")

    unavailable = set(unavailable_guards)

    if not unavailable.issubset(set(guards)):
        raise ValueError("Unknown guard entered")

    available_guards = [
        guard for guard in guards
        if guard not in unavailable
    ]

    required_guards = sum(
        location["count"]
        for location in locations.values()
    )

    remaining_hours = len(scored_data) - completed_hours

    minimum_guards = (
        2 * required_guards
        if remaining_hours > 1
        else required_guards
    )

    if len(available_guards) < minimum_guards:

        raise ValueError(
            f"Insufficient staff. "
            f"Available: {len(available_guards)}, "
            f"Required: {minimum_guards}, "
            f"Shortage: {minimum_guards - len(available_guards)}"
        )

    initial_workload = original_result[
        "initial_workload"
    ].copy()

    workload = initial_workload.copy()

    completed_times = {
        hour["time"]
        for hour in scored_data[:completed_hours]
    }

    schedule = []

    previous_guards = set()

    # Preserve completed duties

    for duty in original_result["schedule"]:

        if duty["time"] in completed_times:

            schedule.append(duty.copy())

            guard = duty["guard"]

            workload[guard] = round(
                workload[guard] + duty["score"], 2
            )

    # Find guards from last completed hour

    if completed_hours > 0:

        last_time = scored_data[
            completed_hours - 1
        ]["time"]

        previous_guards = {
            duty["guard"]
            for duty in schedule
            if duty["time"] == last_time
        }

    # Sort locations

    sorted_locations = sorted(
        locations.items(),
        key=lambda item: item[1]["multiplier"],
        reverse=True
    )

    # Generate remaining schedule

    for hour in scored_data[completed_hours:]:

        heap = [
            (workload[guard], guard)
            for guard in available_guards
            if guard not in previous_guards
        ]

        heapq.heapify(heap)

        if len(heap) < required_guards:

            raise ValueError(
                f"Insufficient eligible guards at "
                f"{hour['time']}. "
                f"Shortage: {required_guards - len(heap)}"
            )

        current_guards = set()

        for location_name, details in sorted_locations:

            count = details["count"]

            multiplier = details["multiplier"]

            location_score = round(
                hour["score"] * multiplier, 2
            )

            for i in range(count):

                current_workload, guard = heapq.heappop(
                    heap
                )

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

                current_guards.add(guard)

        previous_guards = current_guards

    # Calculate updated workload

    shift_workload = {
        guard: round(
            workload[guard] - initial_workload[guard], 2
        )
        for guard in guards
    }

    spread = round(
        max(workload.values()) -
        min(workload.values()), 2
    )

    return {
        "schedule": schedule,
        "initial_workload": initial_workload,
        "shift_workload": shift_workload,
        "workload": workload,
        "spread": spread
    }