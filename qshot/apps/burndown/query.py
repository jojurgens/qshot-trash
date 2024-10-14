from collections import defaultdict
from qshot.sql.model import Task, Shot, Sequence

TOTAL_SHOTCOUNT = 1371
TOTAL_FRAMECOUNT = 103680

def get_tasks(projectname):
    """
    Retrieve task data from the database for a given project.
    Returns a list of task data including task code, status change date, shot id, and cut duration.
    """
    query = (
        Task.query(
            #Task.id,
            Task.code,
            #Task.status,
            Task.status_changed,
            #Task.status_changed_by,
            Shot.id.label('shot_id'),
            Shot.cut_duration,
            #Shot.seqname
        )
        .join(Shot, Task.shot_id == Shot.id)
        .join(Sequence, Shot.sequence_id == Sequence.id)
        .where(
            Task.projectname == projectname,
            Task.step == 'render',
            Task.status.in_(['apr', 'fin', 'wish']),
            Task.retired == 0,
            Shot.retired == 0,
            Sequence.retired == 0,
            Sequence.status != 'omit',
            Shot.status != 'omit'
        )
    )
    # Execute the query and map the results to a list of dicts
    data = Task.session.execute(query).mappings().all()
    return data


# --------------------------------------------------------------------------------------


def organize_data(data, print_=False):
    """
    Organize task data into daily and monthly statistics for shot and frame count progress.

    **ChatGPT unverified**

    Processes a list of task entries, calculates daily and monthly
    cumulative shot and frame count statistics, and returns a structured
    view of progress over time. The output is two dicts: one representing
    daily data and another for monthly data.

    :param data: A list of dicts where each dict represents a task entry.
    Each entry should have the following structure: ::

        {
            'status_changed': datetime,  # Date when the status of the task changed
            'shot_id': int,              # ID of the shot associated with the task
            'cut_duration': int          # Duration of the shot in frames
        }
    :type data: list

    :param print_: If True, prints the daily and monthly statistics.
    :type print_: bool

    :returns: A tuple containing:

        - **organized_data** (*defaultdict*): A dict where each key is a date
           (as 'YYYY-MM-DD') and the value is another dict with the following keys:

            - **percent_done** (*float*): Cumulative percentage of total frames rendered by this date.
            - **shotcount_total** (*int*): Cumulative total of shots completed up to this date.
            - **shotcount_change** (*int*): Number of shots completed on this date.
            - **framecount_change** (*int*): Number of frames completed on this date.
            - **framecount_total** (*int*): Cumulative total of frames completed up to this date.

        Example::

            {
                '2024-09-01': {
                    'percent_done': 10.5,
                    'shotcount_total': 100,
                    'shotcount_change': 5,
                    'framecount_change': 120,
                    'framecount_total': 10500
                },
                '2024-09-02': {
                    'percent_done': 12.0,
                    'shotcount_total': 105,
                    'shotcount_change': 5,
                    'framecount_change': 150,
                    'framecount_total': 10850
                },
                ...
            }

        - **monthly_data** (*defaultdict*): A dict where each key is a month (as 'YYYY-MM')
          and the value is another dict with the following keys:

            - **framecount_change** (*int*): Number of frames completed during this month.
            - **percent_change** (*float*): Percentage of the total frame count completed during this month.

        Example::

            {
                '2024-09': {
                    'framecount_change': 2000,
                    'percent_change': 5.0
                },
                '2024-10': {
                    'framecount_change': 1500,
                    'percent_change': 3.5
                },
                ...
            }

    :rtype: tuple

    .. note::
        - The total frame count is defined by the constant `TOTAL_FRAMECOUNT`.
        - Percentages are calculated relative to `TOTAL_FRAMECOUNT`.
        - If `print_` is True, the function will print out the daily and monthly statistics to the console.
    """
    # Prepare data structure
    organized_data = defaultdict(lambda: {
        'percent_done': 0, 'shotcount_total': 0, 'shotcount_change': 0,
        'framecount_change': 0, 'framecount_total': 0
    })
    monthly_data = defaultdict(lambda: {'framecount_change': 0, 'percent_change': 0})

    # Group data by day and calculate shot and frame counts
    for entry in data:
        # Extract date and month from status change timestamp
        date_str = entry['status_changed'].strftime('%Y-%m-%d')
        month_str = entry['status_changed'].strftime('%Y-%m')

        # Increment daily shot and frame counts
        organized_data[date_str]['shotcount_change'] += 1
        organized_data[date_str]['framecount_change'] += entry['cut_duration']

        # Accumulate frames for the current month
        monthly_data[month_str]['framecount_change'] += entry['cut_duration']

    # Calculate cumulative totals and percentages for each date
    sorted_dates = sorted(organized_data.keys())
    cumulative_shots = 0
    cumulative_frames = 0

    for date in sorted_dates:
        day_data = organized_data[date]
        cumulative_shots += day_data['shotcount_change']
        cumulative_frames += day_data['framecount_change']

        day_data['shotcount_total'] = cumulative_shots
        day_data['framecount_total'] = cumulative_frames
        day_data['percent_done'] = (cumulative_frames / float(TOTAL_FRAMECOUNT)) * 100

    # Calculate percent change for each month
    for month in monthly_data:
        month_frame_change = monthly_data[month]['framecount_change']
        monthly_data[month]['percent_change'] = (month_frame_change / float(TOTAL_FRAMECOUNT)) * 100

##    if print_:
##        # Output daily statistics
##        print("Daily Statistics:")
##        print('{')
##        for date in sorted(organized_data):
##            print(f"  '{date}': {organized_data[date]},")
##        print('}')
##
##        # Output monthly statistics
##        print("\nMonthly Statistics:")
##        print('{')
##        for month in sorted(monthly_data):
##            print(f"  '{month}': {monthly_data[month]},")
##        print('}')

    return organized_data, monthly_data
