import time
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.icons as qicons
import qshot.qt.qthelpers as qth
import qshot.entities.user.find as find
import qshot.qgrid.menus

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

SHOW_EXTRA_SHIT = False

class _TaskSummaryMenu_base(object):

	__debug = qshot.loggers.register_logger(_LOGNAME+'._TaskSummaryMenu_base').debug

	def setup_menu(self, parent_menu=None):
		tm = time.time()
		self.__debug('')
		self.parent_menu = parent_menu or self
##		if parent_menu is None:
##			self.add_header_icon()
##			#self.parent_menu.addSeparator()
		self.add_statuses(False)
		self.add_users(False)

		self.parent_menu.addSeparator()

		qth.makeAction(self.parent_menu, 'Clear Status',
		               lambda x: self.emit_signal('status', ''))
		qth.makeAction(self.parent_menu, 'Clear User',
		               lambda x: self.emit_signal('artist', []))


		self.__debug('showed menu in %s'%round(time.time()-tm, 4))
		print('showed menu in %s'%round(time.time()-tm, 4))

##	def add_header_icon(self):
##		headerIcon = self.first.columnConfig.get('headerIcon')
##		if headerIcon:
##			step_icon = QtGui.QIcon(headerIcon)
##			self.makeAction(self.step, icon=step_icon)
##			self.addSeparator()

	def emit_signal(self, key, value, multiple=None):
		self.__debug('')

		entities = []
		for ent in self.selected:
			ent = ent['sourcedata']
			if 'tasks' in ent:
				tasks_by_step = dict((t['step'], t) for t in ent['tasks'])
			else:
				tasks_by_step = {}

			if self.step in tasks_by_step:
				entities.append(('Task', tasks_by_step[self.step]['id']))
			else:
				entities.append((ent['entity_type'], ent['id']))

		if multiple:
			self.parent_menu.signal_set_task_multiple_values.emit(entities, self.step, multiple)
		else:
			self.parent_menu.signal_set_task_value.emit(entities, self.step, key, value)


	def add_statuses(self, show_clear=True):
		statuses = qshot.config_tasks.get_statuses('Shot', self.projectname, self.step)

		for status in statuses:
			qth.makeAction(self.parent_menu,
			               status.name + ' (%s)' % status.code,
			               lambda x, code=status.code: self.emit_signal('status', code),
			               status.icon)

		if show_clear:
			self.parent_menu.addSeparator()
			qth.makeAction(self.parent_menu, 'Clear Status',
			               lambda x: self.emit_signal('status', ''))

	def add_users(self, show_clear=True):
		import qshot.entities.user.find as find
		users = find.get_step_users(self.link_type, self.projectname, self.step)

		task_users = find.get_step_users(self.link_type, self.projectname, self.step)
		task_user_ids = [u['id'] for u in task_users]

		self.parent_menu.addSeparator()

		for usr in task_users:
			action = qth.makeAction(self.parent_menu,
			             usr['shortname'],
			             lambda x, id=usr['id']: self.emit_signal('artist', id),
			             qicons.shotgun.HumanUser)

		self.parent_menu.addSeparator()
		active_users_subMenu = QtGui.QMenu(self.parent_menu)
		active_users_subMenu.setTitle('Active Users')
		self.parent_menu.addMenu(active_users_subMenu)

		inactive_users_subMenu = QtGui.QMenu(self.parent_menu)
		inactive_users_subMenu.setTitle('Inactive Users')
		self.parent_menu.addMenu(inactive_users_subMenu)

		import qshot.entities.user.find as user_find
		users = user_find.CachedQueries()
		for usr in users.active:
			if usr['id'] not in task_user_ids:
				qth.makeAction(active_users_subMenu,
				               usr['shortname'],
				               lambda x, id=usr['id']: self.emit_signal('artist', id),
				               qicons.shotgun.HumanUser)

		for usr in users.inactive:
			if usr['id'] not in task_user_ids:
				qth.makeAction(inactive_users_subMenu,
				               usr['name'],
				               lambda x, id=usr['id']: self.emit_signal('artist', id))

		if show_clear:
			self.parent_menu.addSeparator()
			qth.makeAction(self.parent_menu, 'Clear User',
		               lambda x: self.emit_signal('artist', 0))


class TaskSummaryMenu(_TaskSummaryMenu_base, qshot.qgrid.menus.ViewContextMenu):
	signal_set_task_value = QtCore.pyqtSignal(list, str, str, object)
	signal_set_task_multiple_values = QtCore.pyqtSignal(list, str, dict)

	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryMenu').debug

	def __init__(self, parent, position_DECREPATED, selected, columnConfig,
	             show_task_history=True):
		QtGui.QMenu.__init__(self, parent)
		self.__debug('')
		self.parent_menu = self
		self.DICT = self.__dict__
		self.selected = selected
		self.single = len(selected)==1
		self.first = selected and selected[0] or {}
		self.first = selected and selected[0] or {}
		self.columnConfig = columnConfig

		if self.first:
			self.data = self.first.sourcedata
		else:
			self.data = {}

		self.projectname = self.data['projectname']

		# The following varies depending on whether this is a column in a task grid,
		# or on a TaskSummary column in a grid for Shot, Asset, etc
		if self.data['entity_type']=='Task':
			self.link_type = self.data['link_type']
			self.step = self.data['step']
		else:
			self.link_type = self.data['entity_type']
			self.step = self.columnConfig['step']

		#self.form = QtGui.QWidget(self)
		if SHOW_EXTRA_SHIT:
			self.form = Ui_Form(self, **self.data)
			self.form.signal_set_task_multiple_values.connect(
				lambda x: self.emit_signal(None, None, x))
			wac=QtGui.QWidgetAction(self)
			wac.setDefaultWidget(self.form)
			self.addAction(wac)
			self.parent_menu.addSeparator()

		self.setup_menu()
		self.addSeparator()


		if show_task_history:
			try:
				tasks = [t for t in self.first.sourcedata['tasks']\
				         if t['step']==self.columnConfig['step']]
				self.makeAction('Show Task History',
								self.SHOW_HISTORY_FUCK_YEAH,
								enabled = len(tasks)>0)
			except:
				pass


	def SHOW_HISTORY_FUCK_YEAH(self):
		import qshot.gui.misc as misc
		reload(misc)
		step = self.columnConfig['step']
		tasks = [t for t in self.first.sourcedata['tasks']\
		        if t['step']==self.columnConfig['step']]
		for task in tasks:
			misc.SHOW_HISTORY_FUCK_YEAH('Task', task['id'])

class TaskStatusMenu(TaskSummaryMenu):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskStatusMenu').debug
	def setup_menu(self):
		self.__debug('')
		#self.add_header_icon()
		self.add_statuses()

class TaskUserMenu(TaskSummaryMenu):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskUserMenu').debug
	def setup_menu(self):
		self.__debug('')
		#self.add_header_icon()
		self.add_users()


def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(QtGui.QWidget):
	signal_set_task_multiple_values = QtCore.pyqtSignal(dict)

	def __init__(self, parent, progress=None, duration=None, worked=None,
	             start_date=None, due_date=None, **swallow):
		super(Ui_Form, self).__init__(parent)
		self.changed = {}
		self.build(self)

		def GOGOHGO(key, value):
			self.changed[key, value]
			print x
		self.f_progress.sliderReleased.connect(
		    lambda: self._on_set_value('progress', self.f_progress.value()))

		self.f_duration.valueChanged.connect(
		    lambda: self._on_set_value('duration', self.f_progress.value()))

		self.f_worked.valueChanged.connect(
		    lambda: self._on_set_value('worked', self.f_worked.value()))

		self.f_start_date.dateChanged.connect(
		    lambda: self._on_set_value('start_date', self.f_start_date.date()))

		self.f_due_date.dateChanged.connect(
		    lambda: self._on_set_value('due_date', self.f_due_date.date()))

		self.pushButton.clicked.connect(self.save)

	def _on_set_value(self, key, value):
		if isinstance(value, QtCore.QDate):
			value = value.toPyDate()
		self.changed[key] = value
		print key, value

	def save(self):
		print 'SAVE', self.changed
		self.parent().hide()
		if self.changed:
			self.signal_set_task_multiple_values.emit(self.changed)

	def hideEvent(self, event):
		print 'HIDE MENU WIDGET'
		super(Ui_Form, self).hideEvent(event)




	def build(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(168, 177)
		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.widget = QtGui.QWidget(Form)
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label_2 = QtGui.QLabel(self.widget)
		self.label_2.setObjectName(_fromUtf8("label_2"))

		self.horizontalLayout.addWidget(self.label_2)
		self.f_progress = QtGui.QSlider(self.widget)
		self.f_progress.setMinimum(0)
		self.f_progress.setMaximum(10)
		self.f_progress.setSingleStep(1)
		self.f_progress.setPageStep(1)
		self.f_progress.setOrientation(QtCore.Qt.Horizontal)
		self.f_progress.setTickPosition(QtGui.QSlider.TicksBelow)
		self.f_progress.setTickInterval(5)
		self.f_progress.setObjectName(_fromUtf8("f_progress"))

		self.horizontalLayout.addWidget(self.f_progress)
		self.label = QtGui.QLabel(self.widget)
		self.label.setMinimumSize(QtCore.QSize(12, 0))
		self.label.setMaximumSize(QtCore.QSize(12, 16777215))
		self.label.setObjectName(_fromUtf8("label"))

		self.horizontalLayout.addWidget(self.label)
		self.verticalLayout.addWidget(self.widget)
		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))

		self.workedLabel = QtGui.QLabel(Form)
		self.workedLabel.setObjectName(_fromUtf8("workedLabel"))

		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.workedLabel)
		self.f_worked = QtGui.QDoubleSpinBox(Form)
		self.f_worked.setMinimumSize(QtCore.QSize(88, 0))
		self.f_worked.setMaximumSize(QtCore.QSize(88, 16777215))
		self.f_worked.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.f_worked.setDecimals(1)
		self.f_worked.setMaximum(6666.0)
		self.f_worked.setObjectName(_fromUtf8("f_worked"))

		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_worked)
		self.durationLabel = QtGui.QLabel(Form)
		self.durationLabel.setObjectName(_fromUtf8("durationLabel"))

		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.durationLabel)
		self.f_duration = QtGui.QDoubleSpinBox(Form)
		self.f_duration.setMinimumSize(QtCore.QSize(88, 0))
		self.f_duration.setMaximumSize(QtCore.QSize(88, 16777215))
		self.f_duration.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.f_duration.setDecimals(1)
		self.f_duration.setMaximum(6666.0)
		self.f_duration.setObjectName(_fromUtf8("f_duration"))

		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_duration)
		self.startDateLabel = QtGui.QLabel(Form)
		self.startDateLabel.setObjectName(_fromUtf8("startDateLabel"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.startDateLabel)
		self.f_start_date = QtGui.QDateEdit(Form)
		self.f_start_date.setMinimumSize(QtCore.QSize(88, 0))
		self.f_start_date.setMaximumSize(QtCore.QSize(88, 16777215))
		self.f_start_date.setDate(QtCore.QDate(2014, 1, 12))
		self.f_start_date.setCalendarPopup(True)
		self.f_start_date.setObjectName(_fromUtf8("f_start_date"))

		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_start_date)
		self.deadlineLabel = QtGui.QLabel(Form)
		self.deadlineLabel.setObjectName(_fromUtf8("deadlineLabel"))

		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.deadlineLabel)
		self.f_due_date = QtGui.QDateEdit(Form)
		self.f_due_date.setMinimumSize(QtCore.QSize(88, 0))
		self.f_due_date.setMaximumSize(QtCore.QSize(88, 16777215))
		self.f_due_date.setCalendarPopup(True)
		self.f_due_date.setObjectName(_fromUtf8("f_due_date"))

		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_due_date)
		self.pushButton = QtGui.QPushButton(Form)
		self.pushButton.setObjectName(_fromUtf8("pushButton"))

		self.formLayout.setWidget(4, QtGui.QFormLayout.FieldRole, self.pushButton)
		self.verticalLayout.addLayout(self.formLayout)

		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.label_2.setText(QtGui.QApplication.translate("Form", "Progress:", None, QtGui.QApplication.UnicodeUTF8))
		self.label.setText(QtGui.QApplication.translate("Form", "10", None, QtGui.QApplication.UnicodeUTF8))
		self.workedLabel.setText(QtGui.QApplication.translate("Form", "Worked:", None, QtGui.QApplication.UnicodeUTF8))
		self.f_worked.setSuffix(QtGui.QApplication.translate("Form", " hours", None, QtGui.QApplication.UnicodeUTF8))
		self.durationLabel.setText(QtGui.QApplication.translate("Form", "Duration:", None, QtGui.QApplication.UnicodeUTF8))
		self.f_duration.setSuffix(QtGui.QApplication.translate("Form", " hours", None, QtGui.QApplication.UnicodeUTF8))
		self.startDateLabel.setText(QtGui.QApplication.translate("Form", "Start Date:", None, QtGui.QApplication.UnicodeUTF8))
		self.f_start_date.setDisplayFormat(QtGui.QApplication.translate("Form", "MMM d, yyyy", None, QtGui.QApplication.UnicodeUTF8))
		self.deadlineLabel.setText(QtGui.QApplication.translate("Form", "Deadline:", None, QtGui.QApplication.UnicodeUTF8))
		self.f_due_date.setDisplayFormat(QtGui.QApplication.translate("Form", "MMM d, yyyy", None, QtGui.QApplication.UnicodeUTF8))
		self.pushButton.setText(QtGui.QApplication.translate("Form", "Save", None, QtGui.QApplication.UnicodeUTF8))

