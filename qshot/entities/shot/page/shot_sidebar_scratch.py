"""
Various methods that are being actively developed, where we want to
reload the code each time the method is called.

Some of these should have been moved back into the maijn code long time ago,
but we're keeping them here to preserver compatibility with QShot 2 for the
time being.
"""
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
	if not self.gui.w_rendertype.isVisible():
		values['rendertype'] = ''

	return values

##class SimpleFilter(list):
##	def __init__(self, column, operator, value):
##		super(SimpleFilter, self).__init__([column, operator, value])
##	def __repr__(self):
##		return 'FLT'+str([self[0],self[1],self[2]])
##if __name__=='__main__':
##	assert isinstance(SimpleFilter(1,2,3), list)
##	#assert isinstance(SimpleFilter(1,2,3), tuple)
##	assert isinstance(SimpleFilter(1,2,3), SimpleFilter)


def getQubeFilters(project_id, values):
	statuses = []
	filters = [['project_id', 'is', project_id]]
	OP, COND = 'operator', 'conditions'
	FLT = list
	conditions = {
	    OP: 'all',
	    COND: filters,
	    'this_gonna_be_changed_in_qshot3':'qube',
	    'custom_search':True}

	if values['status_blocked']:
		statuses.append('blocked')
	if values['status_pending']:
		statuses.append('pending')
	if values['status_running']:
		statuses.append('running')
	if values['status_failed']:
		statuses.append('failed')
	if values['status_complete']:
		statuses.append('complete')

	# TODO @3404a: API query builder fails if FIRST entry in a condition is another
	# condition, and the subsequent entries are simple filters. It works when
	# putting a simple filter before the condition (as we do above with project_id).
##	if 'completed' in statuses:#==['complete']:
##		# pil of bugs here: Test soon
####		cond = {OP: 'any',
####	            COND:[{OP: 'all',
####	                   COND: [FLT(['status', 'is', 'completed']),
####		                      # ('status_override', 'is_not', 'ignored') is probably redundant,
####		                      # but should to do some testing with this query
####	                          FLT(['status_override', 'is_not', 'ignored'])]},
####		              #FLT(['status_override', 'is', 'complete'])
####		              ]}
##
##		other_statuses = [x for x in statuses if x!='completed']
##		cond = {OP: 'any',
##	            COND:[
##		            FLT(['status', 'is', ['completed']+other_statuses]),
##		            FLT(['status_override', 'is', 'completed'])
##		        ]
##		    }
##
##		filters.append(cond)
##		filters.append(FLT(['status_override', 'is_not', 'ignored']))
##	elif statuses:
	# kutoppen: q012.0_s003.0 - main v001 (ass, raymond) 192923
	if statuses:
##		statusclauses = []
##		for stat in statuses:
##			statusclauses.extend([
##			    {'conditions': [['status', 'is', stat],
##			                    ['status_override','is','']],
##			     'operator': 'all'},
##			    {'conditions': [['status_override','is',stat]],
##			                      'operator': 'any'}])
####			statusclauses.append({'conditions': [['status_override','is',stat]],
####			                      'operator': 'any'})
####			statusclauses.append([['status_override','is',stat]])
##
##		filters.append({'conditions': statusclauses,
##		                 'operator': 'any'})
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
		if qshot.debug.PRINTING.sb_getQubeFilters:
			print '='*100
			pprint.pprint(filters)
			print '.'*100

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

	if len(filters) > 1:
		if values['rendertype'] == 'Render (all)':
			filters.append(FLT(['rendertype', 'is', ['render',
			                                        'render_extra',
			                                        'render_main',
			                                        'render_preview',
			                                        'render_still',
			                                        'render_test']]))
		elif values['rendertype'] == 'Render (main)':
			filters.append(['rendertype', 'is', 'render_main'])

		elif values['rendertype'] == 'Preview':
			filters.append(['rendertype', 'is', ['render_preview', 'render_still']])

		elif values['rendertype'] == 'Render (extra layers)':
			filters.append(['rendertype', 'is', 'render_extra'])

		elif values['rendertype'] == 'Render Main/Extra':
			filters.append(['rendertype', 'is', ['render_main', 'render_preview']])

		elif values['rendertype'] == 'Stills':
			filters.append(['rendertype', 'is', 'render_still'])

		elif values['rendertype']  in ('Nuke', 'Comp'):
			filters.append(['rendertype', 'is', 'comp'])

		elif values['rendertype'] in ('Ass','Houdini','Comp'):
			filters.append(['rendertype', 'is', values['rendertype'].lower()])

		elif values['rendertype'] != '':
			raise ArithmeticError(values['rendertype'])

		return conditions
	return {}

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
##	    """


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