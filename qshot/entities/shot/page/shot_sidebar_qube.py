import datetime as dt

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot import loggers as loggers, icons2 as qicons
from qshot.gui.sidebar import sidebar_box2 as sidebar_box2
from qshot.entities.shot.page import shot_sidebar_scratch as scratch

_LOGNAME = loggers.get_logname(__file__)

class Box_Qube(sidebar_box2.Box2):
	__debug = loggers.register_logger(_LOGNAME+'.Box_Qube').debug

	def __init__(self, parent, *args, **kwargs):
		self._settings_name = parent.config_page['projectname']+'/Shot/Box_Qube'
		self._projectname = parent.config_page['projectname']
		self._previousFilters =  []
		super(Box_Qube, self).__init__(parent, *args, **kwargs)

	def buildBox(self):
		self.__debug('')
		super(Box_Qube, self).buildBox()
		import qshot.ui.sidebar_shot_qube_ui as ui

		Frame = QtGui.QWidget()
		self.mainLayout.addWidget(Frame)
		gui = self.gui = ui.Ui_Form()
		gui.setupUi(Frame)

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

		# A couple of differences between boxes in Render and Shot page
		if self.config_page['page_type']=='Shot':
			[w.hide() for w in (gui.w_limit, gui.w_enable_limit, gui.limitLabel, gui.limitLine)]
		else:
			gui.w_enable_date_search.setChecked(False)
			gui.rendertype_label.hide()
			gui.w_rendertype.hide()
			gui.line.hide()

	def getGuiValues(self):
		##if 'qshot-dev' in __file__:
		##	reload(scratch)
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
		return scratch.getQubeFilters(self.config_page['project']['id'], values)

	def has_filters(self):
		return self.getBoxFilters('has_filters') != {}

	@qshot.catch_errors
	def save_settings(self):
		data = self.getGuiValues()
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._settings_name, data)
		return qsettings, data

	@qshot.catch_errors
	def apply_settings(self, blockSignals=True):
		return
		import qshot.qt.qthelpers as qth
		settings = QtCore.QSettings(*qshot.__id__)\
            .value('widgets///'+self._settings_name, {})

##		self.gui.w_filter_by_status.setChecked(settings.get('_filter_by_status',False))
		if settings.get('rendertype'):
			qth.setComboValue(self.gui.w_rendertype, settings['rendertype'], True)
		self.gui.w_status_pending.setChecked(settings.get('status_pending',False))
		self.gui.w_status_running.setChecked(settings.get('status_running',False))
		self.gui.w_status_failed.setChecked(settings.get('status_failed',False))
		self.gui.w_status_complete.setChecked(settings.get('status_complete',False))
		if settings.get('filter_by_date_what'):
			qth.setComboValue(self.gui.w_date_what, settings['filter_by_date_what'], True)
		if settings.get('from_date'):
			qth.setValue(self.gui.w_date, settings['from_date'], True)

		self.setEnabledWidgets()

	@qshot.catch_errors
	def setEnabledWidgets(self):
		if 'qshot-dev' in __file__:
			reload(scratch)
		scratch.qubeSetEnabledWidgets(self)

	def setToday(self):
		##if 'qshot-dev' in __file__:
		##	reload(scratch)
		scratch.qubeSetToday(self)

	def setNumDays(self, *x):
		##if 'qshot-dev' in __file__:
		##	reload(scratch)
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

	def clear_selection(self, blockSignals=False):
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