from collections import defaultdict
from qshot.sql.model import Task, Shot, Sequence

TOTAL_SHOTCOUNT = 1371
TOTAL_FRAMECOUNT = 103680

def get_tasks(projectname):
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
    data = Task.session.execute(query).mappings().all()
    return data


# --------------------------------------------------------------------------------------


def organize_data(data, print_=False):
    # Prepare data structure
    organized_data = defaultdict(lambda: {
        'percent_done': 0, 'shotcount_total': 0, 'shotcount_change': 0,
        'framecount_change': 0, 'framecount_total': 0
    })
    monthly_data = defaultdict(lambda: {'framecount_change': 0, 'percent_change': 0})

    # Group data by day and calculate shot and frame counts
    for entry in data:
        date_str = entry['status_changed'].strftime('%Y-%m-%d')
        month_str = entry['status_changed'].strftime('%Y-%m')

        organized_data[date_str]['shotcount_change'] += 1
        organized_data[date_str]['framecount_change'] += entry['cut_duration']

        # Accumulate frames for the current month
        monthly_data[month_str]['framecount_change'] += entry['cut_duration']

    # Calculate cumulative totals and percentages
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