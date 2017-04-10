
import datetime as dt
import MySQLdb
import database_config
import qshot.sql.helpers as sqh


QUBE_STATUS = {
    336:  'running',
    272:  'blocked',
    16: 'complete',
    320: 'pending',
    5: 'suspended',
    32: 'failed',
    48: 'killed',
    8: 'waiting',
    9: 'unknown',
    10: 'warning',
    11: 'badlogin'}

def load(self, entities):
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
	pfx_jobfacts = _execute_query(querystr, 'pfx_dw')
	print querystr
	#/*`cpu_seconds`>0*/

	jobname_clause2 = (" name LIKE '{0}%{1}%arno%'"
	                  " OR name LIKE '%{0}%houdini%{1}%'").format(entities[0]['projectname'],
	                                                                 entities[0]['code'])

	jobquery = ('SELECT id, name,priority,`status`,`user`,todo,restrictions,requirements,'
	            'reservations,groups,prototype,reason,timesubmit,running,eta,`start`,pending,waiting,done'
	            ' FROM job WHERE %s') % jobname_clause2
	#            ' FROM job WHERE id IN (%s)') % ','.join(map(str, [x['id'] for x in data]))
	qube_jobs = _execute_query(jobquery, 'qube')
	#qube_jobs = dict((x['id'],x) for x in qube_jobs)

	from qshot import Path
	all_jobs = pfx_jobfacts[:]
	pfx_jobfacts = dict((x['id'],x) for x in pfx_jobfacts)
	if pfx_jobfacts:
		job_summaries = get_job_summary(pfx_jobfacts.keys())
	else:
		job_summaries = {}

	for job in qube_jobs[:]:
		if job['id'] in pfx_jobfacts:
			#all_jobs.append({'week':0,
			#                 'completed':'',
			#                 'job_name':job['name'],
			#                 'cpu_hours': None,
			#                 'cpu_avg': None,
			#                 'work_avg': None,
			#                 'frames': None,
			#                 'qube_jobs': job,
			#                 'status': job['status'],
			#                 'id': job['id']})
			#else:
			for k in pfx_jobfacts[job['id']]:
				job[str(k)] = pfx_jobfacts[job['id']][k]
			#pfx_jobfacts[job['id']]['qube_jobs'] = job
		else:
			all_jobs.append({'week':0,
			                 'completed':'',
			                 'job_name':job['name'],
			                 'cpu_hours': None,
			                 'cpu_avg': None,
			                 'work_avg': None,
			                 'frames': None,
			                 'jobdata': job,
			                 'status': job['status'],
			                 'id': job['id']})

	# --------------------------------------------------------------------------
	# Extract various data from Qube's job_facts table
	all_jobs = sorted(all_jobs, key=lambda x: x['id'])
	all_jobs.reverse()
	for i, job in enumerate(all_jobs):
		for k in ('cpu_hours','cpu_avg','work_avg'):
			if job[k]:
				job[k] = round(job[k],1)
		if 'houdini' in job['job_name'].lower():
			job['type'] = 'Houdini'
		else:
			job['type'] = 'Arnold'
		job['code']       = '%03d' % i
		job['projectname'] = 'projectname'
		job['entity_type']= 'Render'
		#job['qube_jobs']    = qube_jobs.get(job['id'])
		if job.get('qube_jobs'):
			job['status'] = QUBE_STATUS.get(job['qube_jobs']['status'], job['qube_jobs']['status'])
		else:
			job['qube_jobs'] = {}
			job['status'] =  'deleted from database'

		if job['completed']:
			job['completed']  = dt.datetime.strptime(job['completed'], '%Y-%m-%d')

	# hook up more data cached in Qshot's database,if available
	for i, job in enumerate(all_jobs):
		if job['id'] in job_summaries:
			job.update(job_summaries[job['id']])

	self.GRID._afterLoad(all_jobs, emit_selection_changed=True, caller='Render Page.load')


def get_job_summary(ids):
	query = 'SELECT * FROM renderjob WHERE id IN (%s)' % ','.join(map(str,ids))
	jobs = sqh.execute(query)
	# just handle suckers with no data yet
	##no_info = [x for x in jobs if not x['peak'] and 'arnold' in x['name']]
	##if no_info:
	##	import qshot.programs.qube.qube_cache as qube_cache
	##	qube_cache.extract_from_arnold_logs
    ##
	return dict((x['id'],x) for x in jobs)


def jobinfo(id):
	try:
		import qb
	except:
		sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
		import qb
	return qb.jobinfo(id=id, fields=['agenda'])

def _execute_query(querystr, db):
	db = MySQLdb.connect(host   = database_config.mysql_hostname,
	                     port   = database_config.mysql_port,
	                     user   = database_config.mysql_user,
	                     passwd = database_config.mysql_password,
	                     db     = db,
	                     cursorclass = MySQLdb.cursors.DictCursor)
	cursor = db.cursor()
	cursor.execute(querystr)
	result = cursor.fetchall()
	cursor.close()
	return list(result)