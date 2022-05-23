"""
Fetches data from both Qore and Qshot and combines the results into
one format that is used for display in QClock's WeekView. This code is
kind of ugly, and will remain so, since we're deprecating Qore and
spending more time on it than absolutely necessary is just wasted effort

Note that this is primarily for gui display, so the results returnbe from
here is formatted so that it plays nicely with Qshot/QGrid
"""
from __future__ import absolute_import

from random import randint
import datetime as dt

import qshot
import qshot.lib.helpers as h
##from qshot import icons2 as qicons
##from qshot.icons2 import Icon
from qshot import api
##from qshot import constants as c
##from qshot.sql import model as m
##from qshot.apps.fmsync import filemaker as fm
##import qshot.qt.spyder.icon_manager as ima
from .. import filemaker
_PRINT = False


FM_HOURS_QUERY = """
SELECT hr.*,
       empl.shortname  AS `fm_employee.name`,
       empl.firstname  AS `fm_employee.firstname`,
       empl.middlename AS `fm_employee.middlename`,
       empl.lastname   AS `fm_employee.lastname`,
       empl.shortname  AS `fm_employee.shortname`,
       empl.nickname   AS `fm_employee.nickname`,
       empl.id         AS `fm_employee.id`,

       ac.id             AS `activity.id`,
       ac.Name           AS `activity.name`,
       ac.label          AS `activity.label`,
       ac.number         AS `activity.number`,
       ac.ended_task     AS `activity.ended_task`,
       ac.category_label AS `activity.category_label`,
       ac.qs_entity_type AS `activity.qs_entity_type`,
       ac.qs_asset_type  AS `activity.qs_asset_type`,
       ac.qs_step        AS `activity.qs_step`,

       pr.code     AS `fm_project.code`,
       pr.name     AS `fm_project.name`,
       pr.campaign AS `fm_project.campaign`,
       pr.status   AS `fm_project.status`,
       pr.type     AS `fm_project.type`,
       pr.state    AS `fm_project.state`
FROM `qa_hours` AS hr
    LEFT JOIN `qa_employees_safe` AS empl ON  empl.id = hr.sheet_employee_id
    LEFT JOIN `qa_projects`       AS pr   ON  pr.id   = hr.project_id
    LEFT JOIN `qa_activities`     AS ac   ON  ac.id   = hr.sheet_activity_id
""".strip().strip()

def _fucking_unicode(text):
	chars = list(text)
	text2 = []
	for x in list(text):
		try:
			x2 = x.decode('utf8', 'ignore') or '$'
		except:
			x2 = '#'
		text2.append(x2)
	return ''.join(text2)

_CAST_ROWS_TO_CLASSES = False
if _CAST_ROWS_TO_CLASSES:
	class QaHoursRow(qshot.sdict):
		def __repr__(self):
			months = 'jan feb mar apr may jun jul aug sep oct nov dec'.split(' ')
			return (u'<QaHoursRow {mo}: {pr}/{ac} ({tot})>'
						.format(mo = months[self.sheet_month+1],
								pr = _fucking_unicode(self.fm_project['name']),
								ac = _fucking_unicode(self.activity_label),
								tot = 'self.total'))

		def copy(self):
			return self.__dict__.copy()

	class QoreDay(qshot.sdict):
		def __repr__(self):
			return (u'<QoreDay {date}, w{week}: {pr}/{ac} - {hours} hrs>'
					.format(pr = _fucking_unicode(self.fm_project['name']),
							ac = _fucking_unicode(self.activity_label),
							**self.__dict__))

		def __add__(self, other):
			return self.hours + other.hours

		def copy(self):
			return self.__dict__.copy()


def get_fm_hours(conditions=None, get_qshot_users=True, get_qshot_projects=None,
				 qshot_activities=False, use_test_db=False):
	"""
	Get mega list of all hours from Filemaker's qa_hours table, with
	names merged in from qa_employees_safe and qa_activities. Add Qshot user
	records where match found.

	Query looks something like this: ::

       SELECT hr.*,
	          ..
              empl.id AS `fm_employee.id`,
              ...
              ac.id   AS `activity.id`,
			  ...
              pr.code AS `fm_project.code`,
       FROM `qa_hours` AS hr
           LEFT JOIN `qa_employees_safe` AS empl ON  empl.id = hr.sheet_employee_id
           LEFT JOIN `qa_projects`       AS pr   ON  pr.id   = hr.project_id
           LEFT JOIN `qa_activities`     AS ac   ON  ac.id   = hr.sheet_activity_id
         WHERE hr.sheet_employee_id = 375
       	AND hr.sheet_year = 2022
       	AND hr.sheet_month IN (4, 5)
           AND (qs_entity_type IS NULL OR qs_entity_type ='')
           AND (qs_step IS NULL OR qs_step='')

	Results are in horizontal Qore format, with one column representing hours
	worked on each day in the month ::

	   # 1   |   2  |   3 |   4 ... 30 |  31
	   # ----|------|-----|------------|-------
	   # 1.0 | 2.5  | 1.0 | 7.5    2.3 | 5.5
	   # 0   | 7.0  | 5.0 | 3.7    1.8 | 7.5
	"""
	# Always recycle connection
	filemaker.reconnect_fm()

	querystr = FM_HOURS_QUERY
	if conditions:
		# Use Qshot's SqlAlchemy query builder for filters, and then cobble the
		# compiled query together with the query we'll execute on Filemaker's database
		api_query = api.QuerySet('Qa_hours', conditions, secret_argument='fm_hours')
		api_querystr = api_query.format_query()
		api_clause = api_querystr.split('WHERE ')[-1].split('ORDER BY')[0].strip()

		querystr += '\n  WHERE %s' % api_clause.replace('`Qa_hours`.', 'hr.')

	if not qshot_activities:
		querystr +=  "\n    AND " if conditions else "\n   WHERE "
		querystr += ("(qs_entity_type IS NULL OR qs_entity_type ='')"
					 "\n    AND (qs_step IS NULL OR qs_step='')")

	fmhours = filemaker.execute_fm_query(querystr)

	if get_qshot_users:
		qs_users = {x['fm']: qshot._entity_hash(x)
		            for x in api._gui_find('User', [['fm', 'is_not', None]])}
	if get_qshot_projects:
		qs_projects = {x['fm']: qshot._entity_hash(x)
		               for x in api._gui_find('Project', [['fm', 'is_not', None]])}

	fmhours2 = []
	for fh in fmhours:
		assert fh['sheet_activity_id'] == fh['activity.id']
		assert fh['sheet_employee_id'] == fh['fm_employee.id']
		fh2 = {}
		for k, v in fh.items():
			if '.' in k:
				key, subkey = k.split('.')
				fh2.setdefault(key, {})
				fh2[key][subkey] = v
			else:
				fh2[k] = v
		if get_qshot_users: # fixme: Cache this
			fh2['qshot_user'] = qs_users.get(fh['sheet_employee_id'], {})
		if get_qshot_projects: # fixme: Cache this
			fh2['qshot_project'] = qs_projects.get(fh['project_id'],{})
		fh2['code'] = (u'{sheet_year}/{sheet_month} - {project_name} - '
					   u'{fm_employee[nickname]} - {activity_label}'
					   .format(**fh2))
		#fh2['created_at'] = fh2.pop('created')
		#fh2['entity_type'] = 'qclock'
		fmhours2.append(fh2)
	fmhours2.sort(key=lambda x: (x['sheet_month'], x['activity_label']))
	if _CAST_ROWS_TO_CLASSES:
		return map(QaHoursRow, fmhours2)
	return fmhours2


def rotate_fm_rows(fm_rows, tech_debt=randint(10, 100)):
	"""
	Takes  Qore timesheet rows in original horizontal Qore format - which has
	31 columns representing the days in a month - and turns them into a list of
	28 to 31 individual entries per row- each containing hours worked and user
	comment (if any) for each day in the month.
	"""
	import calendar as cal
	vertical = []
	for row in fm_rows:
		days = cal.monthrange(row['sheet_year'], row['sheet_month'])[1]
		for daynum in range(1, days+1):
			date = dt.date(row['sheet_year'], row['sheet_month'], daynum)
			entry = {k: row[k] for k in ['id', 'activity', 'activity_label',
			                             'activity_name', 'code', 'created',
			                             'fm_employee', 'fm_project', 'qshot_project']}
			entry.update({
			    'source':       'qore',
			    #'sourcedata':   row,#BunchaData(row),
			    #'qore_id':      row['id'],
			    'date':         date,
			    'week':         date.isocalendar()[1],
			    'day_name':       date.strftime('%a').lower(),
			    'projectname':  row['fm_project']['name'],
			    'hours':        float(row['sheet_day_%i' % daynum] or 0),
			    'comment':      row['sheet_day_%i_text' % daynum],
			    })
			entry['qore_crap'] =\
			    {k: row[k] for k in ['sheet_flag',  'imported_hours', 'payment_type',
			                         'activity_number', 'activity_type', 'approve_hr',
			                         'approve_pm', 'approve_user', 'billable',
			                         'days_locked']}
			vertical.append(entry)
	vertical.sort(key=lambda x: (x['date'], x['activity_label']))
	if _CAST_ROWS_TO_CLASSES:
		return map(QoreDay, vertical)
	return vertical


##def get_fm_weekview(user_fm, week, hide_empty=False,
##						  tech_debt=randint(100, 1000)):
##	"""
##	Fetches horizontal timesheet rows from Qore - using ``get_fm_hours()``,
##	which returns data in original Qore format with one column for each day
##	in the month. The data is then transformed by ``rotate_fm_rows()``,  so that
##	we get individual entries per day.
##	"""
##	# FIXME: Weeks that contain two months - total mess
##	# DONTFIXME: The year 2022 is hard coded here. If we're still using this
##	#            function in 2023, we've failed miserably
##	week_start = h.days_in_week(2022, week)[0]
##	dates = [week_start + dt.timedelta(days=d) for d in range(7)]
##	days = [d.day for d in dates]
##	day_names = ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')
##
##	if dates[0].month == dates[6].month:
##		month = dates[0].month
##	else:
##		month = [dates[0].month, dates[6].month]
##
##	# Get activity data in original Qore format
##	filters = {
##	    'conditions': [
##	        {'_hello': u'wfqf2w3',
##	         'conditions': [['sheet_employee_id', 'is', user_fm],
##	                        ['sheet_year', 'is', 2022],
##	                        ['sheet_month', 'is', month]],
##	         'operator': 'all'}]}
##
##	fm_hours_horizontal = get_fm_hours(filters,
##	                                   qshot_activities=False,
##	                                   get_qshot_projects=True,
##	                                   get_qshot_users=False)
##
##	# Rotate original Qore rows so that one row with 31 day coluns is turned
##	# into 28 to 31 individual rows
##	vertical = rotate_fm_rows(fm_hours_horizontal)
####
####	repr(vertical[0])
##
##	# Weed out entries that aren't part of requested week
##	week_rows = [row for row in vertical if row['week']==week]
##	week_rows = sorted(week_rows, key=lambda x: (x['date'], x['activity_label']))
##
##	def print_table(rows):
##		from qshot.lib.prettytable import PrettyTable
##		keys = ['activity_label', 'date', 'day_name', 'hours']
##		table = PrettyTable(keys)
##		table.align["activity_label"] = "r"
##		for row in rows:
##			table.add_row([row[k] for k in keys])
##		print(table)
##	if _PRINT:
##		print_table(week_rows)
##	return  week_rows

#Wif hide_empty:
#W	vertical2 = []
#W	for row in vertical:
#W		days = [row[d] for d in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')]
#W		if any(days):
#W			vertical2.append(row)
#W	vertical = vertical3
#Wreturn vertical

##def merge_qshot_qore_hours(user, week, hide_empty=False):
##	week_start = h.days_in_week(2022, week)[0]
##	dates = [week_start + dt.timedelta(days=d) for d in range(7)]
##
##	qore_week_entries = get_fm_week(user['fm'], week, hide_empty)
##	display_data = {}
##	for row in qore_week_entries:
##		if row['date'] in dates:
##			key = row['activity']['id']
##			if key not in display_data:
##				entry = display_data[key] = row.copy()
##				entry['id'] = entry['activity']['id']
##				[entry.pop(k, None) for k in ('day', 'date', 'qore_crap', 'day_name',
##				                 'created', 'qore_id', 'comment')]
##				entry['days'] = {}
##				entry['icon'] = get_project_icon(row['qshot_project'],
##				                                 row['fm_project'])
##			day = row['date'].strftime('%a').lower()
##			entry['days'][day] = row
##	#qshot_rows = get_qs_week(user['id'], week, hide_empty)
##	#return qore_rows + qshot_rows
##	return display_data.values()

##class BunchaData(object):
##	def __init__(self, data):
##		self.__dict__ = data
##
##if __name__=='__main__':
##	merge_qshot_qore_hours({'id': 15, 'fm': 375}, 19)
##	args = {'conditions': {'conditions': [{'_hello': u'wfqf2w3',
##                                'conditions': [['sheet_employee_id',
##                                                'is',
##                                                375],
##                                               ['sheet_year', 'is', 2022],
##                                               ['sheet_month',
##                                                'is',
##                                                [4, 5]]],
##                                'operator': 'all'}]},
##	        'get_qshot_projects': True,
##	        'get_qshot_users': False,
##	        'qshot_activities': False,
##	        'use_test_db': False}
##	qa_hours = get_fm_hours(**args)
##
##	#import pandas as pd
##	#df = pd.DataFrame(qa_hours)
##	#print(df[['sheet_month', 'id', 'project_name', 'activity_label']])
##	## 0   | 7.0  | 5.0 | 3.7    1.8 | 7.5
##
##
##	vertical = rotate_fm_rows(qa_hours)
##	assert sum([row.hours for row in vertical
##	            if row.activity_label=='Qshot 3.5'
##	            and row.hours and row.date.month==4]) \
##	       == 51.55