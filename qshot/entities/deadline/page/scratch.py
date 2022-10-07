import time
import datetime as dt
import MySQLdb

import qshot
import qshot.sql.helpers as sqh
from decimal import Decimal
from qshot import loggers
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




def _dataSetter_statusSummary(self, x, xx, colConfig, rowData):
	text = (
		'<font color="{queue}">{QueuedChunks}</font>'
		' {SuspendedChunks}'
		' <font color="{rendering}">{RenderingChunks}</font>'
		' <font color="{failed}">{FailedChunks}</font>'
		' <font color="{completed}">{CompletedChunks}</font>'
		).format(f1 = 'font color="',
				 f2 = '</font>',
				 queue = 'orange',
				 suspended='grey',
				 rendering = 'lightgreen',
				 failed = 'pink',
				 completed = 'lightblue',
				**rowData)
	longText = ('Queued: {QueuedChunks}, Suspended: {SuspendedChunks},'
				' Rendering: {RenderingChunks}, Failed: {FailedChunks},'
				' Completed: {CompletedChunks}'
			.format(**rowData))
	toolTip = """
<table>
  <tr><td>Queued:</td><td>{QueuedChunks}</td></td>
  <tr><td>Suspended:</td><td>{SuspendedChunks}</td></td>
  <tr><td>Rendering:</td><td>{RenderingChunks}</td></td>
  <tr><td>Failed:</td><td>{FailedChunks}</td></td>
  <tr><td>Completed:</td><td>{CompletedChunks}</td></td>""".format(**rowData)


	return {
		'value': longText,
		'display': text,
		'cellData-hello':   'r2r2r',
		'tooltip': toolTip,
		#'group': date.strftime('%A, %b %d'),
		#'groupSort': 'Completed: ', # this not working - shows month number not string
		'sort': rowData['CompletedChunks']
		}



import pprint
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
	filters = {}
	sequences = self.boxes['seqlist'].content.selectedEntities()
	if len(sequences)==1:
		filters['Props.Ex1'] = sequences[0]['code']
	elif sequences:
		filters['Props.Ex1'] = {'$in': [q['code'] for q in sequences]}

	deadline_filters = self.boxes['qube'].getBoxFilters()
	filters.update(deadline_filters)
	pprint.pprint(filters)
	return filters
	if 1:
		if resolveShots:
			seq_ids = ','.join(map(str, [x['id'] for x in sequences]))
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



def getStatusFilters(self, values):
	#filters = {}
	#statuses = []
    #
	## **************************************************************************
	## FIXME: We have Qube filtering stuff in both
	## C:\qvisten_pipeline\qshot-dev\qshot\entities\shot\page\shot_sidebar_scratch.py
	## C:\qvisten_pipeline\qshot-dev\qshot\entities\render\page\scratch.py
	## render.page.scratch.getfuckingQubeFilters calls shot_sidebar_scratch.getQubeFilters,
	## but there is someoverlap.
	## **************************************************************************
	from qshot.lib.qdead.qshot_util.status import dead_statusnumbers
	active    = 1
	suspended = 2
	complete  = 3
	failed    = 4
	pending   = 6

	statuses = []
	chunk_count = []
	#if
	#
	#statuses = []
	#filters = [['project_id', 'is', self.config_page['project']['id']]]
	#OP, COND = 'operator', 'conditions'
  #
	#conditions = {
	#    OP: 'all',
	#    COND: filters,
	#    'this_gonna_be_changed_in_qshot3':'qube',
	#    'custom_search':True}
	#

	if values['status_blocked']:
		statuses.append(dead_statusnumbers.pending) # 6
	if values['status_failed']:
		statuses.append(dead_statusnumbers.failed) # 4
	if values['status_complete']:
		statuses.append(dead_statusnumbers.complete) # 3
##	if values['status_complete']:

	#if values['status_pending']:
	#	statuses.append('pending')
	#if values['status_running']:
	#	chunk_count = {'RenderingChunks': {'$gt': 0}}
	if values['status_pending'] and values['status_running']:
		statuses.append(dead_statusnumbers.active)
	elif values['status_pending']:
		chunk_count = {'Stat': dead_statusnumbers.active,
		               'RenderingChunks': 0}
	elif values['status_running']:
		chunk_count = {'RenderingChunks': {'$gt': 0}}
##		if chunk_count:
##			chunk_count = {'$or': [{'RenderingChunks': {'$gt': 0}},
##
##			                       ]}
####		statuses.append('running')
####	if values['status_complete']:
####		statuses.append('complete')

	if len(statuses)==1:
		status_filter = {'Stat': statuses[0]}
	elif statuses:
		status_filter = {'Stat': {'$in': statuses}}
	else:
		status_filter = {}

	if status_filter and chunk_count:
		return {'$or': [status_filter, chunk_count]}
	else:
		return status_filter or chunk_count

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
	WHERE job_id IN ({0})""".format(','.join(map(str, [x['id'] for x in jobs])))
	import render_page.qube.qube_db as qdb
	pfx_jobfacts = qdb.execute_query(querystr, 'pfx_dw')
	for job in pfx_jobfacts:
		for k in ('work_avg','cpu_hours','cpu_avg'):
			if job[k] is not None and int(job[k])==0:
				job[k] =  None
	return pfx_jobfacts