import time
import datetime as dt
import MySQLdb
import database_config
import qshot.sql.helpers as sqh
import qshot.programs.qube.qube_db as qdb
from decimal import Decimal
import qshot.loggers as _loggers
LOG = _loggers.register_logger(_loggers.get_logname(__file__))


from qshot.api.find import find

def load(self, entities, arnold_only=True, last_7_days=False, limit_shots=None):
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
	#filters = filters or {}
	if limit_shots:
		entities = entities[:limit_shots]

	filters = [['shot_id','is', [x['id'] for x in entities]]]

	if arnold_only:
		filters.append(['rendertype','is',['render',
		                                   'render_extra',
		                                   'render_main',
		                                   'render_preview',
		                                   'render_still',
		                                   'render_test']])
		filters.append(['name','contains', '(arnold'])

	if last_7_days:
		date = (dt.datetime.now() - dt.timedelta(days=7)).date()
		filters.append({'operator': 'any',
		                'conditions':[['timesubmit',   '>=', date],
		                              ['timestart',    '>=', date],
		                              ['timecomplete', '>=', date]]})

	conditions = {'operator':'all', 'conditions': filters}
	jobquery = find('Renderjob', conditions=conditions, return_query=True)
	import qshot.sql.helpers as sqh

	tm1 = time.time()
	jobs = sqh.execute(jobquery.format_query())
	tm1 = time.time()-tm1

	if not jobs:
		self.clear()
		return

	# Fill in some more info about each job from Qube's pfx_dw.job_fact table

	tm2 = time.time()
	pfx_jobfacts = get_job_facts(jobs)
	pfx_jobfacts = dict((x['id'],x) for x in pfx_jobfacts)
	tm2 =  time.time()-tm2

	##print '%s/%s-%s\n%s' % (round(tm1, 2), round(tm2, 2), round(tm1+tm2, 2),
	##                        jobquery.replace(' AND','\n\t\tAND'))

	pfx_columns = ['week_complete','week_submit', 'cpu_hours','cpu_avg','work_avg']
	for job in jobs:
		if job['rendertype'].startswith('render_'):
			job['rendertype']=job['rendertype'].replace('render_','').capitalize()
		else:
			job['rendertype']=job['rendertype'].capitalize()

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

##	rendertypes = {
##	    "ass"           : 'Ass',
##	    "cache"         : 'Cache',
##	    "comp"          : 'Comp',
##	    "render_extra"  : 'Extra layers',
##	    "render_main"   : 'Main',
##	    "render_preview": 'Preview',
##	    "render_still"  : 'Still',
##	    "rvio"          : 'Rvio'
##	    }
##	# Set a few more columns programmatically
##	for i, job in enumerate(jobs):
##		job['rendertype'] = rendertypes.get(job['rendertype'], job['rendertype'])
##		for k in ('peak','cpu_use',):
##			if job[k]==-2:
##				job[k] = None
##
##		if 'houdini' in job['name'].lower():
##			job['type'] = 'Houdini'
##			job['frames'] = ''
##		elif 'nuke' in job['name'].lower():
##			job['type'] = 'Nuke'
##		else:
##			job['type'] = 'Arnold'
##
##		job['code']       = '%03d' % i
##		job['projectname'] = 'projectname'
##		job['entity_type']= 'Render'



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