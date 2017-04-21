
import datetime as dt
import MySQLdb
import database_config
import qshot.sql.helpers as sqh
import qshot.programs.qube.qube_db as qdb
from decimal import Decimal

def load(self, entities):
	pfx_jobfacts = get_job_facts(entities)
	pfx_jobfacts = dict((x['id'],x) for x in pfx_jobfacts)
	#_execute_query(querystr, 'pfx_dw')
	#/*`cpu_seconds`>0*/

	jobname_clause2 = (" name LIKE '{0}%{1}%arno%'"
		               " OR name LIKE '%{0}%houdini%{1}%'"
		               " OR name LIKE '%{0}%{1}%nuke%'").format(entities[0]['projectname'],
		                                                        entities[0]['code'])

	jobquery = ('SELECT * FROM renderjob WHERE %s ORDER BY id ASC') % jobname_clause2
	#            ' FROM job WHERE id IN (%s)') % ','.join(map(str, [x['id'] for x in data]))
	jobs = sqh.execute(jobquery)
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

	self.GRID._afterLoad(jobs, emit_selection_changed=True, caller='Render Page.load')



def get_job_facts(entities):
	jobname_clause = (" job_name LIKE '{0}%{1}%arno%'"
		              " OR job_name LIKE '%{0}%houdini%{1}%'").format(entities[0]['projectname'],
		                                                              entities[0]['code'])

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
	WHERE {0}""".format(jobname_clause)
	pfx_jobfacts = qdb.execute_query(querystr, 'pfx_dw')
	for job in pfx_jobfacts:
		for k in ('work_avg','cpu_hours','cpu_avg'):
			if int(job[k])==0:
				job[k] =  None
	return pfx_jobfacts