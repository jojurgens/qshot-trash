# Inline comments by ChatGPT. Not fully verified

import datetime as dt
from  qshot.apps.qrectal.cache.calendar import CALENDAR


HOURS_PER_DAY = 8  # 8-hour workday

def get_working_hours(
        calendar: list[dict],
        hours_per_day: int | float
    ) -> tuple[set[dt.date], dict[str, tuple[float, float]]]:
    """
    Processes the calendar entries to extract working hours for each weekday and
    identifies non-working dates (holidays). Returns a set of non-working dates
    and a dict of working hours per weekday.
    """
    working_hours = {}
    for entry in calendar:
        if entry['isWorking'] and 'startHour' in entry and 'endHour' in entry:
            # calendar entries for working days look like this:
            # {'type': 'Friday', 'startHour': 32400000, 'endHour': 59400000, 'isWorking': True}

            weekday = entry['type']  # 'Monday', 'Tuesday', etc.

            # Convert milliseconds to hours
            # For example, if `startHour` is 32400000 milliseconds:
            #   start_hour = 32400000 / (1000 * 60 * 60) = 9.0 (which is 9 AM)
            start_hour = entry['startHour'] / (1000 * 60 * 60)

            # Assuming an 8-hour workday, end_hour = 9 + 8 = 17
            end_hour = start_hour + hours_per_day

            # Example result: working_hours['Monday'] = (9.0, 17.0)
            working_hours[weekday] = (start_hour, end_hour)

    # At this point, working_hours might look like:
    # {'Monday': (9.0, 17.0), 'Tuesday': (9.0, 17.0), ...}

    non_working_dates = set()
    for entry in calendar:
        # calendar entries for non-working days look like this:
        # {'name': 'Labor Day', 'type': 'Leave', 'startDate': '2025-05-01', 'endDate': '2025-05-01', 'isWorking': False}
        if not entry['isWorking'] and 'startDate' in entry and 'endDate' in entry:
            # Convert start and end dates from strings to datetime.date objects
            start_date = dt.datetime.strptime(entry['startDate'], '%Y-%m-%d').date()
            end_date = dt.datetime.strptime(entry['endDate'], '%Y-%m-%d').date()
            delta = end_date - start_date

            # Add each date in the range to non_working_dates
            # For example, if startDate and endDate are the same:
            # non_working_dates will contain that single date
            for i in range(delta.days + 1):
                non_working_date = start_date + dt.timedelta(days=i)
                non_working_dates.add(non_working_date)
    return non_working_dates, working_hours

def is_working_day(
        date: dt.datetime, # The date to check
        working_hours: dict[str, tuple[float, float]], # A dict mapping weekdays to working hours
        non_working_dates: set[dt.date] # A set of dates that are non-working days.
    ) -> bool:
    """Returns True if the given `date` is a working day."""
    weekday_str = date.strftime('%A')  # 'Monday', 'Tuesday', etc.
    if weekday_str not in working_hours:
        # If the weekday is not in working_hours, it's not a working day
        return False
    if date.date() in non_working_dates:
        # If the date is in non_working_dates, it's a holiday
        return False
    return True

def _day_timerange(
        current_datetime: dt.datetime,  # The current datetime
        working_hours: dict[str, tuple[float, float]], # A dict mapping weekdays to working hours
        #hours_per_day: int | float
    ) -> tuple[dt.datetime, dt.datetime]:
    """
    Gets the start and end working times for the current date.
    """
    weekday_str = current_datetime.strftime('%A')
    work_start_hour, work_end_hour = working_hours[weekday_str]

    # Create datetime objects for the start and end times of the workday
    work_start_time = current_datetime.replace(
        hour=int(work_start_hour),
        minute=int((work_start_hour % 1) * 60),
        second=0,
        microsecond=0
    )
    # Example: If work_start_hour is 9.0, work_start_time will be set to 09:00 of current date
    work_end_time = current_datetime.replace(
        hour=int(work_end_hour),
        minute=int((work_end_hour % 1) * 60),
        second=0,
        microsecond=0
    )
    # Example: If work_end_hour is 17.0, work_end_time will be set to 17:00 of current date
    return work_start_time, work_end_time

def get_schedule(
        start_date: dt.datetime,
        bid_days: float,
        hours_per_day: int | float,
        calendar: list[dict],
        print_: bool = False
    ) -> dt.datetime:
    """
    Calculates the datetime when work will be completed based on the start date, total work days,
    and working hours per day.

    Args:
        start_date (datetime.datetime): The starting datetime.
        bid_days (float): The number of work days required.
        hours_per_day (int): The number of working hours per day.
        calendar (list): The calendar entries.
        print_ (bool): If True, prints debug information.

    Returns:
        datetime.datetime: The datetime when the work will be completed.

    Example Usage:
    	end_time = get_schedule(
			start_date=dt.datetime(2024, 10, 18),
			bid_days=4.7,
			hours_per_day=HOURS_PER_DAY,
			calendar=[
				# (Include your calendar entries here as per the provided sample)
			],
			print_=True
		)
		end_time will be when the work is completed.
    """
    timestr = lambda current_datetime: current_datetime.strftime('%H:%M')
    zero_date = lambda d: d.replace(hour=0, minute=0, second=0, microsecond=0)
    space = '    '
    def dprint(x):
        if print_:
            print(x)

    non_working_dates, working_hours = get_working_hours(calendar, hours_per_day)
    remaining_work_hours = bid_days * hours_per_day

    # For example, if bid_days is 4.7 and hours_per_day is 8:
    # remaining_work_hours = 4.7 * 8 = 37.6 hours
    current_datetime = start_date

    while remaining_work_hours > 0:
        if not is_working_day(current_datetime, working_hours, non_working_dates):
            # If it's not a working day, move to the next day
            current_datetime += dt.timedelta(days=1)
            current_datetime = zero_date(current_datetime)
        else:
            work_start_time, work_end_time = _day_timerange(current_datetime, working_hours)
            dprint(f"{current_datetime.strftime('%A, %b %d')}:")
            if current_datetime < work_start_time:
                # If current time is before work starts, set it to `work_start_time`
                current_datetime = work_start_time
                dprint(f"*1*{space} {timestr(current_datetime)}:"
                        f" {remaining_work_hours} hours remaining")
            elif current_datetime > work_end_time:
                # If current time is after work ends, move to next day
                current_datetime += dt.timedelta(days=1)
                current_datetime = zero_date(current_datetime)
                continue
            else:
                # Current time is within working hours
                dprint(f"*3*{space} {timestr(current_datetime)}:"
                       f" {remaining_work_hours} hours remaining")

            # Calculate available work time for the day
            available_work_time = (work_end_time - current_datetime).total_seconds() / 3600
            # For example, if current time is 9:00 and work ends at 17:00:
            # available_work_time = 8.0 hours

            if available_work_time >= remaining_work_hours:
                # Work can be completed today
                current_datetime += dt.timedelta(hours=remaining_work_hours)
                dprint(f"*4*{space} Work will finish {current_datetime.strftime('%H:%M')}")
                remaining_work_hours = 0
            else:
                # Work cannot be completed today, subtract today's work hours
                remaining_work_hours -= available_work_time
                _end_time = current_datetime + dt.timedelta(hours=available_work_time)
                dprint(f'*5*{space} {timestr(_end_time)}:"'
                       f'f" Did {available_work_time}h - {remaining_work_hours} remain')

                current_datetime += dt.timedelta(days=1)
                # Reset time to midnight for the next day
                current_datetime = zero_date(current_datetime)
    return current_datetime


if __name__=='__main__':
    end_time = get_schedule(
        start_date = dt.datetime(2024, 10, 18),
        bid_days = 4.7,
        hours_per_day = 8,
        calendar = CALENDAR,
        print_ = True
    )
    print(f"The work will be completed on {end_time.strftime('%Y-%m-%d, at %H:%M')}")


# Unit tests
import unittest

class TestGetSchedule(unittest.TestCase):

    def setUp(self):
        self.HOURS_PER_DAY = 8
        self.calendar = [
            # Working days (Monday to Friday)
            {'uuId': 'e7096a36-6e05-4f76-849a-ee965fe9a799',
             'name': 'location Monday',
             'type': 'Monday',
             'startHour': 32400000,  # 9 AM in milliseconds
             'endHour': 59400000,    # 5 PM in milliseconds
             'isWorking': True},
            {'uuId': 'ee0a6bcb-4f07-4a5d-b544-e75f247a86a0',
             'name': 'location Tuesday',
             'type': 'Tuesday',
             'startHour': 32400000,
             'endHour': 59400000,
             'isWorking': True},
            {'uuId': 'b39f4a78-70bc-4377-a74f-b784272b0676',
             'name': 'location Wednesday',
             'type': 'Wednesday',
             'startHour': 32400000,
             'endHour': 59400000,
             'isWorking': True},
            {'uuId': '8427e055-c326-43b7-b6cf-9b3d22566d60',
             'name': 'location Thursday',
             'type': 'Thursday',
             'startHour': 32400000,
             'endHour': 59400000,
             'isWorking': True},
            {'uuId': 'cf75eabd-5f43-471b-8e68-90f52a2139a5',
             'name': 'location Friday',
             'type': 'Friday',
             'startHour': 32400000,
             'endHour': 59400000,
             'isWorking': True},
            # Holidays
            {'uuId': 'holiday_new_year',
             'name': 'New Year\'s Day',
             'type': 'Leave',
             'startDate': '2025-01-01',
             'endDate': '2025-01-01',
             'isWorking': False},
            {'uuId': 'holiday_leap_day',
             'name': 'Leap Day',
             'type': 'Leave',
             'startDate': '2024-02-29',
             'endDate': '2024-02-29',
             'isWorking': False}
        ]

    def test_work_starts_on_non_working_day(self):
        start_date = dt.datetime(2024, 10, 19)  # Saturday
        bid_days = 1
        end_time = get_schedule(
            start_date=start_date,
            bid_days=bid_days,
            hours_per_day=self.HOURS_PER_DAY,
            calendar=self.calendar
        )
        expected_end_time = dt.datetime(2024, 10, 21, 17, 0)  # Monday at 17:00
        self.assertEqual(end_time, expected_end_time)

    def test_work_spans_weekend(self):
        start_date = dt.datetime(2024, 10, 17)  # Thursday
        bid_days = 3
        end_time = get_schedule(
            start_date=start_date,
            bid_days=bid_days,
            hours_per_day=self.HOURS_PER_DAY,
            calendar=self.calendar
        )
        expected_end_time = dt.datetime(2024, 10, 21, 17, 0)  # Monday at 17:00
        self.assertEqual(end_time, expected_end_time)

    def test_work_spans_holiday(self):
        start_date = dt.datetime(2024, 2, 28)  # Wednesday
        bid_days = 2
        end_time = get_schedule(
            start_date=start_date,
            bid_days=bid_days,
            hours_per_day=self.HOURS_PER_DAY,
            calendar=self.calendar
        )
        expected_end_time = dt.datetime(2024, 3, 1, 17, 0)  # Friday at 17:00
        self.assertEqual(end_time, expected_end_time)

    def test_work_spans_month(self):
        start_date = dt.datetime(2024, 1, 30)  # Tuesday
        bid_days = 3
        end_time = get_schedule(
            start_date=start_date,
            bid_days=bid_days,
            hours_per_day=self.HOURS_PER_DAY,
            calendar=self.calendar
        )
        expected_end_time = dt.datetime(2024, 2, 1, 17, 0)  # Thursday at 17:00
        self.assertEqual(end_time, expected_end_time)

    def test_work_spans_year(self):
        start_date = dt.datetime(2024, 12, 31)  # Tuesday
        bid_days = 2
        end_time = get_schedule(
            start_date=start_date,
            bid_days=bid_days,
            hours_per_day=self.HOURS_PER_DAY,
            calendar=self.calendar
        )
        expected_end_time = dt.datetime(2025, 1, 2, 17, 0)  # Thursday at 17:00
        self.assertEqual(end_time, expected_end_time)

if __name__ == '__main__':
    unittest.main()
