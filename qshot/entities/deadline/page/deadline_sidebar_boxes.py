import datetime as dt

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot import loggers as loggers, icons2 as qicons
from qshot.gui.sidebar import sidebar_box2 as sidebar_box2

class StatusBox(sidebar_box2.Box2):
	def __init__(self, parent, *args, **kwargs):
		self._settings_name = parent.config_page['projectname']+'/Shot/StatusBox'
		self._projectname = parent.config_page['projectname']
		self._previousFilters =  []
		self._renderTypes = None
		super(StatusBox, self).__init__(parent, *args, **kwargs)

	def buildBox(self):
		from qshot.entities.deadline.page.ui import shot_sidebar_deadline_ui as ui
		self._log.debug('')
		super(StatusBox, self).buildBox()

		self.mainWidget = QtGui.QWidget()
		self.mainLayout.addWidget(self.mainWidget)
		gui = self.gui = ui.Ui_Form()
		gui.setupUi(self.mainWidget)

		for name, widget in gui.__dict__.items():
			if name.startswith('w_'):
				if isinstance(widget, QtGui.QComboBox):
					widget.currentIndexChanged.connect(self.onChanged)
				elif isinstance(widget, QtGui.QDateEdit):
					widget.dateChanged.connect(self.onChanged)
				elif isinstance(widget, DeadlineStatusButton):
					widget.checkStateChanged.connect(self.onChanged)
				elif isinstance(widget, QtGui.QSpinBox):
					widget.valueChanged.connect(self.onChanged)
				else:
					widget.clicked.connect(self.onChanged)
				##gui.w_textsearch.enterKeyPressed.connect(lambda *x: self.onChanged())

		gui.w_date.setDate(dt.date.today()-dt.timedelta(days=2))

		gui.w_status_pending.setIcon(qicons.balls.brown.QIcon)
		gui.w_status_queued.setIcon(qicons.balls.white.QIcon)
		gui.w_status_running.setIcon(qicons.balls.green.QIcon)
		gui.w_status_failed.setIcon(qicons.balls.red.QIcon)
		gui.w_status_complete.setIcon(qicons.balls.blue.QIcon)

		gui.stepDownButton.clicked.connect(lambda *x: self.stepDate('down'))
		gui.stepDownButton.clicked.connect(lambda *x: self.stepDate('up'))

##		gui.b_today.clicked.connect(self.setToday)
##		gui.num_days_checkBox.clicked.connect(self.setNumDays)
##		gui.num_days_spinBox.valueChanged.connect(self.setNumDays)

		for b in self.statusButtons():
			b.toggleAll.connect(lambda x: self.toggleAllStatusButtons(x))
		"""
		# Only shotpage has rendertype combo
		if self.config_page['page_type']=='Shot':
			[w.hide() for w in (gui.w_limit, gui.w_enable_limit, gui.limitLabel, gui.limitLine)]
			self.fillRenderTypeCombo()
		else:
			gui.w_enable_date_search.setChecked(False)
			gui.rendertype_label.hide()
			gui.w_rendertype.hide()
			gui.line.hide()

	def fillRenderTypeCombo(self, refresh=False):
		from . import BASIC_RENDERTYPE_FILTERS
		self.gui.w_rendertype.clear()
		for item in BASIC_RENDERTYPE_FILTERS:
			self.gui.w_rendertype.addItem(item['code'])
		self.gui.w_rendertype.hide()
		# ----------------------------------------------------------------------
		# disgusting mess:
		self.gui.w_rendertype.clear()
		items = BASIC_RENDERTYPE_FILTERS

		items2 = []
		for it in items:
			it = it.copy()
			it['name'] = it['code']
			items2.append(it)

		# Hackety hop
		gui = self.gui
		gui.w_rendertype_old = gui.w_rendertype
		#gui.w_rendertype_old.hide().hide()
		# hackadoodle
		import qshot.gui.widgets.statusCombo as statusCombo
		combo = QtGui.QComboBox(self)
		combo.setObjectName(self.objectName()+'/RenderTypeCombo')
		combo.currentIndexChanged.connect(self.onChanged)
		for it in items2:
			combo.addItem(it['code'])
		gui.w_rendertype = combo
		gui.horizontalLayout_2.insertWidget(3, combo)
	"""
		self.populateCombos()

	def populateCombos(self):
		from qshot.lib.qdead.api import mongo_connect
		con = mongo_connect()
		def distinct(column):
			x = con.Jobs.distinct(column,
								  {'Props.Ex0': self.config_page.projectname})
			return sorted(x)

		self.gui.w_user.addItem('')
		for usr in distinct('Props.User'):
			self.gui.w_user.addItem(usr)

		self.gui.w_group.addItem('')
		for grp in distinct('Props.Grp'):
			self.gui.w_group.addItem(grp)

		self.gui.w_layer.addItem('')
		for grp in distinct('Props.Ex5'):
			self.gui.w_layer.addItem(grp)

	def getGuiValues(self):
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
		return values

	def getBoxFilters(self, caller='?'):
		return self.getGuiValues()

	def onChanged(self, *x):
		filters = self.getBoxFilters()
		self._previousFilters =  []
		if filters != self._previousFilters:
			self.signal_box_changed_2015.emit('')
			self._previousFilters = filters

	def hasFilters(self):
		return self.getBoxFilters('hasFilters') != {}

	def _getSettingsData(self):
		data = self.getGuiValues()
		data['version'] = '2019-05'
		return data

	def appPrefs_boxApplyState(self, blockSignals=True):
		prefs = self._appPrefsPassToBox
		if not prefs.pop('_version', None) == '2019-05':
			return {'version': '2019-05'}

		##self.gui.w_filter_by_status.setChecked(prefs.get('_filter_by_status',False))
		for k in ('rendertype', 'date_action', 'date_what', 'date_when'):
			if prefs.get(k):
				widget = getattr(self.gui, 'w_'+k)
				qth.setComboValue(widget, prefs[k], blockSignals=True)

		for k in ('status_blocked', 'status_pending', 'status_running',
		          'status_failed', 'status_complete',  'enable_date_search'):
				widget = getattr(self.gui, 'w_'+k)
				qth.setValue2(widget, prefs.get(k, False))

		if prefs.get('date'):
			qth.setValue2(self.gui.w_date, prefs['date'])

	def switchDate(self, direction):
		date = self.gui.w_date.date().toPyDate()
		if direction=='up':
			newDate = date + dt.timedelta(days=1)
		else:
			newDate = date - dt.timedelta(days=1)
		self.gui.w_date.setDate(newDate)

	def setToday(self):
		self.gui.w_date.setDate(dt.date.today())
		self.gui.w_enable_date_search.setChecked(True)
		self.gui.w_enable_date_search.clicked.emit(True)

	def setNumDays(self, *x):
		days = self.gui.num_days_spinBox.value()
		self.gui.w_date.setDate(dt.date.today()-dt.timedelta(days=days))
		self.onChanged()

	def statusButtons(self):
		return [self.gui['w_'+x]
				for x in ['status_queued', 'status_complete', 'status_failed',
						  'status_pending', 'status_running']]

	def toggleAllStatusButtons(self, checked, blockSignals=False):
		for b in self.statusButtons():
			b.setChecked(checked)
		if not blockSignals:
			self.onChanged()

	def clearSelection(self, blockSignals=False):
		self.toggleAllStatusButtons(False, blockSignals)



class DeadlineStatusButton(QtGui.QPushButton):
	checkStateChanged = QtCore.Signal()
	toggleAll  = QtCore.Signal(bool)

	def __init__(self, parent):
		super(DeadlineStatusButton, self).__init__(parent)
		self.clicked.connect(self.handleClick)

	def handleClick(self):
		#super(DeadlineStatusButton, self).mouseDoubleClickEvent(event)
		#print 'emit shit'
		##self.doubleClicked.emit()
		checked = self.isChecked()
		modifiers = QtGui.QApplication.keyboardModifiers()
		if modifiers in (Qt.ShiftModifier, Qt.ControlModifier,
		                 Qt.ControlModifier | Qt.ShiftModifier):
			self.toggleAll.emit(checked)
		else:
			self.checkStateChanged.emit()


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	parent = QtGui.QWidget()
	parent.config_page = {'projectname':'kutoppen',
	                      'project': {'id':999}}
	widget = StatusBox(parent)
	parent.show()
	parent.resize(250, 180)
	from qshot.qt.darkscheme import applyScheme
	applyScheme(parent)
	qapp.exec_()