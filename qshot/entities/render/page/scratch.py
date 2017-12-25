
import datetime as dt
import MySQLdb
import database_config
import qshot.sql.helpers as sqh
import qshot.programs.qube.qube_db as qdb
from decimal import Decimal
import qshot.loggers as _loggers
LOG = _loggers.register_logger(_loggers.get_logname(__file__))

def load(self, entities, filters=None):
	LOG.info('Load renders %s')
	filters = filters or {}
	if filters.get('limit_shots'):
		entities = entities[:filters['limit_shots']]

	pfx_jobfacts = get_job_facts(entities)
	pfx_jobfacts = dict((x['id'],x) for x in pfx_jobfacts)
	#_execute_query(querystr, 'pfx_dw')
	#/*`cpu_seconds`>0*/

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
	#            ' FROM job WHERE id IN (%s)') % ','.join(map(str, [x['id'] for x in data]))
	jobs = sqh.execute(jobquery)
	if not jobs:
		return
	pfx_jobfacts = get_job_facts(jobs)
	pfx_jobfacts = dict((x['id'],x) for x in pfx_jobfacts)
	#qube_jobs = dict((x['id'],x) for x in qube_jobs)

##	from qshot import Path
##	all_jobs = pfx_jobfacts[:]
##	pfx_jobfacts = dict((x['id'],x) for x in pfx_jobfacts)
##	if pfx_jobfacts:
##		job_summaries = get_job_summary(pfx_jobfacts.keys())
##	else:
##		job_summaries = {}
##
	pfx_columns = ['week','cpu_hours','cpu_avg','work_avg']
	for job in jobs:
		if job['id'] in [163628,163729,163619]:
			# Silly hack to aoid having to set the
			job['status'] = 'complete'

		if job['id'] in pfx_jobfacts:
			for k in pfx_columns:
				job[str(k)] = pfx_jobfacts[job['id']][k]
			for k in ('cpu_hours','cpu_avg','work_avg'):
				if job[k]:
					job[k] = round(job[k],1)
			year = 	1
			if job['timecomplete'] and job['timecomplete'].year != dt.datetime.now().year:
				job['week'] = '%s/%s' % (job['timecomplete'].year, job['week'])
		else:
			job.update({'week': '',
						'cpu_hours': None,
						'cpu_avg': None,
						'work_avg': None})
##
##	# --------------------------------------------------------------------------
##	# Extract various data from Qube's job_facts table
	#jobs = sorted(jobs, key=lambda x: x['id'])
	jobs.reverse()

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

	self.GRID.LOADER.fillGrid(jobs, emit_selection_changed=True, caller='Render Page.load')



def get_job_facts(jobs):
	#jobname_clause = (" job_name LIKE '{0}%{1}%arno%'"
	#	              " OR job_name LIKE '%{0}%houdini%{1}%'").format(entities[0]['projectname'],
	#	                                                              entities[0]['code'])
	#
	querystr = """
	SELECT
	    WEEK(DATE_FORMAT(FROM_UNIXTIME(`job_timecomplete`),'%Y-%m-%d'), 1) AS 'week',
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