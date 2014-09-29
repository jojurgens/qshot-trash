import datetime as dt

WEEKS = range(1,45)
WEEKDAYS = ('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday')

def get_weeks(key_by_date=True):
	DAYS = {}
	CURRENT_WEEK = None
	now = dt.datetime.now()

	monday = dt.datetime(2014, 9, 1, 0, 0)
	for i in range(44):
		weeknum = monday.isocalendar()[1]
		days_in_week = [monday + dt.timedelta(days=i) for i in range(7)]

		for d in days_in_week:
			DAYS[d.strftime('%Y-%m-%d')] = {
				'week_real': weeknum,
				'week_schedule': weeknum-35,
				'days_in_week': days_in_week,
				'name': d.strftime('%A'),
				'date': d}
		monday = days_in_week[-1] + dt.timedelta(days=1)
		if now >= days_in_week[0] and now <= days_in_week[-1]:
			CURRENT_WEEK = weeknum-35

	days_by_week = {}
	for d in DAYS.values():
		days_by_week.setdefault(d['week_schedule'],{})
		days_by_week[d['week_schedule']][d['name']] = d
	return DAYS, CURRENT_WEEK, days_by_week

DAYS, CURRENT_WEEK, days_by_week = get_weeks()
DAYS