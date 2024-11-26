# Unit tests
import unittest

from unittest.mock import patch
import io

import datetime as dt
from  qshot.programs.projectal.cache import CALENDAR
from qshot.programs.projectal import bid_to_date as b2d

class TestGetSchedule(unittest.TestCase):

    def setUp(self):
        self.HOURS_PER_DAY = 7.5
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
        end_time = b2d.get_schedule(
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
        end_time = b2d.get_schedule(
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
        end_time = b2d.get_schedule(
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
        end_time = b2d.get_schedule(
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
        end_time = b2d.get_schedule(
            start_date=start_date,
            bid_days=bid_days,
            hours_per_day=self.HOURS_PER_DAY,
            calendar=self.calendar
        )
        expected_end_time = dt.datetime(2025, 1, 2, 17, 0)  # Thursday at 17:00
        self.assertEqual(end_time, expected_end_time)

    def test_current_time_after_working_hours(self):
        # Start at a time after work has ended
        start_date = dt.datetime(2024, 10, 18, 18, 0)  # Friday, 6 PM (after 5 PM end time)
        bid_days = 1  # One working day

        end_time = b2d.get_schedule(
            start_date=start_date,
            bid_days=bid_days,
            hours_per_day=self.HOURS_PER_DAY,
            calendar=self.calendar
        )

        # Expected to skip to the next working day (Monday) and end at 5 PM
        expected_end_time = dt.datetime(2024, 10, 21, 17, 0)  # Monday at 5 PM
        self.assertEqual(end_time, expected_end_time)


    def test_current_time_after_working_hours_with_print(self):
        # Start at a time after work has ended
        start_date = dt.datetime(2024, 10, 18, 18, 0)  # Friday, 6 PM (after 5 PM end time)
        bid_days = 1  # One working day

        with patch('sys.stdout', new=io.StringIO()) as mock_stdout:
            end_time = b2d.get_schedule(
                start_date=start_date,
                bid_days=bid_days,
                hours_per_day=self.HOURS_PER_DAY,
                calendar=self.calendar,
                print_=True  # Enable printing
            )

            # Expected print output on the next working day, skipping to Monday morning
            expected_print_output = (
                "Friday, Oct 18:\n"
                "Monday, Oct 21:\n"
                "*1*    09:00: 8 hours remaining\n"
                "*4*    Work will finish 17:00\n"
            )

            # Check the printed output from dprint
            printed_output = mock_stdout.getvalue()
            self.assertEqual(
                printed_output, (
                'Friday, Oct 18:\n'
                'Monday, Oct 21:\n'
                '*1*     09:00: 8 hours remaining\n'
                '*4*     Work will finish 17:00\n'
                ))

        # Expected end time after skipping weekend, reaching Monday at 5 PM
        expected_end_time = dt.datetime(2024, 10, 21, 17, 0)  # Monday at 5 PM
        self.assertEqual(end_time, expected_end_time)




if __name__ == '__main__':
    unittest.main()
