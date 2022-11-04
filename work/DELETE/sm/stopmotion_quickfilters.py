"""
QuickFilters for stop motion projects. Currently removed from Qshot -
we'll see if we bring it back later.
To see how this works, check out Solan 3 in Qshot 2x
"""
__all__ = ['Box_SmQuickFilters', '_sidebar_setTaskStatus']
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
from qshot import loggers

# Various deprecated code from a few different modules
class SideBarGui(sidebar.SideBarGui):
	def _boxConfig2018(self):
		# removed 2016-09-04 SM_QUICKFILTERS
		if pageConf['stopMotion'] and _SM_QUICKFILTERS:
			import qshot.entities.shot.page.shot_sidebox_sm_quicksearch as quicksearch
			bx18['quickfilters'] = {'boxClass': quicksearch.Box_SmQuickFilters,
			                        'boxTitle': 'solan2_quickfilters'}

class SideBar(sidebar.SideBar):

	def _setupBoxSignals(self):
		super(SideBar, self)._setupBoxSignals()
		if c.sb_tasks in self.boxes and 'quickfilters' in self.boxes:
			self.boxes[c.sb_tasks].signal_box_changed_2015.connect(
			    lambda *x: self.boxes['quickfilters'].clearStatusFilters(blockSignals=True))

	# removed 2016-09-04 SM_QUICKFILTERS
	#	def _smQuickSearch_setTaskStatus(self, status, blockSignals=False):
	#		self._log.debug('')
	#		# 2016-09-04 moved quicksearch
	#		import qshot.entities.shot.page.shot_sidebox_sm_quicksearch as quicksearch
	#		quicksearch._sidebar_setTaskStatus(self, status, blockSignals)

	@qshot.catch_errors
	def applySidebarSettings(self): # not used by task_sidebar
		self._log.debug('')
		#super(SideBar, self).applySidebarSettings()
##        if 'quickfilters' in self.boxes:
##            quickf = self.boxes['quickfilters']
##            #status = quickf.get_saved_settings().get('status')
##            #if status:
##            """Set QuickFilters box, AND Task box if any relevant status buttons
##            were previously checked. Note that this should NOT fire a filters changed
##            event that will then call grid.load, as that is done no matter what by
##            EntityPage."""
##            quickf.applySettings()

	def getSidebarFilters(self, caller):
		# disabled StopMotion QuickFilters
		# Todo: Disable TaskBox while QuickFilters are active
		# ToDoDo: Have a hidden TaskBox that QuickFilters can use
		# ToDoDoDo: Don't depend on TaskBox at all
		# ToDoDoDoDo: Figure out why any' queries are so goddamn slow
		# ToDoDoDoDoDo: Do all of the above
		if linked_tasks and 'quickfilters' in self.boxes \
	       and self.boxes['quickfilters'].has_status_filters():
			# hacky - need to use 'any' operator if user has
			# selected shoot AND clean/comp buttons

			values = self.boxes['quickfilters'].status
			status_shoot = [x for x in values \
		                    if x in ('shoot_wtg','shoot_ip','shoot_fin')]
			if status_shoot and ('clean_ip' in values or 'comp_ip' in values)\
		       or sorted(values)==['clean_ip', 'comp_ip']:
				linked_tasks['operator'] = 'any'
			else:
				linked_tasks['operator'] = 'all'

class Box_SmQuickFilters(sidebar_box2.Box2):
	"""Filterbox for stop motion projects"""

	def __init__(self, *args, **kwargs):
		super(Box_SmQuickFilters, self).__init__(*args, **kwargs)
		self.date_filter = None
		self.status = []
		self.setToolTip('%s (Box2) - %s' % (self, __file__))

	def buildBox(self):
		super(Box_SmQuickFilters, self).buildBox()
		self.setMaximumWidth(230)
		vert = self.mainLayout

		labelLayout = self._build_labels()
		vert.addLayout(labelLayout)
		vert.addItem(QtGui.QSpacerItem(1, 5, QtGui.QSizePolicy.Minimum,
				                       QtGui.QSizePolicy.Fixed))

		firstRow = QtGui.QHBoxLayout()
		secondRow = QtGui.QHBoxLayout()
		vert.addLayout(firstRow)
		vert.addLayout(secondRow)

		def statusFilterButton(layout, label, what, icon):
			b = QuickFilterButton(self, what, label, icon)
			b.signal_clicked.connect(lambda *x: self._on_status_buttons_clicked())
			b.signal_toggle.connect(lambda wat: self._on_status_buttons_clicked(toggle=True, what=wat))
			layout.addWidget(b)
			return b

		self.status_buttons = {
			'shoot_wtg': statusFilterButton(firstRow, 'Not shot ', 'shoot_wtg',  qicons.gui.transparent.getQIcon()),
	        'shoot_ip':  statusFilterButton(firstRow, 'Shooting ', 'shoot_ip',   qicons.shotgun.ip.getQIcon()),
	        'shoot_fin': statusFilterButton(firstRow, 'Apr/Fin ',  'shoot_fin',  qicons.qshot.sg_task.getQIcon()),
	        'clean_ip':  statusFilterButton(secondRow, 'Clean ',   'clean_ip',   qicons.tasks.cleanup_12.getQIcon()),
	        'comp_ip':   statusFilterButton(secondRow, 'Comp ',    'comp_ip',    qicons.tasks.comp_12.getQIcon()),
	        'fin':       statusFilterButton(secondRow, 'Done ',    'fin',        qicons.shotgun.fin.getQIcon())
	    }

	def _build_labels(self):
		"""
		Week day and week filters. These are not in use on Solan3, but we only
		hide them in the gui, in case we want them back"""
		vertLayout = QtGui.QVBoxLayout()
		hoLayout1 = QtGui.QHBoxLayout()
		hoLayout1.setContentsMargins(0,0,0,0) # ltrb

		hoLayout2 = QtGui.QHBoxLayout()
		hoLayout2.setContentsMargins(0,0,0,0) # ltrb
		vertLayout.addLayout(hoLayout1)
		vertLayout.addLayout(hoLayout2)
		self.labels = {}
		import datetime as dt
		today = dt.datetime.now().strftime('%A').lower()

		for code, name in [('monday','Monday'),
				           ('tuesday','Tuesday'),
				           ('wednesday','Wed'),
				           ('thursday','Thursday'),
				           ('friday','Friday')]:
			label = LinkLabel(self, code, name, 45)
			label.hide()
			self.labels[code] = label
			hoLayout1.addWidget(label)
			label.linkActivated.connect(self.on_label_clicked)
			if code == 'friday':
				label.setAlignment(Qt.AlignRight)
			else:
				hoLayout1.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                                QtGui.QSizePolicy.Minimum))
			if code == today:
				label.setStyleSheet('font-weight: bold')
				label.today = True
			else:
				label.today = False

		for code, name in [('prev_week','Previous Week'),
		                   ('this_week','This Week'),
		                   ('next_week','Next Week')]:
			label = LinkLabel(self, code, name, 70)
			label.hide()
			self.labels[code] = label
			hoLayout2.addWidget(label)
			if code == 'this_week':
				label.setAlignment(Qt.AlignCenter)
			elif code == 'next_week':
				label.setAlignment(Qt.AlignRight)
			if code != 'next_week':
				hoLayout2.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                                QtGui.QSizePolicy.Minimum))
			label.linkActivated.connect(self.on_label_clicked)
			label.today = False

		return vertLayout

	def __button_labels_onClicked(self): pass

	def _on_status_buttons_clicked(self, blockSignals=False, toggle=False, what='', processEvents=True):
		self.clearDateFilters(blockSignals=True)
		if toggle:
			for k, butt in self.status_buttons.items():
				butt.blockSignals(True)
				butt.setChecked(k==what)
				butt.blockSignals(False)
			if processEvents:
				QtGui.QApplication.processEvents()
			self._on_status_buttons_clicked()
			return

		self.status = []
		for k in self.status_buttons.keys():
			if self.status_buttons[k].isChecked():
				self.status.append(k)
		self.signal_box_changed_2015.emit(self.status)

	def on_label_clicked(self, url):
		self.clearStatusFilters(blockSignals=True)
		if self.date_filter == url:
			# disable filter when user clicks same label second time
			url = None
		self.date_filter = url
		for code, label in self.labels.items():
			if code == url:
				label._currentColor = 'orange'
			else:
				label._currentColor = None
			label.setText()
		self.signal_box_changed_2015.emit(object)

	def __load_and_filters(): pass

	def hasFilters(self):
		return len(self.getBoxFilters('has_filters')) > 0 or len(self.status) > 0

	def has_status_filters(self):
		return any([b.isChecked() for b in self.status_buttons.values()])

	def getBoxFilters(self, caller='?'):
		filters = []
		if self.date_filter:
			import qshot.api.query_helpers as query_helpers
			date_condition = query_helpers.date_condition('sched_date', self.date_filter)
			filters.append(date_condition)
		if hasattr(self, 'unitCombo') and self.unitCombo.currentIndex():
			filters.append(['sched_unit', 'is', self.unitCombo.currentIndex()])
##		if self.status:
##			filters.append(['SOLAN_STATUS_HACK', 'is', self.status])
		return filters

	def getDateCondition(self, what):
		import datetime as dt
		from query_condition import get_days_in_week

		if what in ('monday','tuesday','wed','wednesday','thursday','friday','saturday','sunday'):
			monday = get_days_in_week()[0]
			days_in_week = {}
			for i in range(7):
				d = monday + dt.timedelta(i)
				days_in_week[d.strftime('%A').lower()] = d
				days_in_week[d.strftime('%a').lower()] = d
			condition = ['sched_date', 'is', days_in_week[what].strftime('%Y-%m-%d')]

		if what=='today':
			today = dt.datetime.now().strftime('%Y-%m-%d')
			condition = ['sched_date', 'is', today.strftime('%Y-%m-%d')]

		elif what=='tomorrow':
			tomorrow = dt.date.today() + dt.timedelta(days=1)
			condition = ['sched_date', 'is', tomorrow.strftime('%Y-%m-%d')]

		elif what in ('prev_week','previous_week', 'this_week', 'next_week'):
			if what in ('prev_week','previous_week'):
				days = get_days_in_week(offset=-1)
			elif what=='this_week':
				days = get_days_in_week()
			else:
				days = get_days_in_week(offset=1)

			condition = {'operator': 'all',
				         'conditions': [['sched_date', 'larger_or_equal', days[0].strftime('%Y-%m-%d')],
				                        ['sched_date', 'smaller_or_equal', days[1].strftime('%Y-%m-%d')]]}
		return condition

	def __clear_filters(self): pass

	def clear_selection(self, blockSignals=False):
		self.clearStatusFilters(True)
		self.clearDateFilters(True)
		if not blockSignals:
			self.onChanged()

	def clearStatusFilters(self, blockSignals=False):
		self.status = []
		for k, butt in self.status_buttons.items():
			butt.blockSignals(True)
			butt.setChecked(False)
			butt.blockSignals(False)
		if not blockSignals:
			self.onChanged()

	def clearDateFilters(self, blockSignals=False):
		self.date_filter = None
		for l in self.labels.values():
			l._currentColor = None
			l.setText()
		if not blockSignals:
			self.onChanged()

	def __settings(): pass

	#@qshot.catch_errors
	def saveBoxSettings(self, caller=''): # Box_SmQuickFilters
		values = {}
		if self.date_filter:
			values['date'] = self.date_filter
		if hasattr(self, 'unitCombo') and self.unitCombo.currentIndex():
			values['unit'] = self.unitCombo.currentIndex()
		if self.status:
			values['status'] = self.status
		return values

	def __boxSettings(self): # rename
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///solan_quickLinks', {})

	@qshot.catch_errors
	def applyBoxSettings(self): # Box_SmQuickFilters
		# This is called from sidebar after everything has been built, since we
		# need the taskfilters box to exist
		settings = self.boxSettings()
		statuses = settings.get('status', [])
		for status in statuses:
			for k, butt in self.status_buttons.items():
				butt.blockSignals(True)
				butt.setChecked(k in statuses)
				butt.blockSignals(False)
			#self._on_status_buttons_clicked() # you fuckmonkey
		#settings['date']
		if 'date' in settings:
			self.labels[settings['date']].setActive(True)
			self.date_filter = settings['date']

def get_sm_quickFilters(self, filters):
	today = dt.datetime.now().strftime('%A').lower()
	quick_conditions = self.boxes['quickfilters'].get_filters('SideBar.get_filters')
	#if quick_conditions:
	#	filters['conditions']['conditions'].extend(quick_conditions)

	# filthy hacking to make sure seqlist lights up in pretty blue if this
	# is still initial load and something has been selected
	if filters.get('sequences'):
		self.accordions['seqlist'].setShowClearButton(True, repaint=True)

	# even filthier hacking to include shots that are still shooting but not on date in question
	if quick_conditions and quick_conditions[0][2] in (today, 'this_week'):
		linked = {'conditions': [{'conditions': [['status', 'is', ['ip','rev']],
		                                         ['step', 'is', 'shoot'],
		                                         ['link_type', 'is', 'Shot']],
		                          'operator': 'and'}],
		          'operator': 'all',
		          'operator_above_hackyschmack': 'fuck yeah'}
	else:
		linked = None

	return quick_conditions, linked

def _sidebar_setTaskStatus(self, status, blockSignals):
	"""
	Example
	::

	  {'clause_operator': 'is',
	   'group_operator': 'all',
	   'clauses': [{'enabled': True, 'operator': 'is', 'status': ['fin', 'omt'],        'step': 'shoot',     'user': None},
				   {'enabled': True, 'operator': 'is', 'status': ['apr', 'fin', 'omt'], 'step': 'comp',      'user': None},
				   {'enabled': True, 'operator': 'is', 'status': ['apr', 'fin', 'omt'], 'step': 'cleanup',   'user': None},
				   {'enabled': True, 'operator': 'is', 'status': [],                    'step': 'editorial', 'user': None},
				   {'enabled': True, 'operator': 'is', 'status': [],                    'step': 'vfx',       'user': None},
				   {'enabled': True, 'operator': 'is', 'status': [],                    'step': 'xsheet',    'user': None}]}
	"""
	self._log.nag('')
	clauses = dict((step,
	                {'operator': 'is', 'status': [], 'step': step, 'user': None})
	               for step in ('xsheet','shoot','editorial','cleanup','vfx','comp'))

	status = self.boxes['quickfilters'].status
	self.boxes['tasks'].clearSelection(blockSignals=True)
##		if not blockSignals: # why the hell would we do that?
	shoot_values, clean_values, comp_values = [],[],[]
	if 'shoot_wtg' in status:
		shoot_values.extend(['wtg','rdy'])
	if 'shoot_ip' in status:
		shoot_values.extend(['ip','hld'])
	if 'shoot_fin' in status:
		shoot_values.extend(['apr','fin'])
	if 'clean_ip' in status:
		clean_values = ['ip','rdy',]
	if 'comp_ip' in status:
		comp_values = ['ip']
	if 'fin' in status:
		shoot_values.extend(['omt','fin'])
		clean_values.extend(['apr','omt','fin'])
		comp_values.extend(['apr','omt','fin'])

	clauses = dict((step,
	                {'operator': 'is', 'status': [], 'step': step, 'user': None})
	               for step in ('xsheet','shoot','editorial','cleanup','vfx','comp'))
	clauses['shoot']['status'] = shoot_values
	clauses['cleanup']['status'] = clean_values
	clauses['comp']['status'] = comp_values

	settings =  {'clause_operator': 'is',
	             'group_operator': 'all',
	             'clauses': clauses.values()}
	self.boxes['tasks'].content.applySettings(settings)
	self._emit_filters_changed('_change_task_status')

##		for step, values in [('shoot',shoot_values),
##	                         ('cleanup',clean_values),  ('comp',comp_values)]:
##			if values:
##				self.boxes['tasks'].set_values(step, None, values)
##		self._emit_filters_changed('_change_task_status')

# from shot_sidebar:

##		#self.boxes['tasks'].set_values('shoot', None, status)
##		status = self.boxes['quickfilters'].status
##		self.boxes['tasks'].clear_selection(blockSignals=True)
##		if not blockSignals: # why the hell would we don that?
##			shoot_values, clean_values, comp_values = [],[],[]
##			if 'shoot_wtg' in status:
##				shoot_values.extend(['wtg','rdy'])
##			if 'shoot_ip' in status:
##				shoot_values.extend(['ip','hld'])
##			if 'shoot_fin' in status:
##				shoot_values.extend(['apr','fin'])
##
##			if 'clean_ip' in status:
##				clean_values = ['ip','rdy',]
##			if 'comp_ip' in status:
##				comp_values = ['ip']
##
##			if 'fin' in status:
##				shoot_values.extend(['omt','fin'])
##				clean_values.extend(['apr','omt','fin'])
##				comp_values.extend(['apr','omt','fin'])
##
##			for step, values in [('shoot',shoot_values),
##			                     ('cleanup',clean_values),  ('comp',comp_values)]:
##				if values:
##					self.boxes['tasks'].set_values(step, None, values)
##			self._emit_filters_changed('_change_task_status')


class LinkLabel(QtGui.QLabel):
	linkColor = 'rgb(200,200,200)'
	def __init__(self, parent, url, text, width):
		super(LinkLabel, self).__init__(parent)
		self._selected = False
		#self.setAttribute(Qt.WA_Hover)
		self.setMouseTracking(True)
		#self.linkActivated.connect(self.magickLINKSclickeddd)
		self._url = url
		self._text = text
		self._currentColor = None
		self.setText()
		self.setMaximumWidth(width)
		#self.setFlat(True)

	def setText(self, color=None):
		if self._url == 'clear':
			color = 'yellow'
		elif self._currentColor:
			color = self._currentColor
		else:
			color = color or self.linkColor
		#decoration = ('decoration:none','')[color=='lightBlue']
		super(LinkLabel, self).setText('<a href="%s" style="color:%s;">%s</a>' \
		                               % (self._url,color,self._text))# background-color:blue

	def mousePressEvent(self,event):
		super(LinkLabel, self).mousePressEvent(event)
		self._currentColor = 'orange'
		self.setText()

	def enterEvent(self,event):
		super(LinkLabel, self).enterEvent(event)
		self.setText('lightBlue')

	def leaveEvent(self,event):
		super(LinkLabel, self).enterEvent(event)
		self.setText()

	def setActive(self, state):
		self._currentColor = 'orange'
		self.setText()


class QuickFilterButton(QtGui.QPushButton):
	signal_clicked = QtCore.Signal()
	signal_toggle = QtCore.Signal(str)

	def __init__(self, parent, what, label, icon):
		super(QuickFilterButton, self).__init__(parent)
		self.what = what
		self.setStyleSheet("""QPushButton {
				                    padding-top: 4px;
				                    padding-bottom: 4px;
				                    padding-left: 5px;
				                    /*padding-right: 1px;*/
				                    background: rgb(85,85,85);
				                    color: #FFF;
				                    border: solid 1px #20538D;
				                    border-radius: 4px;
				                 }
				                QPushButton::hover {
				                    background: rgb(99,99,99);
				                 }
				                QPushButton::checked {
				                    background: green;
				                    color: white;
				                 }""")
		self.setIcon(icon)
		self.setCheckable(True)
		self.setText(label)
		self.clicked.connect(self.onClicked)
		self.setFocusPolicy(Qt.NoFocus)

	def onClicked(self, *x):
		if QtGui.QApplication.keyboardModifiers() == Qt.ShiftModifier:
			self.signal_clicked.emit()
		else:
			self.signal_toggle.emit(self.what)

