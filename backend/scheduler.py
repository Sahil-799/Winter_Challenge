import heapq


def generate_schedule(guards, scored_data, locations):

    # Check guard availability
    if not guards:
        raise ValueError("No guards available")

    if not locations:
        raise ValueError("No locations provided")

    # Calculate total guards required per hour
    required_guards = 0

    for location in locations.values():
        required_guards += location["count"]

    # Check minimum staffing requirement
    if len(scored_data) > 1:
        minimum_guards = 2 * required_guards
    else:
        minimum_guards = required_guards

    if len(guards) < minimum_guards:
        raise ValueError(
            f"Insufficient guards. Minimum {minimum_guards} guards required."
        )

    # Initialise Min Heap
    heap = [(0, guard) for guard in guards]

    heapq.heapify(heap)

    # Initialise workload dictionary
    workload = {guard: 0 for guard in guards}

    schedule = []

    previous_guards = []

    # Sort locations by difficulty only once
    sorted_locations = sorted(
        locations.items(),
        key=lambda item: item[1]["multiplier"],
        reverse=True
    )

    # Iterate through every hour
    for hour in scored_data:

        current_guards = []

        # Assign guards to each location
        for location_name, details in sorted_locations:

            count = details["count"]
            multiplier = details["multiplier"]

            # Calculate location-specific score
            location_score = round(
                hour["score"] * multiplier, 2
            )

            for i in range(count):

                # Extract minimum workload guard
                current_workload, guard = heapq.heappop(heap)

                # Update workload
                updated_workload = round(
                    current_workload + location_score, 2
                )

                workload[guard] = updated_workload

                # Store duty details
                schedule.append({
                    "time": hour["time"],
                    "location": location_name,
                    "guard": guard,
                    "score": location_score
                })

                # Temporarily keep assigned guards outside heap
                current_guards.append(
                    (updated_workload, guard)
                )

        # Reinsert previous hour guards
        for guard_data in previous_guards:
            heapq.heappush(heap, guard_data)

        # Update previous hour guards
        previous_guards = current_guards

    # Calculate workload spread
    spread = round(
        max(workload.values()) - min(workload.values()),
        2
    )

    # Return final result
    return {
        "schedule": schedule,
        "workload": workload,
        "spread": spread
    }