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


def saveTask(self, args):
	from qshot.sql.model import Task
	import qshot.constants as c
	#import qshot.api.task as api_task
	self._log.debug('Save task')
	self.widget.setCursor(Qt.BusyCursor)

	status = args['entities'][0]['status']

	tasks_ids = [t['id'] for t in args['entities']]
	tasks = Task.find(Task.id.in_(tasks_ids))
	for t in tasks:
		t.status = status
	Task.commit()

	update_rows = []
	for row in self.entities():
		if row['task_id'] in tasks_ids:
			update_rows.append({'id': row['id'], 'task_status': status})

	assert c.QGRID_UPDATEROWS
	self.pageGrid._gridUpdateRows(update_rows, caller='saveTask2018') # qclock


	"""
	from qshot.entities.note.create_task_status_notes import show_taskstatus_notes_dialog
	note = show_taskstatus_notes_dialog(self.widget, self.page_type,
                                        args['step'], currentSelection,
                                        args['values'])
	if note and self.GUI.panels['noteWidget']:
		# todo: Reload parent when this is called from subtab
		self.GUI.panels['noteWidget'].reloadNotes()
	"""
	# # #
	"""
	currentSelection = self.selectedEntities()

	args['step'] = args['entities'][0]['step']

	tasks = api_task._deprecated_create_update(args['step'],
											   args[c.grSave_entities],
											   return_entities = True,
											   **args[c.grSave_values])
	if not tasks:
		# debug
		tasks = api_task._deprecated_create_update(args['step'],
												   args[c.grSave_entities],
												   return_entities = True,
												   **args[c.grSave_values])
	if not all([isinstance(x, dict) for x in tasks]):
		# Disgusting bugs here - we're using ugly old api_task._deprecated_create_update().
		# Among other things, it returns entities or records, and we need tasks
		# that have been fetched by reader in order to insert a bunch of extra
		# columns. We won't fix more than asolutely necessary
		task_ids = [t.id for t in tasks]
		tasks2 = rd.find_tasks([['id','is', task_ids]])
		try:
			tasks = tasks2._raw
		except:
			tasks = tasks2

	if tasks:
		if self.page_type=='Task':
			assert c.QGRID_UPDATEROWS
			self.pageGrid._gridUpdateRows(tasks, caller='saveTask2018') # qclock
		else:
			injectData = {}
			for t in tasks:
				linkId = t[t['link_type'].lower()+'_id']
				injectData[linkId] = t
			self.pageGrid.gridUpdater._updateChildTasks(injectData)
	"""
	#from qshot.entities.note.create_task_status_notes import show_taskstatus_notes_dialog
	#note = show_taskstatus_notes_dialog(self.widget, self.page_type,
    #                                    args['step'], currentSelection,
    #                                    args['values'])
	#if note and self.GUI.panels['noteWidget']:
	#	# todo: Reload parent when this is called from subtab
	#	self.GUI.panels['noteWidget'].reloadNotes()
    #
	#if args['step']=='anim' and all([e.get('status')=='apr' for e in args['entities']]):
	#	self._command_delegator(c.SUBMIT_CACHE, {'show_question': True,
	#											 'message': 'Do you want to submit a final cache of approved shots?' })

	self.widget.setCursor(Qt.ArrowCursor)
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
	import render_page.qube.qube_db as qdb
	pfx_jobfacts = qdb.execute_query(querystr, 'pfx_dw')
	for job in pfx_jobfacts:
		for k in ('work_avg','cpu_hours','cpu_avg'):
			if job[k] is not None and int(job[k])==0:
				job[k] =  None
	return pfx_jobfacts