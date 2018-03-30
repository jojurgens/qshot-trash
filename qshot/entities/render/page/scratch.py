import time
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
		jobname_clauses.append(
	        "name LIKE '{0}%{1}%'".format(ent['projectname'], ent['code']))
	if len(jobname_clauses)>1:
		jobname_clauses = '(%s)' % ' OR '.join(jobname_clauses)
	else:
		jobname_clauses = jobname_clauses[0]

	if filters.get('arnold_only'):
		jobname_clauses += " AND software='arnold'"
	else:
		jobname_clauses += " AND rendertype NOT IN ('rvio','','ass')"

	if filters.get('last_7_days'):
		weekago = (dt.datetime.now() - dt.timedelta(days=7)).strftime('%Y-%m-%d')
		weekago = (" AND (timesubmit>'{0}' OR timestart>'{0}' OR timecomplete>'{0}')"\
				   .format(weekago+' 00:00:00'))
		jobname_clauses = '(%s)' % jobname_clauses
	else:
		weekago = ''

	jobquery = ('SELECT * FROM renderjob WHERE %s %s AND deleted=0 ORDER BY id ASC' \
		        % (jobname_clauses, weekago))

	##tm1 = time.time()
	jobs = sqh.execute(jobquery)
	print jobquery.replace(' AND','\n\t\tAND')
	##tm1 =  time.time()-tm1

	if not jobs:
		return

	# Fill in some more info about each job from Qube's pfx_dw.job_fact table

	##tm2 = time.time()
	pfx_jobfacts = get_job_facts(jobs)
	pfx_jobfacts = dict((x['id'],x) for x in pfx_jobfacts)
	##tm2 =  time.time()-tm2

	##print '%s/%s-%s\n%s' % (round(tm1, 2), round(tm2, 2), round(tm1+tm2, 2),
	##                        jobquery.replace(' AND','\n\t\tAND'))

	pfx_columns = ['week_complete','week_submit', 'cpu_hours','cpu_avg','work_avg']
	for job in jobs:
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
					# Failed on (208433L, 'kutoppen: q019.0_s009.0 - custom_bg v003 (arnold, borja)')
					job['week'] = [2018, job['week_complete']]
			else:
				job['week'] = [job['timesubmit'].year, job['week_submit']]
		else:
			job.update({'week': [None, None],
						'cpu_hours': None,
						'cpu_avg': None,
						'work_avg': None})

	jobs.reverse()

	rendertypes = {
	    "ass"           : 'Ass',
	    "cache"         : 'Cache',
	    "comp"          : 'Comp',
	    "render_extra"  : 'Extra layers',
	    "render_main"   : 'Main',
	    "render_preview": 'Preview',
	    "render_still"  : 'Still',
	    "rvio"          : 'Rvio'
	    }
	# Set a few more columns programmatically
	for i, job in enumerate(jobs):
		job['rendertype'] = rendertypes.get(job['rendertype'], job['rendertype'])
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



	self.pageGrid.LOADER.fillGrid(jobs, emit_selection_changed=True, caller='Render Page.load')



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