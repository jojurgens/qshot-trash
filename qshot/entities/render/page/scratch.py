
import datetime as dt
import MySQLdb
import database_config
import qshot.sql.helpers as sqh
import qshot.programs.qube.qube_db as qdb
from decimal import Decimal
import qshot.loggers as _loggers
LOG = _loggers.register_logger(_loggers.get_logname(__file__))

def load(self, entities, filters=None):
	"""
	Get jobs from the renderjob cache table.
	A query may look something like this: ::

	   SELECT *
	   FROM   renderjob
	   WHERE  (( NAME LIKE 'kutoppen%q031.0_s001.0%arno%'
	              OR NAME LIKE '%kutoppen%redshift%q031.0_s001.0%'
	              OR NAME LIKE '%kutoppen%houdini%q031.0_s001.0%'
	              OR NAME LIKE '%kutoppen%q031.0_s001.0%nuke%' ))
	          AND ( timesubmit > '2018-02-20 00:00:00'
	                 OR timestart > '2018-02-20 00:00:00'
	                 OR timecomplete > '2018-02-20 00:00:00' )
	          AND deleted = 0
	   ORDER  BY id ASC

	Currently supported filters: ::

	   {'arnold_only': False,
	    'last_7_days': True,
	    'limit_shots': 10}
	"""

	LOG.info('Load renders %s')
	filters = filters or {}
	if filters.get('limit_shots'):
		entities = entities[:filters['limit_shots']]

	jobname_clauses = []
	for ent in entities:
		if filters.get('arnold_only'):
			jobname_clauses.append((" (name LIKE '{0}%{1}%arnold%'"
						            "  OR name LIKE '%{0}%redshift%{1}%')")\
						           .format(ent['projectname'], ent['code']))
		else:
			jobname_clauses.append((" (name LIKE '{0}%{1}%arno%'"
						            "  OR name LIKE '%{0}%redshift%{1}%'"
						            "  OR name LIKE '%{0}%houdini%{1}%'"
						            "  OR name LIKE '%{0}%{1}%nuke%')")\
						           .format(ent['projectname'], ent['code']))
	jobname_clauses = ' OR '.join(jobname_clauses)

	if filters.get('last_7_days'):
		weekago = (dt.datetime.now() - dt.timedelta(days=7)).strftime('%Y-%m-%d')
		weekago = (" AND (timesubmit>'{0}' OR timestart>'{0}' OR timecomplete>'{0}')"\
				   .format(weekago+' 00:00:00'))
		jobname_clauses = '(%s)' % jobname_clauses
	else:
		weekago = ''

	jobquery = ('SELECT * FROM renderjob WHERE %s %s AND deleted=0 ORDER BY id ASC' \
		        % (jobname_clauses, weekago))
	jobs = sqh.execute(jobquery)
	if not jobs:
		return

	# Fill in some more info abuot each job from Qube's pfx_dw.job_fact table
	pfx_jobfacts = get_job_facts(jobs)
	pfx_jobfacts = dict((x['id'],x) for x in pfx_jobfacts)

	pfx_columns = ['week_complete','week_submit', 'cpu_hours','cpu_avg','work_avg']
	for job in jobs:
		if job['id'] in [163628,163729,163619]:
			# Silly hack to aoid having to set the
			## [and then he died, without finishing the comment,
			## so no one will ever know]
			job['status'] = 'complete'

		if job['id'] in pfx_jobfacts:
			for k in pfx_columns:
				job[str(k)] = pfx_jobfacts[job['id']][k]
			for k in ('cpu_hours','cpu_avg','work_avg'):
				if job[k]:
					job[k] = round(job[k],1)

			if job['week_complete']:
				if job['timecomplete']:
					job['week'] = [job['timecomplete'].year, job['week_complete']]
				else:
					# fail on (208433L, 'kutoppen: q019.0_s009.0 - custom_bg v003 (arnold, borja)')
					job['week'] = [2018, job['week_complete']]
			else:
				job['week'] = [job['timesubmit'].year, job['week_submit']]
		else:
			job.update({'week': [None, None],
						'cpu_hours': None,
						'cpu_avg': None,
						'work_avg': None})

	jobs.reverse()

	# Set a few more columns programmatically
	for i, job in enumerate(jobs):
		for k in ('peak','cpu_use',):
			if job[k]==-2:
				job[k] = None

		if 'houdini' in job['name'].lower():
			job['type'] = 'Houdini'
			job['frames'] = ''
		elif 'nuke' in job['name'].lower():
			job['type'] = 'Nuke'
		else:
			job['type'] = 'Arnold'

		job['code']       = '%03d' % i
		job['projectname'] = 'projectname'
		job['entity_type']= 'Render'
##		#job['qube_jobs']    = qube_jobs.get(job['id'])
##		if job.get('qube_jobs'):
##			job['status'] = qdb.QUBE_STATUS.get(job['qube_jobs']['status'], job['qube_jobs']['status'])
##		else:
##			job['qube_jobs'] = {}
##			job['status'] =  'deleted from database'
##
##		if job['completed']:
##			job['completed']  = dt.datetime.strptime(job['completed'], '%Y-%m-%d')
##
##	# hook up more data cached in Qshot's database, if available
##	for i, job in enumerate(all_jobs):
##		if job['id'] in job_summaries:
##			job.update(job_summaries[job['id']])

	self.GRID._afterLoad(jobs, emit_selection_changed=True, caller='Render Page.load')



def get_job_facts(jobs):
	"""Get job info from Qube's pfx_dw.job_fact table, matching on project and shotname"""

	querystr = """
	SELECT
	    WEEK(DATE_FORMAT(FROM_UNIXTIME(`job_timecomplete`),'%Y-%m-%d'), 1) AS 'week_complete',
	    WEEK(DATE_FORMAT(FROM_UNIXTIME(`job_timesubmit`),'%Y-%m-%d'), 1)   AS 'week_submit',
	    job_id AS id,
	    job_name,
	    `cpu_seconds`/60/60 AS 'cpu_hours',
	    `work_count` AS frames,
	    (`cpu_seconds` / work_count) / 60 AS cpu_avg,
	    `worktime_avg`/60 AS 'work_avg',
	    DATE_FORMAT(FROM_UNIXTIME(`job_timecomplete`),'%Y-%m-%d') AS 'completed'
	FROM job_fact
	WHERE job_id IN ({0})""".format(','.join(map(str, [x['id'] for x in jobs])))

	pfx_jobfacts = qdb.execute_query(querystr, 'pfx_dw')
	for job in pfx_jobfacts:
		for k in ('work_avg','cpu_hours','cpu_avg'):
			if job[k] is not None and int(job[k])==0:
				job[k] =  None
	return pfx_jobfacts