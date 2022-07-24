# -*- coding: utf-8-*-
from __future__ import print_function


import time
import datetime as dt
import pprint
import qshot
from qshot import api, loggers
from qshot.api import find

from qshot.apps.fmsync import filemaker as fm
from .sync_hours_helpers import _log1, _log2, _log3, _log_error, _log_warn, _log_sql_message
LOG = loggers.getLogger(__name__)

"""
2021-06-21 21:54
FM: Found 3 row in 60.91 seconds with query "SELECT * FROM Qa_activities WHERE qs_step IS NOT NULL AND qs_step != '' AND project_id=138 AND qs_entity_type='Sequence' AND qs_entity_type='Sequence' AND ended_task=0"
++ lots more hangs until 21:57
"""

# Shows all qa_hours, with names merged in from qa_employees_safe and qa_activities
FM_HOURS_QUERY = """
SELECT empl.shortname  AS `employee.name`,
       empl.firstname  AS `employee.firstname`,
       empl.middlename AS `employee.middlename`,
       empl.lastname   AS `employee.lastname`,
       empl.shortname  AS `employee.shortname`,
       empl.nickname   AS `employee.nickname`,
       empl.id         AS `employee.id`,
       ac.id    AS `activity.id`,
       ac.Name  AS `activity.name`,
       ac.label AS `activity.label`,
       ac.number AS `activity.number`,
       ac.ended_task AS `activity.ended_task`,
       ac.category_label AS `activity.category_label`,
       ac.qs_entity_type AS `activity.qs_entity_type`,
       ac.qs_asset_type AS `activity.qs_asset_type`,
       ac.qs_step AS `activity.qs_step`,
       hr.*
FROM `qa_hours` AS hr
    LEFT JOIN `qa_employees_safe` AS empl ON  empl.id = hr.sheet_employee_id
    LEFT JOIN `qa_activities`     AS ac   ON  ac.id = hr.sheet_activity_id
""".strip().strip()

# Get all activities with project name from qa_projects
QA_ACTIVITIES_QUERY = """
SELECT prj.name AS fm_projectname, ac.*
FROM `qa_activities` AS ac
LEFT JOIN `qa_projects` AS prj
ON ac.project_id = prj.id
""".strip()



def get_hours(conditions=None, get_qshot_users=True, get_qshot_projects=None,
			  qshot_activities=False, use_test_db=False):
	"""
	Get mega list of all hours from Filemaker, with names merged in from
	qa_employees_safe and qa_activities. Add Qshot user records where match found
	"""
	LOG.debug('')
	# Always recycle connection
	fm.reconnect_fm()

	querystr = FM_HOURS_QUERY
	if conditions:
		# Hack Schmackadoodle - use Qshot's query bulder for conditions, and then
		# combble the query str together with the query we'll execute on Filemaker
		# database
		api_query = api.QuerySet('Qa_hours',
		                         secret_argument='fm_hours',
		                         conditions=conditions)
		api_querystr = api_query.format_query()
		api_clause = api_querystr.split('WHERE ')[-1].split('ORDER BY')[0].strip()

		querystr += '\n  WHERE %s' % api_clause.replace('`Qa_hours`.', 'hr.')

	if not qshot_activities:
		querystr +=  "\n    AND " if conditions else "\n   WHERE "
		querystr += ("(qs_entity_type IS NULL OR qs_entity_type ='')"
					 "\n    AND (qs_step IS NULL OR qs_step='')")


	fmhours = fm.execute_fm_query(querystr, use_test_db=use_test_db,
	                              query_name='qore.readers.get_hours')

	if get_qshot_users:
		qs_users = {x['fm']: qshot._entity_hash(x)
		            for x in api._gui_find('User', [['fm', 'is_not', None]])}
	if get_qshot_projects:
		qs_projects = {x['fm']: qshot._entity_hash(x)
		               for x in api._gui_find('Project', [['fm', 'is_not', None]])}

	fmhours2 = []
	for fh in fmhours:
		fh2 = {} # massage fm data before converting to Row entries
		for k, v in fh.items():
			if '.' in k:
				key, subkey = k.split('.')
				fh2.setdefault(key, {})
				fh2[key][subkey] = v
			else:
				# Sam's stupid column naming
				fh2[k.replace(' ', '_')] = v

		#fh2['fm'] = fh['id']#fh2.pop('id')
		fh2['code'] = (u'{sheet_year}/{sheet_month} - {project_name} - '
					   u'{employee[nickname]} - {activity_label}'
					   .format(**fh2))
		if get_qshot_users:
			fh2['qshot_user'] = qs_users.get(fh['sheet_employee_id'], {})
		if get_qshot_projects:
			fh2['qshot_project'] = qs_projects.get(fh['project_id'],{})
		fmhours2.append(fh2)
	return fmhours2


_COMPARE_TO_OLD = False

def normalize_hours(filters=None, qshot_activities=False,
					filter_days=False, filter_dates=None,
					use_test_db=False, show_all_activities=True,
					add_missing_days=False, query_name='',
					add_sourcedata=False):
	"""
	Get all qa_hours rows and flatten them into a list of dicts with
	per-day entries.

	``filters`` should be a Qshot filter list or condition dict.

	This code is an evil pile of poo, but we will stop using Qore, so I just
	don't wanna spend more time on it than absolutely necessary
	"""
	LOG.debug('arntzen party')
	args = locals().copy()
	try:
		args['cond'] = filters['conditions'][0]['conditions']
		args.pop('filters')
	except:
		pass
	print('normalize_hours:\n%s\n' % pprint.pformat(args))

	tm = time.time()
	# Get list of all hours from Filemaker, with names merged in from
	# qa_employees_safe and qa_activities. Add Qshot user records where match found
	fm_hours = get_hours(filters, qshot_activities=qshot_activities, use_test_db=use_test_db)

	flattened = []
	for row in fm_hours:
		if filter_days:
			# The original qa_hours table contains all days as columns, whereas here,
			# we want to normalize the data so that we get one entry per day. Each row
			# contains 31 columns for hours and comments, so if we want data for
			# specific says, we need to exclude any other days
			days = filter_days
		else:
			days = range(1, 32)

		row_entries = []
		for d in days:
			from calendar import monthrange
			num_days = monthrange(2022, row['sheet_month'])[1]
			if d > num_days:
				continue
			date = dt.date(row['sheet_year'], row['sheet_month'], d)
			if filter_dates:
				# more fine grained filtering used by QClock 2
				if date not in filter_dates:
					continue
			hours = row['sheet_day_%i' % d]
			comment = (row['sheet_day_%i_text' % d] or '').strip()
			if hours or comment:
				data = {
				    #'_row':              row,
					'entity_type':      'QoreEntry',
					'fm':                row['id'],
					'code':              row['code'],
					'date':              dt.date(row['sheet_year'], row['sheet_month'], d),
					'year':              row['sheet_year'],
					'month':             row['sheet_month'],
					'day':               d,
					'hours':             hours,
					'comment':           comment,
					'status':            'inserted',
					# .........................................................
					# Arntzen Party:
				    # Activity_name er navnet fra NFI malen f.eks SET MODEL. Label er stort
