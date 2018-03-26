import datetime as dt

import qshot
from qshot.qt import QtGui, qthelpers as qth, QtCore
from qshot import loggers as loggers, icons2 as qicons
from qshot.gui.pages import sidebar_box2 as sidebar_box2
from qshot.entities.shot.page import shot_sidebar_scratch as scratch

_LOGNAME = loggers.get_logname(__file__)

class Box_Qube(sidebar_box2.Box):
	__debug = loggers.register_logger(_LOGNAME+'.Box_Qube').debug

	def __init__(self, parent, *args, **kwargs):
		self._settings_name = parent.config_page['projectname']+'/Shot/Box_Qube'
		self._projectname = parent.config_page['projectname']
		self._previousFilters =  []
		super(Box_Qube, self).__init__(parent, *args, **kwargs)

	def build(self):
		self.__debug('')
		super(Box_Qube, self).build()
		import qshot.ui.sidebar_shot_qube_ui as ui

		Frame = QtGui.QWidget()
		self.mainLayout.addWidget(Frame)
		self.gui = ui.Ui_Form()
		self.gui.setupUi(Frame)

		for w in ('w_status_complete',
                  'w_status_failed',
                  'w_status_pending',
                  'w_status_running',
		          'w_rendertype',
		          'w_date_when',
                  'w_date'):
			w = self.gui.__dict__[w]
			if isinstance(w, QtGui.QComboBox):
				w.currentIndexChanged.connect(self.onChanged)
			elif isinstance(w, QtGui.QDateEdit):
				w.dateChanged.connect(self.onChanged)
			else:
				w.clicked.connect(self.onChanged)
			##self.gui.w_textsearch.enterKeyPressed.connect(lambda *x: self.onChanged())

		self.gui.w_date.setDate(dt.date.today()-dt.timedelta(days=7))

		def clickedCompletedButton(*x):
			what = qth.getComboValue(self.gui.w_date_what)
			if what=='Completed':
				self.gui.w_status_pending.setChecked(False)
				self.gui.w_status_running.setChecked(False)
				self.gui.w_status_failed.setChecked(False)
				self.gui.w_status_all.setChecked(False)
				self.gui.w_status_complete.setChecked(True)
				self.onChanged()
		self.gui.w_date_action.currentIndexChanged.connect(clickedCompletedButton)

		#self.gui.w_date_what.setEnabled(False)
		self.gui.w_status_pending.setIcon(qicons.balls.white.QIcon)
		self.gui.w_status_running.setIcon(qicons.balls.green.QIcon)
		self.gui.w_status_failed.setIcon(qicons.balls.red.QIcon)
		self.gui.w_status_complete.setIcon(qicons.balls.blue.QIcon)
##		self.gui.label.setEnabled(False)
##		self.gui.w_date.setEnabled(False)
	##def onChangeTimePeriod(self):
	##	period = qth.getValue(self.gui.w_filter_by_date_select_period)
	##	#self.gui.w_date.setEnabled(period=='Since')
	##	today = dt.date.today()
	##	if period=='Today':
	##		self.gui.w_date.setDate(today)
	##	elif period=='Yesterday+Today':
	##		self.gui.w_date.setDate(today-dt.timedelta(days=1))
	##	elif period=='This Week':
	##		self.gui.w_date.setDate(today-dt.timedelta(days=-today.weekday()))
	##	self.onChanged()

	def getGuiValues(self):
		if 'qshot-dev' in __file__:
			reload(scratch)
		return scratch.getQubeGuiValues(self)

	def onChanged(self, *x):
		filters = self.get_filters()
		self._previousFilters =  []
		self.setEnabledWidgets()
		if filters != self._previousFilters:
			self.signal_box_changed_2015.emit('')
			self._previousFilters = filters

	def get_filters(self, caller='?'):
		if 'qshot-dev' in __file__:
			reload(scratch)
		values = self.getGuiValues()
		#if values['_filter_by_status']:
		return scratch.getQubeFilters(self.config_page['project']['id'], values)

	def has_filters(self):
		return self.get_filters('has_filters') is not None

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