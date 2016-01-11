import datetime as dt

WEEKS = range(1,51)
UNITS = range(1,13)
WEEKS_DAYS = {}
WEEKDAYS = ('Monday','Tuesday','Wednesday','Thursday','Friday') # projectconfig

PRODUCTION_START_MONDAY = dt.datetime(2015, 9, 28, 0, 0) # Monday, first week of shooting
PRODUCTION_START_WEEK = 39 # the week that shooting starts
START_YEAR = 2015

# skip none-working weeks, like Christmas, Easter and summer vacation
# This lists the Monday in each week to be skipped
SKIP_WEEKS = [dt.datetime(2014, 12, 22, 0, 0),
              dt.datetime(2014, 12, 29, 0, 0),
              dt.datetime(2015, 12, 21, 0, 0),
              dt.datetime(2015, 12, 28, 0, 0),
              dt.datetime(2015, 12, 28, 0, 0)]

def get_weeks(key_by_date=True):
	DAYS = {}
	CURRENT_WEEK = None
	now = dt.datetime.now()

	monday = PRODUCTION_START_MONDAY
	for i in range(51):
		week_real         = monday.isocalendar()[1]
		days_in_week      = [monday + dt.timedelta(days=y) for y in range(7)]
		prod_start_offset = PRODUCTION_START_WEEK * -1

		if days_in_week[0] not in SKIP_WEEKS:
			# fix numbering when switching years. Hacky, improve for next movie
			if days_in_week[0] >= dt.datetime(2015, 12, 28, 0, 0):
				prod_start_offset = 12
			week_schedule     = week_real + prod_start_offset

			WEEKS_DAYS[week_real] = days_in_week
			for d in days_in_week:
				DAYS[d.strftime('%Y-%m-%d')] = {
					'week_real': week_real,
					'week_schedule': week_schedule,
					'days_in_week': days_in_week,
					'name': d.strftime('%A'),
					'prod_start_offset': prod_start_offset,
					'date': d}

		monday = days_in_week[-1] + dt.timedelta(days=1)
		if now >= days_in_week[0] and now <= days_in_week[-1]:
			CURRENT_WEEK = week_real + prod_start_offset

	days_by_week = {}
	for d in DAYS.values():
		days_by_week.setdefault(d['week_schedule'],{})
		days_by_week[d['week_schedule']][d['name']] = d

	return DAYS, CURRENT_WEEK, days_by_week


def get_shots_by_week_OLD():
	"""Returns dict of units/shots keyed by week"""
	from qshot.sql.model import Shot
	SHOTS = Shot.find(Shot.sched_unit!=None,
	                  Shot.sched_date!=None,
	                  Shot.projectname=='hakkebakke',
	                  #Shot.sched_date >= '2015-01-18 00:00:00',
	                  #Shot.sched_date <= '2015-01-25 23:59:59',
	                  joinedload=['tasks','assets'])
	shots = {}
##	for i in range(1,7):
##		shots[i] = {'Monday':{},'Tuesday':{},'Wednesday':{},'Thursday':{},
##				    'Friday':{},'Saturday':{}}

	for entry in DAYS.values():
		week, date = entry['week_schedule'],  entry['date']
		for unit in UNITS:
			shots.setdefault(week, {})
			shots[week].setdefault(date, {})
			shots[week][date].setdefault(unit, [])

	for s in SHOTS:
		if not s.sched_date:
			continue
		shoot_tasks = [t for t in s.tasks if t.step=='shoot']
		if shoot_tasks:
			s._SHOOT_TASK = shoot_tasks[0]
		else:
			s._SHOOT_TASK = None

		scheduled_date = s.sched_date.strftime('%Y-%m-%d')
		x = DAYS.get(scheduled_date)
##		if not x and '2014-12-2' in scheduled_date:
##			print 'ERROR',  s, scheduled_date
##			continue
##		elif 'qsho2t-dev' in __file__:
		if 'delete' in s.code.lower():
			print s
			continue
		week,day = x['week_schedule'], x['date']
		shots.setdefault(week, {})
		shots[week].setdefault(day, {})
		shots[week][day].setdefault(s.sched_unit,[])
		shots[week][day][s.sched_unit].append(s)
		shots[week][day][s.sched_unit] = sorted(shots[week][day][s.sched_unit],
		                                        key = lambda s: s.sched_date)

	return shots


def get_shots_by_week(week):
	"""Returns dict of units/shots keyed by week. This takes a ``week`` number
	argument, unlike straight old ``get_shots_by_week()``"""
	weeks = get_weeks()
	first, last = (weeks[2][week]['Monday']['date'],
	               weeks[2][week]['Friday']['date'])
	last += dt.timedelta(days=1)

	#old_week = get_shots_by_week()

	from qshot.sql.model import Shot
	SHOTS = Shot.find(Shot.sched_unit!=None,
	                  Shot.sched_date!=None,
	                  Shot.projectname=='hakkebakke',
	                  Shot.sched_date >= first,
	                  Shot.sched_date <= last,
	                  joinedload=['tasks','assets'])
	shots = {}
##	for i in range(1,7):
##		shots[i] = {'Monday':{},'Tuesday':{},'Wednesday':{},'Thursday':{},
##				    'Friday':{},'Saturday':{}}

	for entry in DAYS.values():
		week, date = entry['week_schedule'],  entry['date']
		for unit in UNITS:
			shots.setdefault(week, {})
			shots[week].setdefault(date, {})
			shots[week][date].setdefault(unit, [])

	for s in SHOTS:
		if not s.sched_date:
			continue
		shoot_tasks = [t for t in s.tasks if t.step=='shoot']
		if shoot_tasks:
			s._SHOOT_TASK = shoot_tasks[0]
		else:
			s._SHOOT_TASK = None

		scheduled_date = s.sched_date.strftime('%Y-%m-%d')
		x = DAYS.get(scheduled_date)
##		if not x and '2014-12-2' in scheduled_date:
##			print 'ERROR',  s, scheduled_date
##			continue
##		elif 'qsho2t-dev' in __file__:
		if 'delete' in s.code.lower():
			print s
			continue
		week,day = x['week_schedule'], x['date']
		shots.setdefault(week, {})
		shots[week].setdefault(day, {})
		shots[week][day].setdefault(s.sched_unit,[])
		shots[week][day][s.sched_unit].append(s)
		shots[week][day][s.sched_unit] = sorted(shots[week][day][s.sched_unit],
		                                        key = lambda s: s.sched_date)

	return shots[week]

DAYS, CURRENT_WEEK, days_by_week = get_weeks()

if __name__=='__main__':
	DAYS, CURRENT_WEEK, days_by_week = get_weeks()
	for weeknum in sorted(days_by_week.keys()):
		if weeknum < 1:
			print 'FUCK:{week_schedule:>3}, date:{date}'.format(**days_by_week[weeknum]['Monday'])
			continue
		#print '{i}: week_schedule:{week_schedule:>3}, week_real:{week_real:>3}, date:{date}'.format(**days_by_week[weeknum]['Monday'])
		print 'week:{week_schedule:>3}, date:{date}'.format(**days_by_week[weeknum]['Monday'])
	DAYS