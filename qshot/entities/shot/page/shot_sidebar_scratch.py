"""
Various methods that are being actively developed, where we want to
reload the code each time the method is called.

Some of these should have been moved back into the maijn code long time ago,
but we're keeping them here to preserver compatibility with QShot 2 for the
time being.
"""
from __future__ import print_function
import datetime as dt
import time
import pprint
import qshot
import qshot.qt.qthelpers as qth

def getQubeGuiValues(self):
	values = {}
	for name, widget in self.gui.__dict__.items():
		if name.startswith('w_'):
			values[name[2:]] = qth.getValue(widget)

	if not isinstance(values['date'], dt.date):
		if hasattr(values['date'], 'toPyDate'):
			values['date'] = values['date'].toPyDate()
		else:
			values['date'] = values['date'].toPython()

	values['_filter_by_status'] = any([getattr(self.gui, w).isChecked()
                                           for w in ['w_status_complete', 'w_status_failed',
                                                     'w_status_pending', 'w_status_running']])
	# Only shotpage has rendertype combo
	if self.config_page['page_type']=='Render':
		values['rendertype'] = ''

	return values

def getQubeFilters(self, values):
	filters = {}
	statuses = []

	# **************************************************************************
	# FIXME: We have Qube filtering stuff in both
	# C:\qvisten_pipeline\qshot-dev\qshot\entities\shot\page\shot_sidebar_scratch.py
	# C:\qvisten_pipeline\qshot-dev\qshot\entities\render\page\scratch.py
	# render.page.scratch.getfuckingQubeFilters calls shot_sidebar_scratch.getQubeFilters,
	# but there is someoverlap.
	# **************************************************************************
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
##		filters = {}
##	if values['status_pending'] and values['status_blocked']:
##		if values['status_running']:
##			filters['Stat'] = [dead_statusnumbers.pending,
##			                   dead_statusnumbers.active]
##		else:
##			filters['Stat'] = [dead_statusnumbers.pending,
##			                   dead_statusnumbers.active]
##			filters['RenderingChunks'] = 0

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

	if statuses:
		filters.append({
		    'conditions': [{
		        'conditions': [['status', 'is', statuses],
		                       ['status_override','is','']],
		        'operator': 'all'
		        },{
		        'conditions': [['status_override','is',statuses]],
		        'operator': 'all'}],
		    'operator': 'any'
		})

	if statuses and values['enable_date_search']:
		date = values['date']
		operator = {'Before': 'smaller',
		            'On': 'is',
		            'Since':'larger_or_equal'}[values['date_when']]
		if values['date_action']=='All':
			filters.append({OP: 'any',
			                COND:[['timesubmit',   operator, date],
			                      ['timestart',    operator, date],
			                      ['timecomplete', operator, date]]})
		else:
			column = {'Submitted': 'timesubmit',
			          'Started': 'timestart',
			          'Completed': 'timecomplete'}
			column = column[values['date_action']]
			filters.append([column, operator, values['date']])

	if len(filters) == 1:
		return {}
	else:
		rendertype = values['rendertype']
		if rendertype == 'All':
			pass
		elif rendertype == 'Arnold':
			filters.append(['rendertype', 'startswith', 'render'])
		elif rendertype == 'Full Render':
			filters.extend([['rendertype', 'is_not', ['render_still', 'render_preview',
			                                          'render_prep', 'render_light']],
			                ['rendertype', 'startswith', ['render']]])
		elif rendertype == 'Preview Render':
			filters.append(['rendertype', 'is', 'render_preview'])
		elif rendertype == 'Stills':
			filters.append(['rendertype', 'is', 'render_still'])
		elif rendertype == 'Prep/Light':
			filters.append(['rendertype', 'is', ['render_prep', 'render_light']])
		elif rendertype=='Houdini':
			filters.append(['rendertype', 'is', ['houdini',
			                                     'houdini_cloth','hair_sim']])
		elif rendertype=='Nuke':
			filters.append(['rendertype', 'is', 'nuke'])
		elif rendertype=='Ass':
			filters.append(['rendertype', 'is', 'ass'])

	if qshot.debug.PRINTING.sb_getQubeFilters:
		import pprint
		print('='*100)
		pprint.pprint(conditions)
	return conditions

def qubeSetEnabledWidgets(self):
##	def clickedCompletedButton(*x):
##		what = qth.getComboValue(self.gui.w_date_what)
##		if what=='Completed':
##			self.gui.w_status_pending.setChecked(False)
##			self.gui.w_status_running.setChecked(False)
##			self.gui.w_status_failed.setChecked(False)
##			self.gui.w_status_all.setChecked(False)
##			self.gui.w_status_complete.setChecked(True)
##			self.onChanged()
##	self.gui.w_date_action.currentIndexChanged.connect(clickedCompletedButton)

	values = self.getGuiValues()
	#if self.gui.w_filter_by_status.isChecked():
	statusChecked = any([w.isChecked() for w in self.statusButtons()])
	dateWidgets = [self.gui[x] for x in ('w_date_action', 'w_date_when',
	                                     'w_date', 'num_days_checkBox')]
##	if statusChecked:
##		self.gui.w_enable_date_search.setEnabled(True)
##		self.gui.w_enable_date_search.clicked.emit(True)
##	else:
	self.gui.w_enable_date_search.setEnabled(statusChecked)
	[w.setEnabled(statusChecked) for w in dateWidgets]

	self.gui.num_days_spinBox.setEnabled(self.gui.num_days_checkBox.isChecked()
	                                     if statusChecked else False)
		#self.gui.w_enable_date_search.clicked.emit(False)
##		if ((f['status_pending'] or f['status_running'])\
##		    and not f['status_failed']
##		    and not f['status_complete']):
##			enableDateWidgets = False
##			else:
##				enableDateWidgets = True
##		else:
##			enableStatusWidget = True
##			enableDateWidgets = True
##	else:
##		enableStatusWidget = False
##		enableDateWidgets = False
##
##	for w in ('w_rendertype', 'w_status_pending', 'w_status_running',
##              'w_status_failed', 'w_status_complete'):
##		getattr(self.gui, w).setEnabled(enableStatusWidget)
##
##	self.gui.w_date_action.setEnabled(enableDateWidgets)
##	self.gui.label.setEnabled(enableDateWidgets)
##	self.gui.w_date.setEnabled(enableDateWidgets)

##	jobTypes = {
##	    "ass"
##	    "cache"
##	    "command"
##	    "comp"
##	    "denoise"
##	    "houdini"
##	    "movie"
##	    "render"
##	    "render_extra"
##	    "render_main"
##	    "render_preview"
##	    "render_still"
##	    "render_test"
##	    "rvio"
##	    "sim"
##	    "test"
##	    """s

def qubeSetNumDays(self):
	days = self.gui.num_days_spinBox.value()
	self.gui.w_date.setDate(dt.date.today()-dt.timedelta(days=days))
	self.onChanged()

def qubeSetToday(self):
	statusButtons = [self.gui['w_'+x] for x in ['status_blocked', 'status_complete',
	                        'status_failed', 'status_pending', 'status_running']]
	self.gui.w_date.setDate(dt.date.today())

	if not any([b.isChecked() for b in statusButtons]):
		[b.setChecked(True) for b in self.statusButtons()]

	self.gui.w_enable_date_search.setChecked(True)
	self.gui.w_enable_date_search.clicked.emit(True)
