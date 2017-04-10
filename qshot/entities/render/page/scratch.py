import datetime as dt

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
	jobfacts = _execute_query(querystr, 'pfx_dw')
	print querystr
	#/*`cpu_seconds`>0*/

	jobname_clause2 = (" name LIKE '{0}%{1}%arno%'"
	                  " OR name LIKE '%{0}%houdini%{1}%'").format(entities[0]['projectname'],
	                                                                 entities[0]['code'])

	jobquery = ('SELECT id, name,priority,`status`,`user`,todo,restrictions,requirements,'
	            'reservations,groups,prototype,reason,timesubmit,running,eta,`start`,pending,waiting,done'
	            ' FROM job WHERE %s') % jobname_clause2
	#            ' FROM job WHERE id IN (%s)') % ','.join(map(str, [x['id'] for x in data]))
	jobdata = _execute_query(jobquery, 'qube')
	#jobdata = dict((x['id'],x) for x in jobdata)

	all_jobs = jobfacts[:]
	jobfacts = dict((x['id'],x) for x in jobfacts)
	for job in jobdata[:]:
		if job['id'] not in jobfacts:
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
		else:
			jobfacts[job['id']]['jobdata'] = job

	all_jobs = sorted(all_jobs, key=lambda x: x['id'])
	all_jobs.reverse()
	for i, x in enumerate(all_jobs):
		for k in ('cpu_hours','cpu_avg','work_avg'):
			if x[k]:
				x[k] = round(x[k],1)
		if 'houdini' in x['job_name'].lower():
			x['type'] = 'Houdini'
		else:
			x['type'] = 'Arnold'
		x['code']       = '%03d' % i
		x['projectname'] = 'projectname'
		x['entity_type']= 'Render'
		#x['jobdata']    = jobdata.get(x['id'])
		if x.get('jobdata'):
			x['status'] = QUBE_STATUS.get(x['jobdata']['status'], x['jobdata']['status'])
		else:
			x['jobdata'] = {}
			x['status'] =  'deleted from database'

		if x['completed']:
			x['completed']  = dt.datetime.strptime(x['completed'], '%Y-%m-%d')

	self.GRID._afterLoad(all_jobs, emit_selection_changed=True, caller='Render Page.load')

import MySQLdb
import database_config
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