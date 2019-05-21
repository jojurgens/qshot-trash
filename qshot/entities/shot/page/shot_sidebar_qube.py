import datetime as dt

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot import loggers2 as loggers, icons2 as qicons
from qshot.gui.sidebar import sidebar_box2 as sidebar_box2
from qshot.entities.shot.page import shot_sidebar_scratch as scratch
import qshot.entities.render.page as renderpage

_LOGNAME = loggers.getLogName(__file__)

class Box_Qube(sidebar_box2.Box2):
	def __init__(self, parent, *args, **kwargs):
		self._settings_name = parent.config_page['projectname']+'/Shot/Box_Qube'
		self._projectname = parent.config_page['projectname']
		self._previousFilters =  []
		self._renderTypes = None
		super(Box_Qube, self).__init__(parent, *args, **kwargs)

	def buildBox(self):
		self._log.debug('')
		super(Box_Qube, self).buildBox()
		import qshot.ui.sidebar_shot_qube_ui as ui # avoid circular import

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
				elif isinstance(widget, QubeStatusButton):
					widget.checkStateChanged.connect(self.onChanged)
				elif isinstance(widget, QtGui.QSpinBox):
					widget.valueChanged.connect(self.onChanged)
				else:
					widget.clicked.connect(self.onChanged)
				##gui.w_textsearch.enterKeyPressed.connect(lambda *x: self.onChanged())

		gui.w_date.setDate(dt.date.today()-dt.timedelta(days=2))

		#gui.w_date_what.setEnabled(False)
		gui.w_status_blocked.setIcon(qicons.balls.yellow.QIcon)
		gui.w_status_pending.setIcon(qicons.balls.white.QIcon)
		gui.w_status_running.setIcon(qicons.balls.green.QIcon)
		gui.w_status_failed.setIcon(qicons.balls.red.QIcon)
		gui.w_status_complete.setIcon(qicons.balls.blue.QIcon)

		gui.b_today.clicked.connect(self.setToday)
		gui.num_days_checkBox.clicked.connect(self.setNumDays)
		gui.num_days_spinBox.valueChanged.connect(self.setNumDays)

		for b in self.statusButtons():
			b.toggleAll.connect(lambda x: self.toggleAllStatusButtons(x))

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
		self.gui.w_rendertype.clear()
		for item in renderpage.BASIC_RENDERTYPE_FILTERS:
			self.gui.w_rendertype.addItem(item['code'])
		self.gui.w_rendertype.hide()
		# ----------------------------------------------------------------------
		# disgusting mess:
		self.gui.w_rendertype.clear()
		items = renderpage.BASIC_RENDERTYPE_FILTERS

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

	def getGuiValues(self):
		return scratch.getQubeGuiValues(self)

	def onChanged(self, *x):
		filters = self.getBoxFilters()
		self._previousFilters =  []
		self.setEnabledWidgets()
		if filters != self._previousFilters:
			self.signal_box_changed_2015.emit('')
			self._previousFilters = filters

	def getBoxFilters(self, caller='?'):
		values = self.getGuiValues()
		return scratch.getQubeFilters(self, values)

	def hasFilters(self):
		return self.getBoxFilters('has_filters') != {}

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

		self.setEnabledWidgets()

	@qshot.catch_errors
	def setEnabledWidgets(self):
		scratch.qubeSetEnabledWidgets(self)

	def setToday(self):
		scratch.qubeSetToday(self)

	def setNumDays(self, *x):
		scratch.qubeSetNumDays(self)

	def statusButtons(self):
		return [self.gui['w_'+x] for x in ['status_blocked', 'status_complete',
		                    'status_failed', 'status_pending', 'status_running']]

	def toggleAllStatusButtons(self, checked, blockSignals=False):
		print 'toggleAllStatusButtons', checked
		for b in self.statusButtons():
			b.setChecked(checked)
		if not blockSignals:
			self.onChanged()

	def clearSelection(self, blockSignals=False):
		self.toggleAllStatusButtons(False, blockSignals)


class QubeStatusButton(QtGui.QPushButton):
	checkStateChanged = QtCore.Signal()
	toggleAll  = QtCore.Signal(bool)

	def __init__(self, parent):
		super(QubeStatusButton, self).__init__(parent)
		self.clicked.connect(self.handleClick)

	def handleClick(self):
		#super(QubeStatusButton, self).mouseDoubleClickEvent(event)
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
	widget = Box_Qube(parent)
	parent.show()
	parent.resize(250, 180)
	from qshot.qt.darkscheme import applyScheme
	applyScheme(parent)
	qapp.exec_()