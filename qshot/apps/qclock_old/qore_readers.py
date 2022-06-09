# -*- coding: utf-8-*-

import time
import datetime as dt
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
##if _COMPARE_TO_OLD:
##	def normalize_hours(filters=None, qshot_activities=False, filter_days=False,
##		                use_test_db=False, show_all_activities=True,
##		                add_missing_days=False, query_name=''):
##		"""
##		Flatten the spreadsheet-type schema in Qore's Qa_hours table into a list
##		with one entry per user/day/activity: ::
##
##			thing     day1      day2      day3
##			foo       a         b         c
##			bobby     x         y         z
##
##
##			thing    day      value
##			foo      1        a
##			foo      2        b
##			foo      3        c
##			bar      1        x
##			bar      2        y
##			bar      3        z
##
##		"""
##		if qshot._RUNNING_QCLOCK2 and not query_name:
##			qshot.RAISE_HELL('query name')
##
##		args = locals().copy()
##		args.pop('add_missing_days')
##
##		import qshot.apps.fmsync.filemaker_old  as old
##		OLD = old.normalize_hours(**args)
##
##		# New spaghetti that helps us untangle old spaghetti...
##		if 'dev' in __file__:
##			NEW = normalize_hours_NEW(add_missing_days=True, **args)
##			OLD = old.normalize_hours(**args)
##
##			if  OLD != NEW:
##				from qshot.lib.qdebug.helpers import compare_dicts
##				for i, old_result in enumerate(OLD):
##					new_result = NEW[i]
##					if old_result != new_result:
##						compare_dicts(old_result, new_result, prefix = '[%i]' % i,
##							          ignore_missing_1=True)
##						compare_dicts(new_result, old_result, prefix = '[%i]' % i,
##							          ignore_missing_2=True)
##
##			if not add_missing_days:
##				# Do it again or real
##				NEW = normalize_hours_NEW(add_missing_days=False, **args)
##			return NEW
##		else:
##			return OLD
##else:
def normalize_hours(filters=None, qshot_activities=False, filter_days=False,
                        use_test_db=False, show_all_activities=True,
                        add_missing_days=False, query_name=''):
	args = locals().copy()
	return normalize_hours_NEW(**args)


import pprint
def normalize_hours_NEW(filters=None, qshot_activities=False,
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
##	# This is probably possible to do much more efficently in Pandas.
##	# but trying to remember the syntax gives me nose bleeds
##	def killme(x, y):
##		# Arntzen Party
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
				    # sett det samme, men kan være døpt om av linje til noe annet fornuftig
				    # hvis vi vil spesifisere.
				    #
				    # Det er label som syns i menyer i Qore. Det kan f.eks være Plakat til
				    # trykk På den måten kan vi ha flere SET MODEL aktiviteter, og holde
				    # kontroll på ulike oppgaver vi gir artistene
				    'hrs_activity_name':  row['activity_name'],
					'hrs_activity_label': row['activity_label'],

				    # Should NOT use  activity_label if row['activity']['name'] is empty,
				    # but leave it so we don't break anything right before release
				    'fm_activity_name':   row['activity']['name'] or row['activity_label'],

				    # same...s
					'fm_activity_label':  row['activity']['label'] or row['activity_label'],
					# .........................................................

					'fm_activity_id':	 row['sheet_activity_id'],
					'fm_activity_number':row['activity']['number'],
					'fm_category_label': row['activity']['category_label'],
					'fm_activity_ended': row['activity']['ended_task'] in (1, True),
					'fm_project_id':	 row['project_id'],
					'fm_employee_id':	 row['sheet_employee_id'],
					'fm_project_name':   row['project_name'],
					'fm_username':	     row['employee']['nickname'],
					'user_id':           row['qshot_user'].get('id'),

				    'qs_asset_type':     row['activity']['qs_asset_type'],
				    'qs_entity_type':    row['activity']['qs_entity_type'],
				    'qs_step':           row['activity']['qs_entity_type']
				}
				if add_sourcedata:
					data['_sourcedata'] = row
				data['key'] = (int(row['id']), d)
				row_entries.append(data)
		flattened.extend(row_entries)

	if add_missing_days:
		##	print(u'{month}-{day}: {fm_username} - {fm_project_name}/{fm_activity_label}'
		##	      u' -- {hours}h   {comment}'.format(**row))
		# Cheap shithack to show ALL activities in QClock gui - not just those
		# for current day

		# This part desperately needs a gigarefactor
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
					'date':              dt.date(row['sheet_year'], row['sheet_month'], day),
					'year':              row['sheet_year'],
					'month':             row['sheet_month'],
					'day':               day,
					'hours':             0,
					'comment':           '',
					'status':            'placeholder',

					'hrs_activity_name': row['activity_name']    or row['activity_label'],
					'fm_activity_name':  row['activity']['name'] or row['activity_label'],

					'hrs_activity_label':row['activity_label'],
					'fm_activity_label': row['activity']['label'] or row['activity_label'],


					'fm_activity_id':    row['sheet_activity_id'],
					'fm_activity_number':row['activity']['number'],
					'fm_category_label': row['activity']['category_label'],
					'fm_project_id':     row['project_id'],
					'fm_employee_id':    row['sheet_employee_id'],
					'fm_project_name':   row['project_name'],
					'fm_username':       row['employee']['nickname'],
					'user_id':           row['qshot_user'].get('id'),

				    # Things we don't want, but move slow and stop breaking things!
					'fm_activity_ended': row['activity']['ended_task'] in (1, True),

				    'qs_asset_type':     row['activity']['qs_asset_type'],
				    'qs_entity_type':    row['activity']['qs_entity_type'],
				    'qs_step':           row['activity']['qs_entity_type']
				}
				if add_sourcedata:
					data['_sourcedata'] = row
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
	LOG.debug('')
	from qshot.config.tasks import get_steps_all
	from qshot import api
	qs_steps = get_steps_all()

	# Pretty sure TechFix isn't meant to correspond to any Qshot task steps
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
	#print('# get_activities query:\n%s\n' % query)

	activities = fm.execute_fm_query(query, query_name='get_activities')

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
	LOG.debug('')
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