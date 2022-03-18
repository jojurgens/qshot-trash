# -*- coding: utf-8 -*-
from __future__ import print_function
import time
import datetime as dt
import pymysql
from sync_hours_helpers import _log1, _log2, _log3, _log_error, _log_warn, _log_sql_message

CURSOR = None
CONNECTION = None
TEST_DATABASE = False
if TEST_DATABASE:
	print('FILEMAKER TEST_DATABASE')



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

class Credentials(object):
	@classmethod
	def qshot_test(cls):
		from qshot.sql.database import DATABASE_SETTINGS
		ip = DATABASE_SETTINGS['mysql_hostname']
		user = DATABASE_SETTINGS['mysql_user']
		pw = DATABASE_SETTINGS['mysql_password']
		db = 'qshot4'#+'_dev'
		return [ip, user, pw, db]

	@classmethod
	def fm(cls):
		if TEST_DATABASE:
			raise RuntimeError('use TEST_DATABASE')
		ip = "mysql.kvart.no"
		user = "qa_filemaker_jo"
		pw = "j0k3RKhy10eEvpfinTE4rqsL"
		db = "qa_filemaker"
		return [ip, user, pw, db]

	@classmethod
	def fm_test(cls, force=False):
		if not TEST_DATABASE and not force:
			raise RuntimeError('not use TEST_DATABASE')
		ip = "mysql.kvart.no"
		user = "qa_filemaker_jo"
		pw = "j0k3RKhy10eEvpfinTE4rqsL"
		db = 'qa_filemaker_dev'
		return [ip, user, pw, db]

	@classmethod
	def default(cls):
		if TEST_DATABASE:
			return cls.fm_test()
		else:
			return cls.fm()

def connect_fm():
	tm = time.time()
	global CURSOR, CONNECTION
	CONNECTION = pymysql.connect(cursorclass=pymysql.cursors.DictCursor,
	                             charset="utf8",
	                             *Credentials.default())

	CURSOR = CONNECTION.cursor()
	tm = time.time()-tm
	if tm > 0.09:
		_log_sql_message('FM: Connected in {:.2f} seconds'.format(time.time()-tm))
	return CONNECTION

def reconnect_fm():
	return connect_fm()


def execute_fm_query(querystr, commit=False, use_default_connection=True,
					 use_test_db=False, quiet=False):
	tm = time.time()
	if use_test_db:
		tm = time.time()
		connection = pymysql.connect(cursorclass=MySQLdb.cursors.DictCursor,
									 charset="utf8",
									 *Credentials.fm_test(True))

		cursor = connection.cursor()
		close = True
		_log2('FM: Connected to test db in {:.2f} seconds'.format(time.time()-tm))
	elif use_default_connection:
		if not CURSOR:
			connect_fm()
		cursor = CURSOR
		connection = CONNECTION
		close = False
	else:
		connection = connect_fm()
		cursor = connection.cursor()
		close = True

	if querystr=='SELECT * FROM qa_employees_safe WHERE id=None':
		raise Exception("User does not exist in Qore, or user's Filemaker id has not been set in Qshot")

	try:
		cursor.execute(querystr)
	except:
		# possibly failed because of disconnect. So make one more attempt
		connect_fm()
		cursor = CURSOR
		connection = CONNECTION
		try:
			cursor.execute(querystr)
		except Exception as err:
			raise Exception('Query error: `%s` - %s' % (querystr, repr(err)))
	result = cursor.fetchall()

	if not quiet:
		queryclean = ' '.join([x.strip() for x in querystr.split('\n')])
		if querystr.lower().startswith('select'):
			_log_sql_message(u'FM: Found {count} row{s} in {tm:.2f} seconds with query "{query}"'
							 .format(count=len(result), s='' if len(result)==1 else '',
									 tm=time.time()-tm, query=queryclean))
		else:
			_log_sql_message(u'FM: Executed query in {tm:.2f} seconds - "{q}"'
							 .format(tm=time.time()-tm, q=queryclean))

	if commit:
		connection.commit()

	if close:
		connection.close()
	return result


def get_hours(conditions=None, get_qshot_users=True, get_qshot_projects=None,
			  qshot_activities=False, use_test_db=False):
	"""
	Get mega list of all hours from Filemaker, with names merged in from
	qa_employees_safe and qa_activities. Add Qshot user records where match found
	"""
	# Always recycle connection
	reconnect_fm()

	if get_qshot_projects or get_qshot_users or conditions:
		from qshot import _entity_hash
		from qshot import api
		from qshot.api import find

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


	fmhours = execute_fm_query(querystr, use_test_db=use_test_db)

	if get_qshot_users:
		qs_users = {x['fm']: _entity_hash(x)
		            for x in api.find('User', [['fm', 'is_not', None]])}
	if get_qshot_projects:
		qs_projects = {x['fm']: _entity_hash(x)
		               for x in api.find('Project', [['fm', 'is_not', None]])}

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

def normalize_hours(filters=None, qshot_activities=False, filter_days=False,
					use_test_db=False, show_all_activities=True,
                    add_missing_days=False):
	args = locals().copy()
	#args.pop('add_missing_days')

	#NEW = normalize_hours_NEW(add_missing_days=True, **args)
    #
	## New spaghetti that helps us untangle old spaghetti...
	## Get results using old method
	#import qshot.apps.fmsync.filemaker_old  as old
	#OLD = old.normalize_hours(**args)
    #
	#if OLD != NEW:
	#	from qshot.lib.qdebug.helpers import compare_dicts
	#	for i, old_result in enumerate(OLD):
	#		new_result = NEW[i]
	#		if old_result != new_result:
	#			compare_dicts(old_result, new_result, prefix = '[%i]' % i)
	#			compare_dicts(new_result, old_result, prefix = '[%i]' % i)
    #
	#if not add_missing_days:
	#	# Do it again or real
	NEW = normalize_hours_NEW(**args)
	return NEW


def normalize_hours_NEW(filters=None, qshot_activities=False, filter_days=False,
					use_test_db=False, show_all_activities=True,
                    add_missing_days=False):
	"""
	Get all qa_hours rows and flatten them into a list of dicts with
	per-day entries.

	``filters`` should be a Qshot filter list or condition dict.
	"""
	def killme(x, y):
		# Arntzen Party
		return y
		return x + ': ' + y
	tm = time.time()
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
				    # sett det samme, men kan være døpt om av linje til noe annet fornuftig
				    # hvis vi vil spesifisere.
				    #
				    # Det er label som syns i menyer i Qore. Det kan f.eks være Plakat til
				    # trykk På den måten kan vi ha flere SET MODEL aktiviteter, og holde
				    # kontroll på ulike oppgaver vi gir artistene
				    'hrs_activity_name': killme('hrs_name', row['activity_name']),
				    'fm_activity_name':  killme('ac_name', row['activity']['name']),           #  or row['activity_label']),

				    'hrs_activity_label': killme('hr_label', row['activity_label']),
				    'fm_activity_label':  killme('ac_label', row['activity']['label']),        # or row['activity_label']),
				    # .........................................................

				    'fm_activity_id':    row['sheet_activity_id'],
				    'fm_activity_number':row['activity']['number'],
					'fm_category_label': row['activity']['category_label'],
				    'fm_activity_ended': row['activity']['ended_task'] in (1, True),
					'fm_project_id':     row['project_id'],
					'fm_employee_id':    row['sheet_employee_id'],
					'fm_project_name':   row['project_name'],
					'fm_username':       row['employee']['nickname'],
					'user_id':           row['qshot_user'].get('id')
				}
				data['key'] = (int(row['id']), d)
				row_entries.append(data)
		flattened.extend(row_entries)

	if add_missing_days:
		# Some kind of ugly QClock hack. Don't remember exactly
		# I think the above gets us hours for one specific day
		#  {'conditions': [['sheet_day_26', 'is_not', (None, 0)],
		#                  ['sheet_day_26_text', 'is_not',  (None, '')]]
		#   'operator': 'any'
		#
		# Whereas now we want to get everythig for the whole month...
		#   {'conditions': [['sheet_day_26', 'is', (None, 0)],
        #                   ['sheet_day_26_text', 'is', (None, '')]]

		# This is awfully confusing, I know. But it was written in panic when
		# we had to ship tis shit. So we're slowly untangling it now...

		# Shoud just get everything at once, and filter it manually

		cond2 = filters
		if filters:
			filters2 = filters['conditions'][0]
			if isinstance(filters2, dict) and 'FILTERHACK2021' in filters2:
				filters2 = filters['conditions'][0]['FILTERHACK2021']
				cond2 = {
					'conditions': [
					    {
					        'conditions': filters2,
					        'operator': 'all'
					    }
					]
				}

		fm_hours2 = get_hours(cond2, qshot_activities=qshot_activities,
			                 use_test_db=use_test_db)

		row_ids = [x['fm'] for x in flattened]
		for row in fm_hours2:
			if row['id'] not in row_ids:
				if filters:
					day = filters['conditions'][0].get('HACK__DAY', 1)
				else:
					day = 1
				data = {
					'entity_type':      'QoreEntry',
					'fm':                row['id'],
					'code':              row['code'],
					'date':              dt.date(row['sheet_year'],
					                             row['sheet_month'],
					                             day),
					'year':              row['sheet_year'],
					'month':             row['sheet_month'],
					'day':               day,
					'hours':             0,
					'comment':           '',
					'status':            'placeholder',

					'hrs_activity_name': killme('*hrs_name', row['activity_name']),
					'fm_activity_name':  killme('*ac_name', row['activity']['name']),#  or row['activity_label']),

					'hrs_activity_label': killme('*hr_label', row['activity_label']),
					'fm_activity_label':  killme('*ac_label', row['activity']['label']),# or row['activity_label']),


					'fm_activity_id':    row['sheet_activity_id'],
					'fm_activity_number':row['activity']['number'],
					'fm_activity_ended': row['activity']['ended_task'] in (1, True),
					'fm_category_label': row['activity']['category_label'],
					'fm_project_id':     row['project_id'],
					'fm_employee_id':    row['sheet_employee_id'],
					'fm_project_name':   row['project_name'],
					'fm_username':       row['employee']['nickname'],
					'user_id':           row['qshot_user'].get('id')
				}
				data['key'] = (int(row['id']), day)
				row_ids.append(row['id'])
				flattened.append(data)

	print('Got FM stuff in %s' % (time.time()-tm))
	return flattened

def get_activities(project_id=None, qshot_activities=None, entity_type='',
				   asset_type='', ended=False, sort_steps=False):
	"""
	**qshot_activities**:
	Only get activities where qs_entity_type is set,
	meaning it macthes a Qshot entity type.

	**ended**:
	Include activities that have been finished in Qore

	**asset_type**:
	Get activities for given asset type (char, prop, set), but ALSO any
	asset activities that DO NOT have asset_type specified. Usually, QClock
	will try to find an activity with matching asset type to write to, and
	fall back to prop for unknown asset types (vehicle, setdress, etc).
	However, we may have a single activity with no asset type specified for
	some steps - for example design
	"""
	from qshot.config.tasks import get_steps_all
	from qshot import api
	qs_steps = get_steps_all()

	# Pretty sure TechFix isn't meant to correspond to anyQshot task steps
	# Just ignore quietly for now and deal with it later
	clauses = ["qs_step IS NOT NULL AND qs_step NOT IN  ('','techfix')"]

	if project_id:
		clauses.append('project_id=%i' % project_id)
	if entity_type:
		clauses.append("qs_entity_type='%s'" % entity_type)

	if qshot_activities is True:
		clauses.append("qs_entity_type IS NOT NULL AND qs_entity_type NOT IN ('', '-none')")
	elif entity_type:
		entity_type_clause = "qs_entity_type='%s'" % entity_type
		if entity_type_clause not in clauses:
			clauses.append(entity_type_clause)
	elif qshot_activities is False:
		clauses.append("(qs_entity_type IS NULL OR qs_entity_type IN ('', '-none'))")

	if asset_type:
		# Get activities for given asset type (char, prop, set), but ALSO any
		# asset activities that DO NOT have asset_type specified.
		if asset_type.lower() not in ('char', 'prop', 'set'):
			asset_type = 'prop'
		clauses.append("(qs_asset_type='%s'"
		               " OR qs_asset_type=''"
		               " OR qs_asset_type IS NULL)" % asset_type)

	if ended=='ENDED ONLY (SECRET HACK CAUSE IM LAZY)':
		clauses.append("ended_task=1")
	elif not ended:
		clauses.append("ended_task=0")

	query = 'SELECT * FROM Qa_activities WHERE \n  ' + '\n  AND '.join(clauses)
	print(query)

	activities = execute_fm_query(query)

	for ac in activities:
		if ac['qs_step'] in (None, '', '-none'):
			qshot.RAISE_HELL('Activity has no step')
		elif ac['qs_step'] not in qs_steps:
			ac['step_obj'] = qs_steps.get('UNKNOWN STEP')
		else:
			step = ac['qs_step']
			if step=='ligh':
				step = 'light' # waiting for Arntzen
			ac['step_obj'] = qs_steps.get(step)

	if sort_steps:
		activities = sorted(activities, key=lambda ac: [ac['qs_entity_type'],
														ac['project_id'],
														ac['step_obj'].weight])
	return activities

def get_ended_activities(qshot_activities=True):
	activities = get_activities(qshot_activities=qshot_activities,
	                            ended='ENDED ONLY (SECRET HACK CAUSE IM LAZY)')
	return activities

"""
from UserList import UserList
class ActivityList(object):
	def ended(self):
		return ActivityList([x for x in self if not x['ended']])
	def active(self):
		return ActivityList([x for x in self if x['ended']])

class ActivitiesCache(object):
	_activities = []
	_fetched = None

	@classmethod
	def all(cls):
		if not cls._activities:
			cls.fetch()
		elif (dt.datetime.now() - cls._fetched).seconds > 300:
			cls.fetch()
		return cls._activities

	@classmethod
	def fetch(cls):
		activities = get_activities()
		cls._activities = ActivityList(activities)
		cls._fetched = dt.datetime.now()
		return cls._activities

	@classmethod
	def clear(cls):
		cls._activities = None
"""
if __name__=='__main__':
	#from qshot import api
    #
	#cond = [[u'sheet_employee_id', 'is', 375],
    #        [u'sheet_year', 'is', 2021],
    #        [u'sheet_month', 'is', 6]]
	#api_query = api.QuerySet('Qa_hours',
	#                         secret_argument='fm_hours',
	#                         fancyfilters=cond).print_query()
    #
    #
	#hoes = api.find('Qa_hours').execute()
	#ac = get_activities(project_id=138, qshot_activities=True, sort_steps=True)
	#ho = normalize_hours(cond)
	connect_fm()
	activities = get_activities()
	ended = get_ended_activities()
	ended