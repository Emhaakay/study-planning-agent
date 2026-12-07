from datetime import datetime


class ScheduleValidator:

    def parse_slot(self, slot):
        # Separate the day from the time range.
        day, time_range = slot.split()

        # Separate the starting and ending times.
        start, end = time_range.split("-")

        start = datetime.strptime(start, "%H:%M").time()
        end = datetime.strptime(end, "%H:%M").time()

        if start >= end:
            raise ValueError("Invalid calendar time range")

        return day, start, end

    def has_overlap(self, first_slot, second_slot):
        # Extract the day and times from both slots.
        day1, start1, end1 = self.parse_slot(first_slot)
        day2, start2, end2 = self.parse_slot(second_slot)

        # Sessions on different days cannot overlap.
        if day1 != day2:
            return False

        # Check whether the time ranges overlap.
        return start1 < end2 and start2 < end1

    def find_conflicts(self, plan):
        conflicts = []

        # Compare each plan item with the remaining items.
        for i in range(len(plan.items)):
            for j in range(i + 1, len(plan.items)):
                first = plan.items[i]
                second = plan.items[j]

                if self.has_overlap(first.scheduled_slot,
                                    second.scheduled_slot):
                    conflicts.append(
                        f"Scheduling conflict: "
                        f"{first.assignment.title} and "
                        f"{second.assignment.title}"
                    )

        return conflicts