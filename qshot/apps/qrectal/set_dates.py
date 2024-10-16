"""
- **`is_working_day` Function**: Determines if a given date is a working
day based on the provided calendars or defaults to weekdays
(Monday-Friday).

- **`compute_end_date` Function**: Calculates the end date by adding the
required number of working days to the start date, considering the
calendars. It advances to the next working day if the calculated end date
falls on a non-working day.

- **`set_date` Function**:
  - Retrieves the Projectal task using the `po_task_id`.
  - Fetches the calendars associated with the project's location.
  - Calculates the total duration in days (`bid` plus `adjust`).
  - Computes the new end date using `compute_end_date`.
  - Updates the task's `startTime`, `closeTime`, and `duration` in minutes.
  - Saves the task and fetches it again to confirm the updates.

**Notes:**

- The function handles weekends by default. If calendars with specific
non-working days (like holidays) are provided, it considers them as well.

- The start and end times are set to midnight (`00:00`) of the respective dates.

- The `duration` is calculated in minutes, considering `HOURS_PER_DAY`.

**Assumptions:**

- If calendars cannot be fetched (due to API limitations), the function
defaults to considering weekends as non-working days.

- The `adjust` parameter is optional and defaults to `0` if `None`.

**Sample Output:**

When running the example with the provided data, the task starting on
Thursday, October 31, 2024, with a bid of 2 days, will have its end date
set to Monday, November 4, 2024, correctly accounting for the weekend.

---

Let me know if you need further assistance or modifications!
"""
from datetime import datetime, timedelta, time
from projectal import Task, Project, Location, Calendar
import qshot.apps.qrectal.bootstrap # type: ignore
from  qshot.apps.qrectal.cache.calendar import CALENDAR

HOURS_PER_DAY = 8  # Base calculations off this

def is_working_day(date, calendars=None):
    """
    Returns True if the date is a working day according to calendars.
    If calendars are not provided, defaults to Monday-Friday as working days.
    """
    # Default to Monday-Friday as working days
    weekday = date.weekday()  # 0=Monday, ..., 6=Sunday
    if weekday >= 5:
        return False  # Weekend

    if calendars:
        date_str = date.strftime('%Y-%m-%d')
        for item in calendars:
            if not item['isWorking']:
                start_date = datetime.strptime(item['startDate'], '%Y-%m-%d').date()
                end_date = datetime.strptime(item['endDate'], '%Y-%m-%d').date()
                if start_date <= date <= end_date:
                    return False  # Holiday or non-working day
    return True

def compute_end_date(start_date, duration_days, calendars=None):
    """
    Computes the end date by adding duration_days working days to start_date,
    considering calendars. Returns the start of the next working day after the duration ends.
    """
    current_date = start_date
    days_added = 0
    while days_added < duration_days:
        if is_working_day(current_date, calendars):
            days_added += 1
        current_date += timedelta(days=1)
    # Advance to the next working day after duration ends
    while not is_working_day(current_date, calendars):
        current_date += timedelta(days=1)
    return current_date

def set_date(po_task_id, bid, adjust, start_date, hours_per_day=HOURS_PER_DAY, calendars=None):
    """

    1. Find the start date of your task and the estimated duration.

    2. Convert the estimated duration into the number of days and hours

    3. Using your own method or a library like pandas or numpy, offset
       your start date by the days and hours calculated before, ensuring your
       result is in the form of a datetime string with hours and minutes.

    4. Convert that end date into a timestamp. You can use a built in method from
       the Projectal Python Client: projectal.timestamp_from_datetime(your_end_datetime_string)

    5. Set that timestamp as the "closeTime" for your task.

    6. Create the task using projectal.Task.create() or projectal.Task.update()
    if the task already exists.
    """
    # Get the Projectal task
    po_task_list = Task.query([["TASK.uuId", "eq", po_task_id]])
    if not po_task_list:
        print(f"Projectal task with uuId {po_task_id} not found")
        return
    po_task = po_task_list[0]; del po_task_list

    # Get the project reference
##    project_ref = po_task['projectRef']

    # Compute total duration days
    total_duration_days = bid + (adjust or 0)
    total_duration_days = int(total_duration_days)
    start_datetime = datetime.combine(start_date, time(hour=0, minute=0))

    # Compute the end date
    end_date = compute_end_date(start_date, total_duration_days, calendars)

    # Convert start_datetime and end_date to timestamps in milliseconds
    start_timestamp = int(start_datetime.timestamp() * 1000)
    end_datetime = datetime.combine(end_date, time(hour=0, minute=0))
    end_timestamp = int(end_datetime.timestamp() * 1000)

    # Update the po_task
    po_task['startTime'] = start_timestamp
    po_task['closeTime'] = end_timestamp

    # Update the duration in minutes
    duration_minutes = 0
    current_date = start_date
    while current_date < end_date:
        if is_working_day(current_date, calendars):
            duration_minutes += hours_per_day * 60
        current_date += timedelta(days=1)
    po_task['duration'] = duration_minutes

    # Save the task
    try:
        po_task.save()
        print(f"Updated Projectal task {po_task['name']} ({po_task['uuId']}) with new dates.")
    except Exception as e:
        print(f"Error saving Projectal task {po_task['name']} ({po_task['uuId']}): {e}")

    # Fetch the task again to confirm
    po_task_updated = Task.query([["TASK.uuId", "eq", po_task_id]])
    print(f"Updated task: {po_task_updated[0]}")


def get_calendars():
    location = Location.query(
        [["LOCATION.identifier", "eq", 'location/m87']],
        ['calendar']
    )[0]
    #calendars = Calendar.query([["LOCATION.identifier", "eq", 'location/m87']])[0]
    calendar = [
        piss for piss in location['calendarList']
        if not piss.get('startDate', '').split('-')[0] in ('2021', '2022', '2023')
     ]
    return calendar

if __name__=='__main__':
    #get_calendars()
    # Example usage with the provided data
    po_task_id = '3e1442d4-357a-4b11-b639-71dd6644ee13'
    bid = 2.0
    adjust = None
    start_date = datetime(2024, 10, 31).date()

    set_date(po_task_id, bid, adjust, start_date, calendars=CALENDAR)