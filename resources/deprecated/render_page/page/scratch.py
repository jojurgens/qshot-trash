import time
import datetime as dt
import MySQLdb

import qshot
import qshot.sql.helpers as sqh
from decimal import Decimal
from qshot import loggers
from qshot.qsix import map2
LOG = loggers.getLogger(__name__)

import qshot.api as api
from qshot import api
from qshot.qt import QtGui, QtCore, Qt


def make_condition(clauses):
	if clauses:
		return {
	        'operator': 'all',
	        'conditions':  clauses}
	return {}

def getfuckingQubeFilters(self, caller='', resolveShots=None):
	standardFilters = self.get_standard_filters(caller)
	if standardFilters.pop('custom_search_filter', None):
		qshot.RAISE_HELL('get_standard_filters')
		return filters
	standardFilters.pop('seqlist-hack-2018', None)
	standardFilters.pop('sequences', None)
	if standardFilters:
		qshot.RAISE_HELL('get_standard_filters')
	# --------------------------------------------------------------------------
	filters = []
	sequences = self.boxes['seqlist'].content.selectedEntities()
	if sequences:
		if resolveShots:
			seq_ids = ','.join(map2(str, [x['id'] for x in sequences]))
			# Oh my God, one of those HACKS! Makes me feel nervous, but also
			# somewhat excited. Will the hack work? Will no one realise that it
			# does its job beautifully, and spending hours on a refactor doesn't
			# actually make any difference? Our children will know
			#
			# Seriously though - renderjobs contain shot id - not seq id  -
			# so when filtering by seq, we need to figure out the seq ids,
			# which isn't supported by that pice of shit qshot api
			shots = api.execute_query('SELECT id FROM Shot WHERE sequence_id IN (%s)' % seq_ids)
			shot_ids = [x['id'] for x in shots]
		else:
			# What the hell is this. We only resolve seq ids when called from
			# LoadManager, but this method is called by others as well. Not sure
			shot_ids = [0]
		filters.append(['shot_id', 'is', shot_ids])

	qbfilters = self.boxes['qube'].getBoxFilters()
	if qbfilters:
		filters.extend(qbfilters['conditions'])

	rbox = self.boxes['rendertype']
	selectedTypes = [x.DADADATA for x in rbox.listWidget.selectedItems()]
	selectedTypeCodes = [x['code'] for x in selectedTypes]

	if selectedTypeCodes==['* All Renders']:
		types = [r['code'] for r in self.renderTypes if r['code'].startswith('render')]
		filters.append(['rendertype', 'is', types])
	elif selectedTypeCodes==['* All Full Renders']:
		types = [r['code'] for r in self.renderTypes
		         if r['code'].startswith('render')
		         and r['code'] not in ('render_preview', 'render_still',
		                               'render_test', 'render_main')]
		filters.append(['rendertype', 'is', types])
	elif selectedTypeCodes:
		filters.append(['rendertype','is',selectedTypeCodes])

	if filters:
		if 'qshot' not in selectedTypeCodes:
			filters.append(['rendertype', 'is_not', 'qshot'])
		pid = self.config_page['project']['id']
		if ['project_id', 'is', pid] not in filters:
			filters.append(['project_id', 'is', pid])

		return {
		    'operator': 'all',
		    'conditions':  filters}
	else:
		return {}

def loadSubTab(self, entities, arnold_only=True, exclude_preview=False,
               exclude_failed=False, last_7_days=False, limit_shots=None):
	LOG.info('Load renders')
	if limit_shots:
		entities = entities[:limit_shots]
	if not entities:
		self.clear()
		return

	if entities[0]['entity_type']=='Version':
		filters = [['version_id', 'is', [x['id'] for x in entities]]]
	else:
		filters = [['shot_id', 'is', [x['id'] for x in entities]]]

	filters.append(['rendertype', 'is_not', 'qshot'])

	if arnold_only:
		filters.append(['rendertype', 'startswith', 'render'])
	if exclude_preview:
		filters.append(['rendertype', 'is_not', 'render_preview'])
	if exclude_failed:
		filters.extend((
		        ['status', 'is', ['complete', 'running']],
		        ['complete', 'is_not', 0],
		        ['status_override', 'is_not', 'ignored']))

	if last_7_days:
		date = (dt.datetime.now() - dt.timedelta(days=7)).date()
		filters.append({'operator': 'any',
		                'conditions':[['timesubmit',   'larger_or_equal', date],
		                              ['timestart',    'larger_or_equal', date],
		                              ['timecomplete', 'larger_or_equal', date]]})

	conditions = {'operator':'all', 'conditions': filters}
	jobfind = api._gui_find('Renderjob', conditions=conditions)
	import qshot.sql.helpers as sqh

	tm1 = time.time()
	jobs = sqh._sq_exe(jobfind._queryset.format_query())
	tm1 = time.time()-tm1

	if not jobs:
		self.clear()
	else:
		return cleanupResult(jobs, callback=lambda jobs: _loadCallback(self, jobs))

def _loadCallback(self, jobs):
	pageGrid = self.pageGrid if hasattr(self, 'pageGrid') else self.PAGEDADDY.pageGrid
	pageGrid.LOADER.fillGrid(jobs, emit_selection_changed=True, caller='Render Page.load')

def loadMainRenderPage(self, conditions):
	# ugly hacking
	boxgui =  self.PAGEDADDY.sidebar.boxes['qube'].gui
	if boxgui.w_enable_limit.isChecked():
		limit = boxgui.w_limit.value()
	else:
		limit = 0

	import qshot.sql.model as m

	if limit:
		jobfind = api._gui_find('Renderjob', conditions=conditions,
		                        order_by=[m.Renderjob.id.desc()],
		                        map_entity = False)
		# Fixme: Api should support limit and offset!
		jobfind._queryset.query = jobfind._queryset.query.limit(limit)
	else:
		jobfind = api._gui_find('Renderjob', conditions=conditions,
		                        map_entity=False)

	jobs = jobfind.execute()

	if not jobs:
		self.PAGEDADDY.clear()
	else:
		return cleanupResult(jobs, lambda jobs: _loadCallback(self, jobs))

def cleanupResult(jobs, callback=None):
	"""Fill in some more info about each job from Qube's pfx_dw.job_fact table"""
	for job in jobs:
		job['entity_type'] = 'Renderjob'

		if job['status_override']:
			job['status_orig'] = job['status']
			job['status'] = job['status_override']

		if not job['rendertype_override']:
			job['rendertype_override'] = job['rendertype']

		if job['rendertype_override'].startswith('render_'):
			job['rendertype_override']=job['rendertype_override']
		else:
			job['rendertype_override']=job['rendertype_override']

		job.update({'week': [None, None],
	                'cpu_hours': None,
	                'cpu_avg': None,
	                'work_avg': None})
	if callback:
		callback(jobs)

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
	WHERE job_id IN ({0})""".format(','.join(map2(str, [x['id'] for x in jobs])))
	from . import render_page.qube.qube_db as qdb
	pfx_jobfacts = qdb.execute_query(querystr, 'pfx_dw')
	for job in pfx_jobfacts:
		for k in ('work_avg','cpu_hours','cpu_avg'):
			if job[k] is not None and int(job[k])==0:
				job[k] =  None
	return pfx_jobfacts