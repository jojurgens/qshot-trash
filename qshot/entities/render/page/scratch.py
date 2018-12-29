import time
import datetime as dt
import MySQLdb

import qshot
import qshot.sql.helpers as sqh
import qshot.programs.qube.qube_db as qdb
from decimal import Decimal
import qshot.loggers as _loggers
LOG = _loggers.register_logger(_loggers.get_logname(__file__))

import qshot.api as api
from qshot.api.find import find

from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2


jobStatusColors = {
    'bg': {
        #'complete': Color2([216, 229, 254]),
        'complete': Color2([206, 219, 244]),
        'failed':   Color2([255, 216, 216]),
        'killed':   Color2([230, 220, 200]),
        'dying':    Color2([245, 235, 215]),
        'badlogin': Color2([255, 220, 220]),
        #'running':  Color2([216, 255, 216]), # qube color
        'running':  Color2([200, 251,  180]), # qshot color
        'failing':  Color2([225, 160, 122]),
        'blocked':  Color2([255, 255, 200]),
        #'pending':  Color2([255, 255, 255]),
        #'pending':  Color2([240, 240, 240]),
        'pending':  Color2([220, 220, 220]),
        'deleted': Color2([135, 135, 135])
    },
    'fg': {
        'complete':  Color2([  0,   0, 255]),
        'failed':    Color2([255,   0,   0]),
        'killed':    Color2([  0,   0,   0]),
        'dying':     Color2([ 25,  25,  25]),
        'badlogin':  Color2([  0,   0,   0]),
        'running':   Color2([  0, 178,   0]),
        'pending':   Color2([128, 128, 128]),
        'blocked':   Color2([255, 255,   0]),
        'suspended': Color2([255, 255,   0]),
        'failing':   Color2([225, 140, 105]),
    }
}


def QubeTextDelegate_getColors(self, painter, option, index, columnConfig,
                               fontColor, backgroundColor):
	colname = columnConfig.code
	customBgColor = False
	if colname in ('waiting', 'fucked', 'running', 'complete', 'chunks'):
		#backgroundColor = Color2([46, 78, 78])
		backgroundColor = Color2([47, 63, 63])
		customBgColor = True
	elif colname in ('cpu_hours','work_avg'):
		#backgroundColor = Color2([142, 94, 153])
		backgroundColor = Color2([78, 69, 92])

		customBgColor = True
	elif colname in ('week', 'timesubmit', 'timestart', 'timecomplete'):
		#backgroundColor = Color2([61, 89, 170])
		backgroundColor = Color2([55, 66, 99])
		customBgColor = True

	itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
	status = rowDataX['status']

	if status in ('deleted', 'ignored'):# and colname=='name':
		fontColor = QtGui.QColor(135, 135, 135)
	elif status:
		fontColor = jobStatusColors['bg'][status].qcolor

##	if colname=='rendertype':
####		rtype = data._rowSourceData['rendertype']
####		rtypeColors = {
####		    'Main': (255, 214, 0),
####		    'Extra': (221, 160, 221),
####		    'Still': (217, 165, 32),
####		    'Preview': (172, 216, 230),
####		    'Command': (150, 150, 150),
####		    'Ass': (180, 180, 180),
####		    'Other': (219, 219, 219)}
####		renderColor = rtypeColors.get(rtype, rtypeColors['Other'])
####		fontColor = QtGui.QColor(*renderColor)
##
##		rtype = data._rowSourceData['rendertype']
##		rtypeColors = {
##		    'Main': (232, 215, 133),
##		    'Extra': (226, 196, 226),
##		    'Comp': (204, 177, 110),
##		    'Preview': (172, 216, 230),
##		    'Still': (162, 156, 220),
##		    'Command': (150, 150, 150),
##		    'Test': (180, 180, 110),
##		    'Render': (160, 195, 148),
##		    'Ass': (190, 150, 190),
##		    'Cache': (180, 180, 180),
##		    'Other': (119, 119, 119)}
##		renderColor = rtypeColors.get(rtype, rtypeColors['Other'])
##		backgroundColor = Color2(renderColor).hsvChange(0,-44,-44)
##		fontColor = QtGui.QColor(20,20,20).toRgb()
##		customBgColor = True

	# The original row hover/selected color code is horribly messy.
	# Testing a little i this method to try to clean it up a bit
	HOVER = (option.state & QtGui.QStyle.State_MouseOver)
	if customBgColor:

		# selected row
		hey = 0
		if option.state & QtGui.QStyle.State_Selected:
			if index.row() % 2==0:
				hey = 'A selected hsv(0, 30, 30)'
				backgroundColor = backgroundColor.hsvChange(0, 30, 30)
			else:
				hey = 'B hsv(0, 30, 30)'
				backgroundColor = backgroundColor.hsvChange(0, 30, 20)
			if HOVER:
				hey += ' HOVER hsvChange(0, 20, 10)'
				backgroundColor = backgroundColor.hsvChange(0, 20, 10)
		else:
			if index.row() % 2==0:
				if HOVER:
					hey = 'A hsv(0, 10, -10) HOVER'
					backgroundColor = backgroundColor.hsvChange(0, 10, -10)
				else:
					hey = 'A hsv(0, 0, 10)'
					backgroundColor = backgroundColor.hsvChange(0, 0, 10)
			elif HOVER:
				hey = 'B hsv(0, 0, -15)'
				backgroundColor = backgroundColor.hsvChange(0, 0, -15)
		#backgroundColor = backgroundColor.qcolor

##	elif option.state & QtGui.QStyle.State_Selected:
##		if index.row() % 2==0:
##			backgroundColor = self._CACHED_COLORS['rowSelectedDark']
##			if HOVER:
##				backgroundColor = self._CACHED_COLORS['rowSelectedDark_hover']
##		else:
##			backgroundColor = self._CACHED_COLORS['rowSelected']
##			if not HOVER:
##				backgroundColor = self._CACHED_COLORS['rowSelected_hover']

		backgroundColor = backgroundColor.hsvChange(0, 50, 50)
		backgroundColor = backgroundColor.qcolor

	return fontColor, backgroundColor


def make_condition(clauses):
	if clauses:
		return {
	        'operator': 'all',
	        'conditions':  clauses}
	return {}

def getfuckingQubeFilters(self, caller='', resolveShots=None):
	filters = self.get_standard_filters(caller)
	if filters.pop('custom_search_filter', None):
		return filters
	conditions = {
	        'operator': 'all',
	        'conditions':  [['rendertype', 'is_not', 'qshot']]}

	sequences = self.boxes['seqlist'].content.selectedEntities()
	if sequences:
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
			from qshot.sql.helpers import execute
			shots = execute('SELECT id FROM Shot WHERE sequence_id IN (%s)' % seq_ids)
			shot_ids = [x['id'] for x in shots]
		else:
			# What the hell is this. We only resolve seq ids when called from
			# LoadManager, but this method is called by others as well. Not sure
			shot_ids = [0]
		conditions['conditions'].append(['shot_id', 'is', shot_ids])

	qbfilters = self.boxes['qube'].getBoxFilters()
	if qbfilters:
		conditions['conditions'].extend(qbfilters['conditions'])

	rbox = self.boxes['rendertype']
	rendertypes = [x.text() for x in rbox.listWidget.selectedItems()]
	if rendertypes:
		conditions['conditions'].append(['rendertype','is',rendertypes])
	if conditions['conditions']:
		project_id = self.config_page['project']['id']
		conditions['conditions'].append(['project_id', 'is', project_id])
		return  conditions
	else:
		return {}


##	filters = {}
##	if condition_groups:
##		filters['conditions'] = make_condition(condition_groups)
##	return filters

def loadSubTab(self, entities, arnold_only=True, last_7_days=False, limit_shots=None):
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
		                'conditions':[['timesubmit',   'larger_or_equal', date],
		                              ['timestart',    'larger_or_equal', date],
		                              ['timecomplete', 'larger_or_equal', date]]})

	conditions = {'operator':'all', 'conditions': filters}
	jobfind = api._gui_find('Renderjob', conditions=conditions)
	import qshot.sql.helpers as sqh

	tm1 = time.time()
	jobs = sqh.execute(jobfind._queryset.format_query())
	tm1 = time.time()-tm1

	if not jobs:
		self.clear()
	else:
		return cleanupResult(self, jobs)

def loadMainRenderPage(self, conditions):
	# ugly hacking
	boxgui =  self.PAGEDADDY.sidebar.boxes['qube'].gui
	if boxgui.w_enable_limit.isChecked():
		limit = boxgui.w_limit.value()
	else:
		limit = 0

	import qshot.sql.model as m

	if limit:
		jobfind = find('Renderjob', conditions=conditions,
		                order_by=[m.Renderjob.id.desc()],
		                map_entity = False)
		# Fixme: Api should support limit and offset!
		jobfind._queryset.query = jobfind._queryset.query.limit(limit)
	else:
		jobfind = find('Renderjob', conditions=conditions,
		               map_entity=False)

	jobs = jobfind.execute()

	if not jobs:
		self.PAGEDADDY.clear()
	else:
		return cleanupResult(self, jobs)

def cleanupResult(self, jobs):
	# TODO: This hould be done by RenderJob api.entity
	##if limit and len(jobs)>limit:
	##	jobs = sorted(jobs, key=lambda j: j['id'])
	##	jobs.reverse()
	##	jobs = jobs[:limit]

	# Fill in some more info about each job from Qube's pfx_dw.job_fact table

	tm2 = time.time()
	try:
		pfx_jobfacts = get_job_facts(jobs)
		pfx_jobfacts = dict((x['id'],x) for x in pfx_jobfacts)
	except MySQLdb.OperationalError:
		# We don't have access to the Qube database. Are we running this at Qvisten?
		pfx_jobfacts = {}

	tm2 =  time.time()-tm2

	##print '%s/%s-%s\n%s' % (round(tm1, 2), round(tm2, 2), round(tm1+tm2, 2),
	##                        jobquery.replace(' AND','\n\t\tAND'))

	pfx_columns = ['week_complete','week_submit', 'cpu_hours','cpu_avg','work_avg']
	for job in jobs:
		job['entity_type'] = 'Renderjob'
		if job['rendertype'].startswith('render_'):
			job['rendertype']=job['rendertype'].replace('render_','').capitalize()
		else:
			job['rendertype']=job['rendertype'].capitalize()
		job['rendertype'] = ' '+job['rendertype']

		if job['status_override']:
			job['status_orig'] = job['status']
			job['status'] = job['status_override']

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
			elif job['timesubmit']:
				# job['week'] = '%s-w%s' % (job['timesubmit'].year, job['week_submit'])
				job['week'] = [job['timesubmit'].year, job['week_submit']]
			else:
				job['week'] = [2042, 666]
		else:
			job.update({'week': [None, None],
						'cpu_hours': None,
						'cpu_avg': None,
						'work_avg': None})

	# jobs.reverse() seriously?
	""" QS3 - just removed in Qs2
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
		job['entity_type']= 'Render'\
	"""
	# Jesus, this is ugly. Refactor piled on top of refactor.
	pageGrid = self.pageGrid if hasattr(self, 'pageGrid') else self.PAGEDADDY.pageGrid
	pageGrid.LOADER.fillGrid(jobs, emit_selection_changed=True, caller='Render Page.load')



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