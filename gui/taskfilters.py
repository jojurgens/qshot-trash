from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers
import qshot.config_tasks
import qshot.gui.widgets as widgets
import qshot.gui.widgetss.statusCombo


class TaskFilterRow(QtGui.QWidget):
	def __init__(self, parent, entity_type, step, projectname, lazy=False):
		super(TaskFilterRow, self).__init__(parent)

		self.entity_type = entity_type
		self.step = step
		self.projectname = projectname
		#self.artists = self
		#self.statuses = statuses

		self.layout = QtGui.QHBoxLayout(self)
		self.layout.setMargin(0)

		self.label = QtGui.QLabel('%s: '%step.capitalize())
		self.label.setFixedWidth(40)
		self.label.setAlignment(Qt.AlignRight)
		self.layout.addWidget(self.label)

		# task assignee combo
		self.artist_combo = self._add_artist_combo(step)
		self.layout.addWidget(self.artist_combo)

		self.status_combo = self._add_status_combo(step)
		self.layout.addWidget(self.status_combo)


	def _add_status_combo(self, step):
		#return widgets.StatusCombo(self, 'Shot', self.projectname, step)
		##	import qshot.config_tasks
		#steps = qshot.config_tasks.get_steps('Shot', 'solan')
		statuses = qshot.config_tasks.get_statuses('Shot', 'solan', 'comp')


		combo = qshot.gui.widgetss.statusCombo.IconCheckBoxCombo(self, statuses)
		#    self, 'Shot', self.projectname, step)
		combo.setMinimumWidth(40)
		combo.view().setMinimumWidth(140)
		combo.view().setMinimumHeight(len(statuses)*16)
		#combo.setFocusPolicy(Qt.NoFocus)
		return combo

##	def _add_status_combo(self, step):
##		return widgets.StatusCombo(self, 'Shot', self.projectname, step)


	def _add_artist_combo(self, step):
		artists = [('','')]
		step_artists = self.get_step_artists() or []

		for artist in step_artists:
			artists.append((artist.split(' ')[0], artist))

		artist_combo = widgets.ArtistCombo(self, artists)
		artist_combo.ARTISTS = step_artists

		artist_combo.setEnabled(len(step_artists)>0)
		artist_combo.setMinimumWidth(80)
		return artist_combo

	def get_step_artists(self):
		return qshot.config_tasks.get_artists('Shot', self.projectname, self.step)


class TaskFilters(QtGui.QWidget):
	__debug = qshot.loggers.register_logger('qgui.taskfilters.TaskFilters').debug
	__signal = qshot.loggers.register_logger('qgui.taskfilters.TaskFilters.signals').debug

	taskfilters_changed = QtCore.pyqtSignal()

	def __init__(self, parent, entity_type, steps, projectname='', lazy=False):
		super(TaskFilters, self).__init__(parent)
		self.__debug('')
		#self.setTitle('')

		self.projectname = projectname
		self.entity_type = entity_type
		self.steps = steps or self.get_steps()
		self.rows = {}

		self.layout = QtGui.QVBoxLayout(self)
		self.layout.setMargin(5)
##		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
##		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
##		#self.setFrameShape(QtGui.QFrame.NoFrame)


		palette = self.palette()
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, QtGui.QColor(59,59,59))
		#palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, QtGui.QColor(62,62,62))
		#palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, QtGui.QColor(62,62,62))
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, QtGui.QColor(59,59,59))
		#palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, QtGui.QColor(62,62,62))
		self.setPalette(palette)

		if not lazy:
			self.build(steps)


	def build(self, steps):
		self.__debug('')
		for step in self.steps:
			if step in ('layout', 'block'):
				continue # pelle hack
			row = TaskFilterRow(self, 'Shot', step, self.projectname)
			self.layout.addWidget(row)
			self.rows[step] = row

			row.artist_combo.currentIndexChanged.connect(self._emit_changed)
			row.status_combo.finishedEditing.connect(self._emit_changed)

		kuk = QtGui.QHBoxLayout()
		self.layout.addLayout(kuk)


		#self.advancedSearchCB = QtGui.QCheckBox()
		#self.advancedSearchCB.setChecked(True)
		self.advancedSearch = QtGui.QPushButton('Advanced Search...')
		self.advancedSearch.setStyleSheet(("QPushButton{\n"
		                                   "               color:rgb(164,164,164);}\n"
		                                   "QPushButton:hover{\n"
		                                   "               color:orange;}\n"
		                                   "QPushButton:checked{\n"
		                                   "               color:yellow;\n"
		                                   "               background-color: transparent}\n"
		                                   "QPushButton:focus:pressed {\n"
		                                   "              color:orange;\n"
		                                   "              background-color: transparent}\n"
		                                   ""))
		self.advancedSearch.setFlat(True)
		self.advancedSearch.setCheckable(True)

		self.advancedSearch.clicked.connect(lambda: FistFuckPanel(self))
		#kuk.addWidget(self.advancedSearchCB)
		kuk.addWidget(self.advancedSearch)
		kuk.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))


	def clear_selection(self, blockSignals=False):
		self.__debug('')
		for row in self.rows.values():
			row.artist_combo.set_value('', blockSignals=True)
			row.status_combo.set_value('', blockSignals=True)
		if not blockSignals:
			self._emit_changed()


	def _emit_changed(self):
		self.__debug('')
##		import pprint
##		print '-'*80
##		print pprint.pformat(self.get_values())
##		print '-'*80
		self.taskfilters_changed.emit()


	def get_values(self):
		self.__debug('')
		values = []
		FETTA =  {
		    'operator': 'any',
		    #'active': True, # default, optional
		    'conditions': [{
		            'operator': 'and', # default, optional
		            'conditions': [
		                ['project_id', 'is', 213],
		                #['link_type', 'is', 'Shot'],
		                ['status', 'is', ['apr']],
		                ['step',   'is', 'vfx']]
		            },{
		            'operator': 'and',
		            'conditions': [
		                ['project_id', 'is', 213],
		                #['link_type', 'is', 'Shot'],
		                ['status', 'is', ['ip']],
		                ['step',   'is', 'comp']]
		            }
		        ]
		    }

		conditions = []
		for step, row in self.rows.items():
			condition = []
			ass = row.artist_combo.get_value()
			status = row.status_combo.getCheckedData()

			if ass:
				condition.append(['task_assignees', 'is', [ass]])
##				    #['project_id',     'is', 213],
##				    #['link_type',      'is', 'Shot'],
##				    ['task_assignees', 'is', [ass]],
##				    ['step',           'is', row.step]])
			if status:
				condition.append(['status', 'is', status])

			if condition:
				condition.extend([
			        ['step',       'is', step],
			        ['project_id', 'is', 213],
			        ['link_type',  'is', 'Shot']])
				conditions.append({
		            'operator': 'and',
		            'conditions': condition})

		if conditions:
			return {
			    'operator': 'and',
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


	def clear(self, blockSignals=True):
		self.__debug('')
		for row in self.rows.values():
			row.artist_combo.set_value('', blockSignals=True)
			row.status_combo.set_value('', blockSignals=True)
		if not blockSignals:
			self._emit_changed()


	def get_steps(self):
		return qshot.config_tasks.get_steps(self.entity_type, self.projectname)


import qshot.qgrid._dependencies.window2 as qtwindow

class FistFuckPanel(QtGui.QDialog):
	def __init__(self, parent, title='Task Filters'):
		super(FistFuckPanel, self).__init__(parent)
		import qshot.gui.ui.task_search_scratch_ui as task_search
		ui = task_search.Ui_Dialog()
		ui.setupUi(self)
		self.show()


def FISTFUCKING(parent):
	import qshot.gui.ui.task_search_scratch_ui as task_search
	MainWindow = QtGui.QDialog(parent)
	ui = task_search.Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()


if __name__ == '__main__':

	from qshot.qgrid._dependencies.window2 import launch
	launch(TaskFilters, None, entity_type='Shot', steps=None,
	       projectname='pelle2', dark=True)
	#TaskFilters(None, 'Shot', None, ('x', '23ije'), 'pelle2').show()