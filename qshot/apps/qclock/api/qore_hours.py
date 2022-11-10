# -*- coding: utf-8 -*-

"""
Fetches data from both Qore and Qshot and combines the results into
one format that is used for display in QClock's WeekView. This code is
kind of ugly, and will remain so, since we're deprecating Qore and
spending more time on it than absolutely necessary is just wasted effort

Note that this is primarily for gui display, so the results returnbe from
here is formatted so that it plays nicely with Qshot/QGrid
"""
from __future__ import absolute_import
from qshot.qsix import map2, range2

from random import randint
import datetime as dt
import calendar as cal

import qshot
import qshot.lib.helpers as h
from qshot import api
from . import filemaker
from . import _debug as qdbg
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
       ac.id             AS `activity_id_FUCK`,
       ac.Name           AS `activity.name`,
       ac.label          AS `activity.label`,
       ac.number         AS `activity.number`,
       ac.ended_task     AS `activity.ended_task`,
       ac.category_label AS `activity.category_label`,
       ac.project_id     AS `activity.project_id`,
       ac.qs_entity_type AS `activity.qs_entity_type`,
       ac.qs_asset_type  AS `activity.qs_asset_type`,
       ac.qs_step        AS `activity.qs_step`,

       pr.code     AS `fm_project.code`,
       pr.id       AS `fm_project.id`,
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
	print_query = querystr.split('WHERE ')[-1]\
		                  .replace('    ',  '')\
						  .replace('\n',  ' ')
	print('SELECT ... WHERE ' + print_query)

	if get_qshot_users:
		qs_user_records = api._gui_find('User', [['fm', 'is_not', None]])
		qs_users = {x['fm']: qshot._entity_hash(x)
		            for x in qs_user_records}
	if get_qshot_projects:
		qs_projects_records = api._gui_find('Project',
											[['fm', 'is_not', None]],
											add_custom_columns = False)
		qs_projects = {x['fm']: qshot._entity_hash(x)
		               for x in qs_projects_records}

	fmhours2 = []
	for fh in fmhours:
		if fh['sheet_activity_id'] != fh['activity.id']:
			# 1 Egen sykdom (egenmelding) (hele dager)
			# 2 Egen sykdom (sykemelding)
			# 3 Sykt barn
			# 4 Ferie (Permanent employees only)
			# 5 Ferie (Freelancers)
			# 6 Godkjent avspasering (hele dager)
			# 7 Godkjent permisjon (uten loenn)
			# 8 Godkjent permisjon m/loenn
			# 9 Ammefri
			# 11 Off Work (freelancer)
			if fh['sheet_activity_id']>11:
				msg = ('sheet_activity_id != activity.id - %s/%s'
					   % (fh['sheet_activity_id'], fh['activity.id']))
				qshot.report_message(msg, level='warn', extra_data={'fh_id': fh['id']})
				qshot.RAISE_HELL(msg)
		assert fh['sheet_employee_id'] == fh['fm_employee.id']

		fh2 = {'hello': '20owe'}
		for k, v in fh.items():
			if '.' in k:
				key, subkey = k.split('.')
				fh2.setdefault(key, {'hello': '31e13'})
				fh2[key][subkey] = v
			else:
				fh2[k] = v

		if get_qshot_users: # fixme: Cache this
			fh2['qshot_user'] = qs_users.get(fh['sheet_employee_id'], {})

		if get_qshot_projects: # fixme: Cache this
			fh2['qshot_project'] = qs_projects.get(fh['project_id'],{})

		fh2['activity_label'] = fh2['activity_label'] or ''
		fh2['code'] = (u'{sheet_year}/{sheet_month} - {project_name}; '
					   u'{fm_employee[nickname]} - {activity_label}'
					   .format(**fh2))
		fmhours2.append(fh2)
	[(x['sheet_month'], x['activity_label'], x['id']) for x in fmhours2]
	fmhours2.sort(key=lambda x: (x['sheet_month'], x['activity_label'], x['id']))
	if qdbg._CAST_QA_ROWS_TO_CLASSES:
		return map2(qdbg.QaHoursRow, fmhours2)
	return fmhours2

def rotate_fm_rows(fm_rows, tech_debt=randint(10, 100)):
	"""
	Takes  Qore timesheet rows in original horizontal Qore format - which has
	31 columns representing the days in a month - and turns them into a list of
	28 to 31 individual entries per row- each containing hours worked and user
	comment (if any) for each day in the month.
	"""
	vertical = []
	for row in fm_rows:
		days = cal.monthrange(row['sheet_year'], row['sheet_month'])[1]
		for daynum in range2(1, days+1):
			date = dt.date(row['sheet_year'], row['sheet_month'], daynum)
			entry = {k: row[k] for k in ['id', 'activity', 'activity_label',
			                             'activity_name', 'code', 'created',
			                             'fm_employee', 'fm_project', 'qshot_project']}
			entry.update({
			    'source':       'qore',
			    'date':         date,
			    'week':         date.isocalendar()[1],
			    'day_name':       date.strftime('%a').lower(),
			    'projectname':  row['fm_project']['name'],
			    'hours':        float(row['sheet_day_%i' % daynum] or 0),
			    'comment':      row['sheet_day_%i_text' % daynum],
				'hello':        's921hs'
			    })
			entry['qore_crap'] =\
			    {k: row[k] for k in ['sheet_flag',  'imported_hours', 'payment_type',
			                         'activity_number', 'activity_type', 'approve_hr',
			                         'approve_pm', 'approve_user', 'billable',
			                         'days_locked']}
			vertical.append(entry)
	vertical.sort(key=lambda x: (x['date'], x['activity_label']))

	if qdbg._CAST_QA_ROWS_TO_CLASSES:
		return map2(qdbg.QoreDay, vertical)
	return vertical

##	return _wing_ide_fix(fm_rows, tech_debt)
##
##def _wing_ide_fix(fm_rows, tech_debt):
##	# for row in fm_rows: print('{id} - {sheet_month}: {activity_label}'.format(**row))
##	vertical = []
##	for row in fm_rows:
##		days = cal.monthrange(row['sheet_year'], row['sheet_month'])[1]
##		for daynum in range(1, days+1):
##			date = dt.date(row['sheet_year'], row['sheet_month'], daynum)
####			entry.update({
####			    'source':       'qore',
####			    'date':         date,
####			    'week':         date.isocalendar()[1],
####			    'day_name':       date.strftime('%a').lower(),
####			    'projectname':  row['fm_project']['name'],
####			    'hours':        float(row['sheet_day_%i' % daynum] or 0),
####			    'comment':      row['sheet_day_%i_text' % daynum],
####			    })
####			entry['qore_crap'] =\
####			    {k: row[k] for k in ['sheet_flag',  'imported_hours', 'payment_type',
####			                         'activity_number', 'activity_type', 'approve_hr',
####			                         'approve_pm', 'approve_user', 'billable',
####			                         'days_locked']}
####			vertical.append(entry)
####	vertical.sort(key=lambda x: (x['date'], x['activity_label']))
####	if _CAST_ROWS_TO_CLASSES:
####		return map(QoreDay, vertical)