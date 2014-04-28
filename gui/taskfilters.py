from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers
import qshot.config_tasks
import qshot.gui.widgets as widgets
import qshot.gui.widgetss.statusCombo



class TaskFilters(QtGui.QWidget):
	__debug = qshot.loggers.register_logger('qgui.taskfilters.TaskFilters').debug
	__signal = qshot.loggers.register_logger('qgui.taskfilters.TaskFilters.signals').debug

	taskfilters_changed = QtCore.pyqtSignal()
	signal_something_changed = QtCore.pyqtSignal(str, object)

	def __init__(self, parent, entity_type, steps, projectname='',
	             useBoringCombo=False, lazy=False):
		super(TaskFilters, self).__init__(parent)
		self.DICT = self.__dict__
		self.__debug('')

		self.projectname = projectname
		self.entity_type = entity_type
		self.steps = steps or self.get_steps()
		self.useBoringCombo = useBoringCombo
		self.rows = {}

		self.layout = QtGui.QVBoxLayout(self)
		self.layout.setMargin(5)

##		palette = self.palette()
##		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, QtGui.QColor(59,59,59))
##		#palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, QtGui.QColor(62,62,62))
##		#palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, QtGui.QColor(62,62,62))
##		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, QtGui.QColor(59,59,59))
##		#palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, QtGui.QColor(62,62,62))
##		self.setPalette(palette)

		if not lazy:
			self.build(steps)


	def _get_things_from_db(self):
		import qshot.entities.user.find as find
		shit = find.get_user_task_count_by_step(self.entity_type, self.projectname)
		return shit


	def build(self, steps):
		self.__debug('')
		self.shit = self._get_things_from_db()
		#self.steps =

		for step in self.steps:
			#if step in ('layout', 'block'):
			#	continue # pelle hack
			row = TaskFilterRow(self, 'Shot', step, self.projectname,
			                    users=self.shit[step],
			                    useBoringCombo=self.useBoringCombo)
			self.layout.addWidget(row)
			self.rows[step] = row

			row.task_filters_changed.connect(self._emit_changed)

		kuk = QtGui.QHBoxLayout()
		self.layout.addLayout(kuk)


##		#self.advancedSearchCB = QtGui.QCheckBox()
##		#self.advancedSearchCB.setChecked(True)
##		self.advancedSearch = QtGui.QPushButton('Advanced Search...')
##		self.advancedSearch.setStyleSheet(("QPushButton{\n"
##		                                   "               color:rgb(164,164,164);}\n"
##		                                   "QPushButton:hover{\n"
##		                                   "               color:orange;}\n"
##		                                   "QPushButton:checked{\n"
##		                                   "               color:yellow;\n"
##		                                   "               background-color: transparent}\n"
##		                                   "QPushButton:focus:pressed {\n"
##		                                   "              color:orange;\n"
##		                                   "              background-color: transparent}\n"
##		                                   ""))
##		self.advancedSearch.setFlat(True)
##		self.advancedSearch.setCheckable(True)
##
##		self.advancedSearch.clicked[bool].connect(lambda: FistFuckPanel(self))
##		#kuk.addWidget(self.advancedSearchCB)
##		kuk.addWidget(self.advancedSearch)
		kuk.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))


	def clear_selection(self, blockSignals=False):
		self.__debug('')
		for row in self.rows.values():
			row.artist_combo.set_value('', blockSignals=True)
			row.status_combo.setValues('', blockSignals=True)
			#row.status_combo.set_value('', blockSignals=True)
		if not blockSignals:
			self._emit_changed()


	def _emit_changed(self):
		self.__debug('')
		self.taskfilters_changed.emit()


	def get_filters(self):
		self.__debug('')
		values = []

		conditions = []
		for step, row in self.rows.items():
			condition = []
			ass = row.artist_combo.get_value()
			status = row.status_combo.getCheckedData()

			if ass:
				condition.append(['task_assignees', 'is', [ass]])

			if status:
				condition.append(['status', 'is', status])

			if condition:
				condition.extend([
			        ['step',       'is', step],
			        #['project_id', 'is', 213],
				    ['projectname', 'is', self.projectname],
			        ['link_type',  'is', self.entity_type]])
				conditions.append({
		            'operator': 'and',
		            'conditions': condition})

		if conditions:
			# operator is OR, since we're looking for entities whose tasks
			# have value A or B or C etc
			return {
			    'operator': 'or',
			    'conditions': conditions}
		return {}


##	def get_values(self):
##		self.__debug('')
##		values = []
##		for row in self.rows.values():
##			values.append({
##			    'step':     row.step,
##			    'assignee': row.artist_combo.get_value(),
##			    'status':   row.status_combo.getCheckedData()
##			})
##			self.__debug(str(values[-1]))
##		return values

	def get_values(self):
		return self.get_filters()


	def clear(self, blockSignals=True):
		self.__debug('')
		for row in self.rows.values():
			row.artist_combo.set_value('', blockSignals=True)
			row.status_combo.set_value('', blockSignals=True)
		if not blockSignals:
			self._emit_changed()


	def get_steps(self):
		return qshot.config_tasks.get_steps(self.entity_type, self.projectname)



class TaskFilterRow(QtGui.QWidget):
	task_filters_changed = QtCore.pyqtSignal()
	signal_something_changed = QtCore.pyqtSignal(str, object)


	def __init__(self, parent, entity_type, step, projectname, users, useBoringCombo=False, lazy=False):
		super(TaskFilterRow, self).__init__(parent)
		self.DICT = self.__dict__
		self.entity_type = entity_type
		self.step = step
		self.projectname = projectname
		self.users = users
		self.useBoringCombo = useBoringCombo
		#self.artists = self
		#self.statuses = statuses

		self.layout = QtGui.QHBoxLayout(self)
		self.layout.setMargin(0)

		self.icon = QtGui.QLabel(self)
		self.icon.setFixedSize(14, 14)
		img = qshot.config_tasks.get_step_icon(step).getQPixmap()
		self.icon.setPixmap(img)
		self.layout.addWidget(self.icon)

		self.label = QtGui.QLabel('%s '%step.capitalize())
		self.label.setFixedSize(41, 15)
		self.label.setAlignment(Qt.AlignRight|Qt.AlignBottom)
		self.layout.addWidget(self.label)

		# task assignee combo
		self.artist_combo = self._add_artist_combo(step)
		self.layout.addWidget(self.artist_combo)

		self.status_combo = self._add_status_combo(step)
		self.layout.addWidget(self.status_combo)

		if self.useBoringCombo:
			self.status_combo.currentIndexChanged.connect(self._on_something_selected)
		else:
			self.status_combo.finishedEditing.connect(
			    lambda *x: self.task_filters_changed.emit())

		enabled = len(self.users)>0
		self.setEnabled(enabled)


	def _add_status_combo(self, step):
		statuses = qshot.config_tasks.get_statuses('Shot',
		                                           self.projectname, step)

		if self.useBoringCombo:
			combo = qshot.gui.widgets.EntityCombo2(self, statuses, 'code')
			combo.signal_combo_changed.connect(
			    lambda thing: self._on_something_selected('status', thing))
		else:
			combo = qshot.gui.widgetss.statusCombo.IconCheckBoxCombo(self, statuses)
			combo.finishedEditing.connect(
				        lambda *x: self.task_filters_changed.emit())
		#    self, 'Shot', self.projectname, step)
		combo.setMinimumWidth(40)
		combo.view().setMinimumWidth(140)
		combo.view().setMinimumHeight(len(statuses)*16)
		#combo.setFocusPolicy(Qt.NoFocus)
		combo.setEnabled(len(self.users)>0)
		return combo


	def _add_artist_combo(self, step):
		combo = widgets.ArtistCombo(self, self.users)
		combo.ARTISTS = self.users

		combo.setEnabled(len(self.users)>0)
		combo.setMinimumWidth(70)
		combo.setMaxVisibleItems(40)

		combo.signal_combo_changed.connect(
		    lambda *x: self.task_filters_changed.emit())
		combo.signal_combo_changed.connect(
		    lambda thing: self._on_something_selected('artist', thing))
		return combo

	def _on_something_selected(self, what, thing):
		print "SELECTED", thing



#import qshot.qgrid._dependencies.window2 as qtwindow

##class FistFuckPanel(QtGui.QDialog):
##	def __init__(self, parent, title='Task Filters'):
##		super(FistFuckPanel, self).__init__(parent)
##		import qshot.gui.ui.task_search_scratch_ui as task_search
##		ui = task_search.Ui_Dialog()
##		ui.setupUi(self)
##		self.show()


def FISTFUCKING(parent):
	import qshot.gui.ui.task_search_scratch_ui as task_search
	MainWindow = QtGui.QDialog(parent)
	ui = task_search.Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()


if __name__ == '__main__':
	from qshot.qgrid._dependencies.window2 import launch
	launch(TaskFilters, None, entity_type='Shot', steps=None,
	       projectname='pelle2', dark=True, useBoringCombo=True)
	#TaskFilters(None, 'Shot', None, ('x', '23ije'), 'pelle2').show()