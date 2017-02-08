__all__ = ['Box_SmQuickFilters', '_sidebar_setTaskStatus']
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.gui.pages.sidebar_box2 as sidebar_box2

class Box_SmQuickFilters(sidebar_box2.Box):
##	signal_change_task_status = QtCore.Signal(list, bool)

	def __init__(self, *args, **kwargs):
		super(Box_SmQuickFilters, self).__init__(*args, **kwargs)
		self.date_filter = None
		self.status = []
		self._WIDGETNAMEX = 'solan_quickfilters'
		self.DICT = self.__dict__


	def build(self):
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
		self.clearDateFilters()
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


		if not blockSignals:
			self.onChanged()


	def on_label_clicked(self, url):
		self.clearStatusFilters()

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


	def get_filters(self, caller='?'):
		filters = []
		if self.date_filter:
			filters.append(['SOLAN_QUCKLINK_HACK', 'is', self.date_filter])
##		if self.status:
##			filters.append(['SOLAN_STATUS_HACK', 'is', self.status])
		return filters


	def has_filters(self):
		return len(self.get_filters('has_filters')) > 0 or len(self.status) > 0

	def has_status_filters(self):
		return any([b.isChecked() for b in self.status_buttons.values()])


	def clear_selection(self, blockSignals=False, clearDateFilters=True):
		self.clearStatusFilters()
		self.clearDateFilters()
		if not blockSignals:
			self.onChanged()

	def clearStatusFilters(self, blockSignals=True):
		self.status = []
		for k, butt in self.status_buttons.items():
			butt.blockSignals(True)
			butt.setChecked(False)
			butt.blockSignals(False)
		if not blockSignals:
			self.onChanged()

	def clearDateFilters(self, blockSignals=True):
		self.date_filter = None
		for l in self.labels.values():
			l._currentColor = None
			l.setText()

		if not blockSignals:
			self.onChanged()


	@qshot.catch_errors
	def save_settings(self):
		values = {}
		if self.date_filter:
			values['date'] = self.date_filter
		if self.status:
			values['status'] = self.status

		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///solan_quickLinks', values)

	def get_saved_settings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///solan_quickLinks', {})


	@qshot.catch_errors
	def apply_settings(self):
		# This is called from sidebar after everything has been built, since we
		# need the taskfilters box to exist
		settings = self.get_saved_settings()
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


def _sidebar_get_quickfilters(sidebar, linked_tasks):
	# hacky business - need to use 'any' operator if user has
	# selected shoot AND clean/comp buttons
	# Todo: Disable TaskBox while QuickFilters are active
	# ToDoDo: Have a hidden TaskBox that QuickFilters can use
	# ToDoDoDo: Don't depend on TaskBox at all
	# ToDoDoDoDo: Why 'any' queries so goddamn slow
	values = sidebar.boxes['quickfilters'].status
	status_shoot = [x for x in values \
                            if x in ('shoot_wtg','shoot_ip','shoot_fin')]
	if status_shoot and ('clean_ip' in values or 'comp_ip' in values)\
               or sorted(values)==['clean_ip', 'comp_ip']:
		linked_tasks['operator'] = 'any'
	else:
		linked_tasks['operator'] = 'all'


def _sidebar_setTaskStatus(sidebar, status, blockSignals):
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
	clauses = dict((step,
	                {'operator': 'is', 'status': [], 'step': step, 'user': None})
	               for step in ('xsheet','shoot','editorial','cleanup','vfx','comp'))

	status = sidebar.boxes['quickfilters'].status
	sidebar.boxes['tasks'].clear_selection(blockSignals=True)
##	if not blockSignals: # why the hell would we do that?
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
	sidebar.boxes['tasks'].content.applySettings(settings)
	sidebar._emit_filters_changed('_change_task_status')

##		for step, values in [('shoot',shoot_values),
##	                         ('cleanup',clean_values),  ('comp',comp_values)]:
##			if values:
##				sidebar.boxes['tasks'].set_values(step, None, values)
##		sidebar._emit_filters_changed('_change_task_status')

# from shot_sidebar:

##		#sidebar.boxes['tasks'].set_values('shoot', None, status)
##		status = sidebar.boxes['quickfilters'].status
##		sidebar.boxes['tasks'].clear_selection(blockSignals=True)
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
##					sidebar.boxes['tasks'].set_values(step, None, values)
##			sidebar._emit_filters_changed('_change_task_status')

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


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = Box_SmQuickFilters()
	widget.show()
	app.exec_()