import unittest
import datetime as dt
from datetime import timezone, timedelta

# Assuming HOURS_PER_DAY is defined globally
HOURS_PER_DAY = 7.5

class TaskDateTime:
    def __init__(self, qshot_date, po_timestamp):
        self.qs_date = qshot_date
        self.qs_date_utc = qshot_date.replace(tzinfo=timezone.utc)
        self.qs_timestamp = int(self.qs_date_utc.timestamp() * 1000)

        self.po_timestamp = po_timestamp
        if po_timestamp != 0:
            self.po_date = dt.datetime.utcfromtimestamp(po_timestamp / 1000)
        else:
            self.po_date = dt.datetime.utcfromtimestamp(0)
        self.equal = self.po_timestamp == self.qs_timestamp
        self.po_timestamp_new = self.qs_timestamp

    def format_date(self, attr_name, hours=False):
        date = getattr(self, attr_name)
        if hours:
            return date.strftime('%Y-%m-%d %H:%M:%S')
        else:
            return date.strftime('%Y-%m-%d')

    def __repr__(self):
        return ("<TaskDateTime eq: {equal}"
                "\n qs: {qs_date}    {qs_timestamp}"
                "\n po: {po_date}    {po_timestamp}>"
                ).format(**self.__dict__)


def get_schedule(start_date, bid_days, hours_per_day, calendar, print_):
    """
    A simplified version of get_schedule for testing purposes.
    It adds the total working hours to the start_date.
    """
    total_hours = bid_days * hours_per_day
    end_time = start_date
    remaining_hours = total_hours

    while remaining_hours > 0:
        # Assuming working hours are from 9:00 to 16:30
        work_start = end_time.replace(hour=9, minute=0, second=0, microsecond=0)
        work_end = end_time.replace(hour=16, minute=30, second=0, microsecond=0)
        if end_time < work_start:
            current_time = work_start
        elif end_time > work_end:
            current_time = work_start + timedelta(days=1)
        else:
            current_time = end_time

        available_hours = (work_end - current_time).total_seconds() / 3600
        if available_hours <= 0:
            end_time = current_time + timedelta(days=1)
            continue

        hours_to_work = min(available_hours, remaining_hours)
        end_time = current_time + timedelta(hours=hours_to_work)
        remaining_hours -= hours_to_work

    return end_time


class TestTaskTimeSynchronization(unittest.TestCase):
    def setUp(self):
        self.HOURS_PER_DAY = 7.5
        self.WARNINGS = []
        self.need_update2 = {}

        self.qs_task = {
            'code': 'q001.0_shottd',
            'bid_days': 0.52,
            'start_date': dt.datetime(2024, 12, 3),
            'days_adjust': 0,
        }
        self.po_task = {
            'startTime': 0,
            'closeTime': 0,
        }
        self.calendar = []  # Simplified calendar for testing

    def test_missing_start_date_or_bid_days(self):
        qs_task = self.qs_task.copy()
        qs_task['start_date'] = None  # Missing start_date
        WARNINGS = []
        need_update2 = {}

        if not all([qs_task['start_date'], qs_task['bid_days']]):
            WARNINGS.append(f"Missing start_date or bid_days on {qs_task['code']}")

        self.assertIn(f"Missing start_date or bid_days on {qs_task['code']}", WARNINGS)
        self.assertEqual(len(need_update2), 0)

    def test_start_time_update_needed(self):
        qs_task = self.qs_task.copy()
        po_task = self.po_task.copy()
        need_update2 = {}

        qs_start_date_at_9am = qs_task['start_date'].replace(hour=9, minute=0, second=0, microsecond=0)
        start_time = TaskDateTime(qs_start_date_at_9am, po_task.get('startTime', 0))

        if start_time.qs_timestamp != start_time.po_timestamp:
            self.assertEqual(start_time.po_timestamp_new, start_time.qs_timestamp)
            po_task['startTime'] = start_time.po_timestamp_new
            need_update2['startTime'] = start_time

        self.assertIn('startTime', need_update2)
        self.assertEqual(po_task['startTime'], start_time.qs_timestamp)

    def test_end_time_update_needed(self):
        qs_task = self.qs_task.copy()
        po_task = self.po_task.copy()
        need_update2 = {}

        endtime_args = {
            'start_date': qs_task['start_date'],
            'bid_days': qs_task['bid_days'],
            'hours_per_day': self.HOURS_PER_DAY,
            'calendar': self.calendar,
            'print_': False
        }
        qshot_endtime = get_schedule(**endtime_args)
        end_time = TaskDateTime(qshot_endtime, po_task.get('closeTime', 0))

        if end_time.qs_timestamp != end_time.po_timestamp:
            self.assertEqual(end_time.po_timestamp_new, end_time.qs_timestamp)
            po_task['closeTime'] = end_time.qs_timestamp
            need_update2['closeTime'] = end_time

        self.assertIn('closeTime', need_update2)
        self.assertEqual(po_task['closeTime'], end_time.qs_timestamp)

    def test_no_update_needed(self):
        qs_task = self.qs_task.copy()
        po_task = self.po_task.copy()
        need_update2 = {}

        # Set po_task's startTime and closeTime to match qs_task's times
        qs_start_date_at_9am = qs_task['start_date'].replace(hour=9, minute=0, second=0, microsecond=0)
        start_time = TaskDateTime(qs_start_date_at_9am, 0)
        po_task['startTime'] = start_time.qs_timestamp

        endtime_args = {
            'start_date': qs_task['start_date'],
            'bid_days': qs_task['bid_days'],
            'hours_per_day': self.HOURS_PER_DAY,
            'calendar': self.calendar,
            'print_': False
        }
        qshot_endtime = get_schedule(**endtime_args)
        end_time = TaskDateTime(qshot_endtime, 0)
        po_task['closeTime'] = end_time.qs_timestamp

        # Re-run the synchronization logic
        if start_time.qs_timestamp != po_task['startTime']:
            po_task['startTime'] = start_time.qs_timestamp
            need_update2['startTime'] = start_time

        if end_time.qs_timestamp != po_task['closeTime']:
            po_task['closeTime'] = end_time.qs_timestamp
            need_update2['closeTime'] = end_time

        self.assertEqual(len(need_update2), 0)
        self.assertEqual(po_task['startTime'], start_time.qs_timestamp)
        self.assertEqual(po_task['closeTime'], end_time.qs_timestamp)

    def test_partial_day_bid(self):
        qs_task = self.qs_task.copy()
        po_task = self.po_task.copy()
        need_update2 = {}

        # Use a partial bid day
        qs_task['bid_days'] = 0.5

        qs_start_date_at_9am = qs_task['start_date'].replace(hour=9, minute=0, second=0, microsecond=0)
        start_time = TaskDateTime(qs_start_date_at_9am, po_task.get('startTime', 0))

        if start_time.qs_timestamp != start_time.po_timestamp:
            po_task['startTime'] = start_time.qs_timestamp
            need_update2['startTime'] = start_time

        endtime_args = {
            'start_date': qs_task['start_date'],
            'bid_days': qs_task['bid_days'],
            'hours_per_day': HOURS_PER_DAY,
            'calendar': self.calendar,
            'print_': False
        }
        qshot_endtime = get_schedule(**endtime_args)
        end_time = TaskDateTime(qshot_endtime, po_task.get('closeTime', 0))

        if end_time.qs_timestamp != end_time.po_timestamp:
            po_task['closeTime'] = end_time.qs_timestamp
            need_update2['closeTime'] = end_time

        self.assertIn('startTime', need_update2)
        self.assertIn('closeTime', need_update2)
        self.assertEqual(po_task['startTime'], start_time.qs_timestamp)
        self.assertEqual(po_task['closeTime'], end_time.qs_timestamp)
        self.assertNotEqual(start_time.qs_timestamp, end_time.qs_timestamp)

    def test_bid_days_zero(self):
        qs_task = self.qs_task.copy()
        po_task = self.po_task.copy()
        need_update2 = {}

        # Set bid_days to zero
        qs_task['bid_days'] = 0

        if not all([qs_task['start_date'], qs_task['bid_days']]):
            self.WARNINGS.append(f"Missing start_date or bid_days on {qs_task['code']}")

        self.assertIn(f"Missing start_date or bid_days on {qs_task['code']}", self.WARNINGS)
        self.assertEqual(len(need_update2), 0)

if __name__ == '__main__':
    unittest.main()
