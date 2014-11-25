from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.config as CONFIG
import qshot.loggers as loggers
import qshot.config_tasks
import qshot.gui.widgets as widgets
import qshot.gui.widgetss.statusCombo



class UsersPerStepThread(QtCore.QThread):
	gotit = QtCore.pyqtSignal(dict)

	def __init__(self, parent, entity_type, projectname):
		super(UsersPerStepThread, self).__init__(parent)
		self.entity_type = entity_type
		self.projectname = projectname

	def run(self):
		import qshot.api.task as api_task
		shit = api_task.get_user_task_count_by_step(self.entity_type,
		                                            self.projectname,
		                                            scoped_session=True)
		print 'UsersPerStepThread', len(shit)
		self.gotit.emit(shit)


class TaskFilters(QtGui.QWidget):
	__debug = loggers.register_logger('qgui.taskfilters.TaskFilters').debug
	__signal = loggers.register_logger('qgui.taskfilters.TaskFilters.signals').debug

	taskfilters_changed = QtCore.pyqtSignal() # decrepating
	signal_something_changed = QtCore.pyqtSignal(str, object)
	signal_something_changed2 = QtCore.pyqtSignal(str, str, object)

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

		layout = QtGui.QVBoxLayout(self)
		layout.setMargin(5)

		if not lazy:
			self.build()

	if CONFIG.LAZY_ARTIST_COMBOS:
		def _get_things_from_db(self):
			self._userQueryThread = UsersPerStepThread(self, self.entity_type, self.projectname)
			self._userQueryThread.start()
			self._userQueryThread.gotit.connect(self._lazyLoad_userCombos)
			return []

		def _lazyLoad_userCombos(self, data):
			for step, users in data.items():
				if users and step in self.rows:
					combo = self.rows[step].artist_combo
					combo.add_items(data[step],
					                display_key = 'shortname',
					                first_empty=True)
					combo.setEnabled(True)


	else:
		def _get_things_from_db(self):
			import qshot.api.task as api_task
			shit = api_task.get_user_task_count_by_step(self.entity_type,
				                                        self.projectname)
			return shit



	def build(self):
		self.__debug('')
		#if not CONFIG.LAZY_ARTIST_COMBOS:
		self.users_per_step = self._get_things_from_db()

		for step in self.steps:
			if self.projectname=='solan2' and step in ('animatic','resize','denoise'):
				continue
			if CONFIG.LAZY_ARTIST_COMBOS:
				row = TaskFilterRow(self, 'Shot', step, self.projectname,
					                users = [],
					                useBoringCombo = self.useBoringCombo)
			else:
				row = TaskFilterRow(self, 'Shot', step, self.projectname,
					                users = self.users_per_step[step],
					                useBoringCombo = self.useBoringCombo)
			self.layout().addWidget(row)
			self.rows[step] = row

			row.task_filters_changed.connect(self._emit_changed)
			row.signal_something_changed2.connect(self._emit_changed_with_args)

		# add match options - all/any, is/is_not
		self.matchOptions = MatchOptions(self)
		self.layout().addWidget(self.matchOptions)
		self.matchOptions.signal_matchOptionsChanged.connect(self._emit_changed)


	def set_values(self, step, user, status):
		row = self.rows[step]
		row.status_combo.setValues2(status)


	def clear_selection(self, blockSignals=False):
		self.__debug('')
		for row in self.rows.values():
			row.artist_combo.set_value('', blockSignals=True)
			row.status_combo.setValues('', blockSignals=True)
		if not blockSignals:
			self._emit_changed()


	def _emit_changed(self): # decrepating, this has no args
		self.__debug('')
		self.taskfilters_changed.emit()


	def _emit_changed_with_args(self, what, step, data):
		self.signal_something_changed2.emit(what, step, data)


	def get_filters(self):
		self.__debug('')
		values = []

		# all/any, is/is_not
		operator = ['any','all'][self.matchOptions.rb_match_all.isChecked()]
		comparision = self.matchOptions.combo_comparison.currentText()
		comparision = ['is_not','is'][comparision=='Status is']

		conditions = []
		for step, row in self.rows.items():
			condition = []
			ass = row.artist_combo.get_value()
			status = row.status_combo.getCheckedData(key='code')

			if ass:
				condition.append(['task_assignees', 'is', [ass]])

			if status:
				condition.append(['status', comparision, status])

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
			    'operator': operator,
			    'conditions': conditions}
		return {}

	def has_filters(self):
		return len(self.get_filters())>0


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
		steps3 = qshot.config_tasks.get_steps3(self.entity_type, self.projectname)
		return [st.code for st in steps3]


class TaskFilterRow(QtGui.QWidget):
	task_filters_changed = QtCore.pyqtSignal() # decrepating
	signal_something_changed = QtCore.pyqtSignal(str, object)
	signal_something_changed2 = QtCore.pyqtSignal(str, str, object)


	def __init__(self, parent, entity_type, step, projectname, users, useBoringCombo=False, lazy=False):
		super(TaskFilterRow, self).__init__(parent)
		self.DICT = self.__dict__
		self.entity_type = entity_type
		self.step = step
		self.projectname = projectname
		self.users = users
		self.useBoringCombo = useBoringCombo
		self.current_status_values = None

		self.layout = QtGui.QHBoxLayout(self)
		self.layout.setMargin(0)

		self.icon = QtGui.QLabel(self)
		self.icon.setFixedSize(16, 14)

		img = qshot.config_tasks.get_step_icon(step).getQPixmap()
		self.icon.setPixmap(img)
		self.layout.addWidget(self.icon)

		self.label = QtGui.QLabel('%s '%step.capitalize())
		self.label.setFixedSize(41, 15)
		self.label.setAlignment(Qt.AlignRight|Qt.AlignBottom)
		self.layout.addWidget(self.label)

		# task assignee combo
		self.artist_combo = self._add_artist_combo(step)
		if CONFIG.LAZY_ARTIST_COMBOS:
			self.fill_user_combo(self.users)
		self.layout.addWidget(self.artist_combo)

		self.status_combo = self._add_status_combo(step)
		self.layout.addWidget(self.status_combo)

		if not self.useBoringCombo:
			self.status_combo.finishedEditing.connect(
			    lambda thing: self._on_something_selected('user', thing))


	def _add_status_combo(self, step):
		statuses = qshot.config_tasks.get_statuses('Task',
		                                           self.projectname, step)
		statuses = statuses[:]

		class Bobby(object):
			silly_billy = True
			def __init__(self, name):
				self.name = name
				self.code = name
				self.icon = qicons2.arrow.thin_right_8
				self.checkable = False


		if step not in ('xsheet','editorial','shoot','convert'):
			statuses.insert(0, Bobby('Not started'))
			statuses.insert(1, Bobby('Working'))
			statuses.insert(2, Bobby('Approval'))
			statuses.insert(3, Bobby('Working/Approval'))
			statuses.insert(4, Bobby('Not Final'))
			statuses.insert(5, '')

		if self.useBoringCombo:
			combo = qshot.gui.widgets.EntityCombo2(self, statuses, 'code')
			combo.signal_combo_changed.connect(
			    lambda thing: self._on_something_selected('status', thing))
		else:
			combo = qshot.gui.widgetss.statusCombo.IconCheckBoxCombo(self, statuses)
			combo.finishedEditing.connect(
				        lambda *x: self.task_filters_changed.emit())
		combo.setMinimumWidth(40)
		combo.view().setMinimumWidth(140)
		combo.view().setMinimumHeight(len(statuses)*16)
		combo.setEnabled(len(statuses)>0)
		return combo

	if CONFIG.LAZY_ARTIST_COMBOS:
		def _add_artist_combo(self, step):
			users = self.users
			combo = widgets.ArtistCombo(self)

			combo.setDisabled(True)
			combo.setMinimumWidth(70)
			combo.setMaxVisibleItems(40)
			combo.setFocusPolicy(Qt.NoFocus)

			combo.signal_combo_changed.connect(
				lambda *x: self.task_filters_changed.emit())
			combo.signal_combo_changed.connect(
				lambda thing: self._on_something_selected('artist', thing))
			return combo

		def fill_user_combo(self, users):
			self.artist_combo.add_items(users, display_key='shortname')
			self.users = users
			self.artist_combo.ARTISTS = users
			self.artist_combo.setEnabled(len(users)>0)
	else:
		def _add_artist_combo(self, step):
			users = self.users
			if step=='breakdown':
				users = []
				for i in range(1,40):
					day = 'Day %i' % i
					users.append({'code':day, 'name':day, 'shortname':day, 'id':day, 'icon':''})

			combo = widgets.ArtistCombo(self, users)
			combo.ARTISTS = self.users

			combo.setEnabled(len(users)>0)
			combo.setMinimumWidth(70)
			combo.setMaxVisibleItems(40)
			combo.setFocusPolicy(Qt.NoFocus)

			combo.signal_combo_changed.connect(
				lambda *x: self.task_filters_changed.emit())
			combo.signal_combo_changed.connect(
				lambda thing: self._on_something_selected('artist', thing))
			return combo


	def _on_something_selected(self, what, thing):
		self.signal_something_changed2.emit(what, self.step, thing)



class MatchOptions(QtGui.QWidget):
	signal_matchOptionsChanged = QtCore.Signal()
	def __init__(self, parent=None):
		super(MatchOptions, self).__init__(parent)
		self.verticalLayout = QtGui.QVBoxLayout(self)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()

		self.label_2 = QtGui.QLabel(self)
		self.label_2.setText("Match:")

		self.verticalLayout.addWidget(self.label_2)
		self.verticalLayout.addLayout(self.horizontalLayout_2)

		self.rb_match_all = QtGui.QRadioButton(self)
		self.rb_match_all.setChecked(True)

		self.horizontalLayout_2.addWidget(self.rb_match_all)
		self.rb_match_any = QtGui.QRadioButton(self)

		self.horizontalLayout_2.addWidget(self.rb_match_any)
		self.combo_comparison = QtGui.QComboBox(self)

		self.combo_comparison.addItem('Status is')
		self.combo_comparison.addItem('Status is not')
		self.horizontalLayout_2.addWidget(self.combo_comparison)

		self.rb_match_all.setText("All")
		self.rb_match_all.setStatusTip('Find shots matching ALL of the selected statuses')
		self.rb_match_all.setToolTip(("Find shots matching ALL of the selected statuses. "
		                              "For example, if you search for shots with Anim <i>On Hold</i> "
		                              "and Light <i>In Progress</i>, you will only get the shots "
		                              "where both tasks have the selected statuses."))


		self.rb_match_any.setText("Any")
		self.rb_match_any.setStatusTip('Find shots matching ANY of the selected statuses')
		self.rb_match_any.setToolTip(("Find shots matching ANY of the selected statuses. "
		                              "For example, if you search for shots with Anim <i>On Hold</i> "
		                              "and Light <i>In Progress</i>, you will get all shots where "
		                              "Anim is <i>On Hold</i>, as well as all shots where Light is "
		                              "<i>In Progress</i>, regardless of what the other task's status is"))

		self.combo_comparison.setToolTip("<b>is:</b> Find shots matching the selected statuses. <br><b>is not:</b>  Find shots NOT matching selected boxes.")
		self.combo_comparison.setStatusTip("IS: Find shots matching the selected statuses. IS NOT: Find shots NOT matching selected boxes.")

		self.rb_match_all.clicked.connect(lambda *x: self.signal_matchOptionsChanged.emit())
		self.rb_match_any.clicked.connect(lambda *x: self.signal_matchOptionsChanged.emit())
		self.combo_comparison.currentIndexChanged.connect(lambda *x: self.signal_matchOptionsChanged.emit())
