from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot._config as CONFIG
import qshot.loggers
import qshot.loggers as loggers
import qshot.config_tasks
import qshot.qt.qthelpers as qth
import qshot.gui.widgets.combos as combos
import qshot.gui.widgets.statusCombo

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
LABEL_WIDTH = 65 # move to config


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
		self.gotit.emit(shit)


class TaskFilters(QtGui.QWidget):
	__debug = loggers.register_logger(_LOGNAME+'.TaskFilters').debug

	taskfilters_changed = QtCore.pyqtSignal() # decrepating
##	signal_something_changed = QtCore.pyqtSignal(str, object)
##	signal_something_changed2 = QtCore.pyqtSignal(str, str, object)

	def __init__(self, parent, entity_type, steps, projectname='',
	             useBoringCombo=False, lazy=False, objectName=''):
		super(TaskFilters, self).__init__(parent)
		self.DICT = self.__dict__
		self.__debug('')
		self.setObjectName(objectName)
		self

		self.projectname = projectname
		self.entity_type = entity_type
		self.steps = steps or self.get_steps()
		self.useBoringCombo = useBoringCombo
		self.rows = {}

		layout = QtGui.QVBoxLayout(self)
		layout.setContentsMargins(0,5,0,5) # ltrb
		self.setContentsMargins(0,9,0,9) # ltrb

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
			if step=='offline' and CONFIG.HIDE_OFFLINE:
				continue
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
##			row.signal_something_changed2.connect(self._emit_changed_with_args)

		# add match options - all/any, is/is_not
		self.matchOptions = MatchOptions(self)
		self.layout().addWidget(self.matchOptions)
		self.matchOptions.signal_matchOptionsChanged.connect(self._emit_changed)


		self.applySettings()

		if 'qshot-dev' in __file__:
			butt1 = QtGui.QPushButton('Save Settings')
			butt1.clicked.connect(lambda *x: self.saveSettings())
			self.layout().addWidget(butt1)

			butt2 = QtGui.QPushButton('Apply Settings')
			butt2.clicked.connect(lambda *x: self.applySettings())
			self.layout().addWidget(butt2)


	def set_values(self, step, user, status):
		self.rows[step].setStatus(status)

	def setValues(self, values):
		"""New style: Takes a dict of {step: {enabled: True/False,
		                                      users: [str, str, str],
		                                      status: [str, str, str],
		                                      operator: is/is_not}
		NO IT DOESNT, BITCH
		"""
		self


	def clear_selection(self, blockSignals=False):
		self.__debug('')
		for row in self.rows.values():
			row.artist_combo.set_value('', blockSignals=True)
			row.status_combo.setValues('', blockSignals=True)
			row.clearButton.hide()
		if not blockSignals:
			self._emit_changed()


	def clear(self, blockSignals=True):
		self.__debug('')
		for row in self.rows.values():
			row.artist_combo.set_value('', blockSignals=True)
			row.status_combo.set_value('', blockSignals=True)
			row.clearButton.hide()
		if not blockSignals:
			self._emit_changed()


	def _emit_changed(self): # decrepating, this has no args
		self.__debug('')
		self.taskfilters_changed.emit()


	def _emit_changed_with_args(self, what, step, data):
		self.signal_something_changed2.emit(what, step, data)


	def get_filters(self, called_from='?', newStyleBitch=False):
		# NOTE: shot_sidebar.SideBar.get_filters may change the group operator
		# if Solan QuickFilters are being used
		self.__debug('')
		values = []

		operator = ['any','all'][self.matchOptions.rb_groupOperator_all.isChecked()]
		clause_operator = self.matchOptions.combo_comparison.currentText()
		clause_operator = ['is_not','is'][clause_operator=='Status is']

		guishit = {
	        'group_operator': operator,
	        'clause_operator': clause_operator,
	        'clauses': []
	    }
		shit = guishit['clauses']

		conditions = []
		for step, row in self.rows.items():
			condition = []
			ass = row.artist_combo.get_value()
			status = row.status_combo.getCheckedData(key='code')
			status_operator = [clause_operator, 'is_not'][row.is_not is True]
			shit.append({'step': step,
		                 'user': ass,
		                 'status': status,
		                 'operator': status_operator,
		                 'enabled': True})
			if ass:
				condition.append(['task_assignees', 'is', [ass]])

			if status:
				condition.append(['status', status_operator, status])

			if condition:
				condition.extend([
			        ['step',       'is', step],
			        #['project_id', 'is', 213],
			        ['projectname', 'is', self.projectname],
			        ['link_type',  'is', self.entity_type]])
				conditions.append({
			        'operator': 'and',
			        'conditions': condition})

		result = {}
		if conditions:
			# operator is OR, since we're looking for entities whose tasks
			# have value A or B or C etc
			result = {
		        'operator': operator,
		        'conditions': conditions}
		if newStyleBitch:
			result['gui'] = guishit
		return result

	def has_filters(self):
		return len(self.get_filters('has_filters'))>0

	def get_values(self, called_from='?'):
		return self.get_filters('get_values')

	def getSettings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		values = qsettings.value('widgets///'+self.objectName(), {})
		for k,v in qsettings.value('widgets///'+self.objectName(), {}).items():
			values[str(k)] = v # wtf
		return values

	def get_steps(self):
		steps3 = qshot.config_tasks.get_steps3(self.entity_type, self.projectname)
		return [st.code for st in steps3]

	def saveSettings(self):
		settings = self.get_filters(newStyleBitch=True)
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self.objectName(), settings['gui'])

	#@qshot.catch_errors
	def applySettings(self, settings=None):
		#self.clear_selection(True)
		settings = settings or self.getSettings()
		if 'clause_operator' in settings:
			self.matchOptions.setClauseOperator(settings['clause_operator'])
		if 'group_operator' in settings:
			self.matchOptions.setGroupOperator(settings['group_operator'])
		if 'clauses' in settings:
			for clause in settings['clauses']:
				if clause['step']=='offline' and CONFIG.HIDE_OFFLINE:
					continue
				# bugfix 2.3.8 - 2015-05-26
				widget = self.rows.get(clause['step'])
				if widget:
					widget.setValues(status = clause['status'],
						             artist = clause['user'],
						             operator = clause['operator'])



class SecretClickLabel(QtGui.QLabel):
	checkStateChanged = QtCore.pyqtSignal(bool)
	def __init__(self, parent):
		super(SecretClickLabel, self).__init__(parent)
		self.setMouseTracking(True)
		self.checkState = False

	def mouseReleaseEvent(self, event):
		super(SecretClickLabel, self).mouseReleaseEvent(event)
		if self.checkState:
			self.setStyleSheet('color:orange')
		else:
			self.setStyleSheet('color:yellow')
		self.checkState = not self.checkState
		self.checkStateChanged.emit(self.checkState)

	def mousePressEvent(self, event):
		super(SecretClickLabel, self).mousePressEvent(event)
		self.setStyleSheet('color:%s' % ['yellow','orange'][self.checkState])

	def enterEvent(self, event):
		if not self.checkState:
			self.setStyleSheet('color:orange')

	def leaveEvent(self, event):
		if not self.checkState:
			self.setStyleSheet('')


class SearchShatButt(QtGui.QPushButton):
	#__debug = loggers.register_logger(_LOGNAME+'.SearchShatButt').debug
	def __init__(self, parent):
		super(SearchShatButt, self).__init__(parent)
		self.setMouseTracking(True)
		self.setText('x')

	def enterEvent(self, event):
		self.setStyleSheet('color:orange')

	def leaveEvent(self, event):
		self.setStyleSheet('')


class OperatorButton(QtGui.QPushButton):
	__debug = loggers.register_logger(_LOGNAME+'.OperatorButton').debug
	def mouseReleaseEvent(self, event):
		super(OperatorButton, self).mouseReleaseEvent(event)
		self.setShit()

	def setShit(self, force=False):
		self.__debug('')
		if self.isChecked():
			self.setIcon(qicons2.view.equal_not.QIcon)
		elif force:
			self.setIcon(qicons2.view.equal.QIcon)
		else:
			self.setIcon(qicons2.gui.transparent.QIcon)


class ClearableComboWidget(QtGui.QWidget):
	currentIndexChanged = QtCore.Signal(int)

	def __init__(self, parent,
	             labelText = '',
	             comboValues=None,
	             labelWidth = LABEL_WIDTH,
	             comboWidth = None,
	             showClearButton=True,
	             showOperatorButton=True,
	             firstEmpty = True,
	             operator = None):
		super(ClearableComboWidget, self).__init__(parent)
		self.is_not = False
		self._operators = operator or ['is','is_not']
		self.operator = self._operators[0]

		layout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		layout.setMargin(0)
		layout.setSpacing(0)
		self.setLayout(layout)

		self.label = SecretClickLabel(self)
		self.label.setText(labelText+'  ')

		self.label.setFixedSize(labelWidth, 15)
		self.label.setAlignment(Qt.AlignRight|Qt.AlignBottom)
		layout.addWidget(self.label)

		# task assignee combo
		self.combo = self._build_comboBox(comboValues, comboWidth, firstEmpty)
		self.combo.WIDTH = comboWidth
		layout.addWidget(self.combo)

		self.clearButton = QtGui.QPushButton(self)
		self.clearButton_ID = id(self.clearButton)
		self.clearButton.setText('x')
		#self.clearButton.hide()
		self.clearButton.clicked.connect(self.clearSelection)

		# operator button ( is / is_not )
		self.operatorButton = OperatorButton(self)
		self.operatorButton.setCheckable(True)
		self.operatorButton.clicked.connect(self.setOperator)
		self.operatorButton.setStyleSheet('QPushButton:checked{background-color:transparent}')

		for but in (self.clearButton, self.operatorButton):
			but.setFixedSize(15, 20)
			but.setFlat(True)
			layout.addWidget(but)


	def _build_comboBox(self, comboValues, comboWidth, firstEmpty):
		combo = QtGui.QComboBox(self)
		combo.setFocusPolicy(Qt.NoFocus)
		count = 0
		if comboValues:
			if comboValues[0]!='' and firstEmpty:
				combo.addItem('')
				count += 1
			for v in comboValues:
				if v not in (None,''):
					combo.addItem(v)
					count += 1
			height = count * 13
			if height > 666:
				height = 666
			combo.view().setMinimumHeight(height)
		if comboWidth:
			combo.setMinimumWidth(comboWidth)
			combo.setMaximumWidth(comboWidth)
		combo.sizePolicy().setHorizontalPolicy(QtGui.QSizePolicy.Expanding)

		combo.currentIndexChanged.connect(self.onChanged)
		combo.currentIndexChanged.connect(self.setClearButtonVisibility)
		return combo

	def setValue(self, value, blockSignals=False, setClearButton=True):
		qth.setValue(self.combo, value, blockSignals)
		if setClearButton and blockSignals:
			self.setClearButtonVisibility()

	def getValue(self):
		return self.combo.currentText()

	def isActive(self):
		value = qth.getComboValue(self.combo)
		return value not in (None, [], '')

	def onChanged(self, i=None):
		if i is None:
			i = self.combo.currentIndex()
		self.setClearButtonVisibility()
		self.currentIndexChanged.emit(i)

	def clearSelection(self, *x):
		self.combo.blockSignals(True)
		self.combo.setCurrentIndex(0)
		self.combo.blockSignals(False)
		self.setClearButtonVisibility()
		self.onChanged()

	def setOperator(self, state, blockSignals=False, setChecked=False):
		if setChecked:
			self.operatorButton.blockSignals(True)
			self.operatorButton.setChecked(state)
			self.operatorButton.blockSignals(False)
		self.operator = self._operators[state]
		self.operatorButton.setShit()
		self.operatorButton.repaint()
		if not blockSignals:
			self.onChanged()

	def setClearButtonVisibility(self, *x):
		if self.isActive():
			if not self.combo.WIDTH:
				self.combo.WIDTH = self.combo.width()
			self.combo.setMinimumWidth(self.combo.WIDTH-17)
			self.combo.setMaximumWidth(self.combo.WIDTH-17)
			self.clearButton.show()
		else:
			self.combo.setMinimumWidth(self.combo.WIDTH)
			self.combo.setMaximumWidth(self.combo.WIDTH)
			self.clearButton.hide()

	def enterEvent(self, event):
		self.operatorButton.setShit(True)

	def leaveEvent(self, event):
		self.operatorButton.setShit()


class TaskFilterRow(QtGui.QWidget):
	__debug = loggers.register_logger(_LOGNAME+'.TaskFilterRow').debug

	task_filters_changed = QtCore.pyqtSignal() # decrepating
##	signal_something_changed = QtCore.pyqtSignal(str, object)
##	signal_something_changed2 = QtCore.pyqtSignal(str, str, object)


	def __init__(self, parent, entity_type, step, projectname, users, useBoringCombo=False, lazy=False):
		super(TaskFilterRow, self).__init__(parent)
		self.__debug('')
		self.DICT = self.__dict__
		self.entity_type = entity_type
		self.step = step
		self.projectname = projectname
		self.users = users
		self.useBoringCombo = useBoringCombo
		self.current_status_values = None
		self.is_not = False
		self.setMouseTracking(True)
		self.build()

	def build(self):
		self.__debug('')
		layout = QtGui.QHBoxLayout(self)
		layout.setMargin(0)
		layout.setSpacing(0)
		self.setContentsMargins(0,0,0,0)

		# step icon
		self.icon = QtGui.QLabel(self)
		self.icon.setFixedSize(16, 14)

		img = qshot.config_tasks.get_step_icon(self.step).getQPixmap()
		self.icon.setPixmap(img)
		layout.addWidget(self.icon)

		# step label
		self.label = SecretClickLabel(self)
		self.label.setText('%s  '% self.step.capitalize())

		self.label.setFixedSize(48, 15)
		self.label.setAlignment(Qt.AlignRight|Qt.AlignBottom)
		layout.addWidget(self.label)

		# task assignee combo
		self.artist_combo = self._buildArtistCombo(self.step)
		layout.addWidget(self.artist_combo)
		layout.addWidget(QtGui.QLabel('  '))

		# status combo
		self.status_combo = self._buildStatusCombo(self.step)
		layout.addWidget(self.status_combo)

		# clear button
		self.clearButton = SearchShatButt(self)
		self.clearButton.hide()
		self.clearButton.clicked.connect(self.clearSelection)

		# operator button ( is / is_not )
		self.operatorButton = OperatorButton(self)
		self.operatorButton.setCheckable(True)
		self.operatorButton.clicked.connect(self.setOperator)
		self.operatorButton.setStyleSheet('QPushButton:checked{background-color:transparent}')

		for but in (self.clearButton, self.operatorButton):
			but.setFixedSize(14, 20)
			but.setFlat(True)
			layout.addWidget(but)

		if not self.useBoringCombo:
			self.status_combo.finishedEditing.connect(
			    lambda thing: self._on_something_selected('user', thing))

		self.task_filters_changed.connect(self.setClearButtonVisibility)


	def enterEvent(self, event):
		self.operatorButton.setShit(True)


	def leaveEvent(self, event):
		self.operatorButton.setShit()


	def isActive(self):
		return self.artist_combo.get_value() not in (None, []) \
		       or self.status_combo.getCheckedData() not in (None, [])


	def clearSelection(self, *x):
		self.__debug('')
		self.artist_combo.blockSignals(True)
		self.artist_combo.setCurrentIndex(0)
		self.artist_combo.blockSignals(False)
		self.status_combo.blockSignals(True)
		self.status_combo.setValues3([])
		self.status_combo.blockSignals(True)
		self.clearButton.hide()
		self.task_filters_changed.emit()

	def setValues(self, artist=qshot.NO_VALUE, status=qshot.NO_VALUE,
	              operator=qshot.NO_VALUE,
	              setClearButton=True, blockSignals=True, **swallow):
		if artist != qshot.NO_VALUE:
			if isinstance(artist, dict):
				artist_text = artist['shortname']
			elif isinstance(artist, basestring) and artist:
				print 'ERROR: ARtsist should be dict, not string'
				artist_text = artist
			else:
				artist_text = ''

			qth.setValue(self.artist_combo, artist_text, blockSignals)
		if status != qshot.NO_VALUE:
			status = status or ''
			self.status_combo.setValues2(status, blockSignals=blockSignals)
		if operator != qshot.NO_VALUE:
			self.is_not = operator=='is_not'
			self.operatorButton.setChecked(operator=='is_not')
			self.operatorButton.setShit()


	def setStatus(self, status, blockSignals=False, setClearButton=True):
		self.status_combo.setValues2(status, blockSignals=blockSignals)
		if setClearButton:
			self.setClearButtonVisibility()

	def status(self):
		value = self.status_combo.getCheckedData()
		if value is None:
			value = []
		return value


	def setOperator(self, *x): # hnggh, rename this method, or merge with setValues
		self.__debug('')
		self.is_not = self.operatorButton.isChecked()
		self.operatorButton.setShit()
		self.operatorButton.repaint()
		self.task_filters_changed.emit()


	def setClearButtonVisibility(self, *x):
		self.__debug('')
		if self.isActive():
			self.clearButton.show()
		else:
			self.clearButton.hide()


	def _buildStatusCombo(self, step):
		self.__debug('')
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


		if step not in ('xsheet','editorial','convert'):
			i = 0
			#statuses.insert(i, Bobby('')); i+= 1
			statuses.insert(i, Bobby('Not started')); i+= 1
			statuses.insert(i, Bobby('Working'));     i+= 1
			statuses.insert(i, Bobby('Work/Apr'));   i+= 1
			statuses.insert(i, Bobby('Approval'));    i+= 1
			statuses.insert(i, Bobby('Not Final'));   i+= 1
			statuses.insert(i, Bobby('Apr/Final'));  i+= 1
			statuses.insert(i, Bobby(''))
			#statuses[0].icon = None
			statuses[i].icon = None

		if self.useBoringCombo:
			combo = combos.EntityCombo2(self, statuses, 'code')
			combo.signal_combo_changed.connect(
			    lambda thing: self._on_something_selected('status', thing))
		else:
			combo = qshot.gui.widgets.statusCombo.IconCheckBoxCombo(self, statuses)
			combo.finishedEditing.connect(
				        lambda *x: self.task_filters_changed.emit())
		combo.setMinimumWidth(40)
		combo.view().setMinimumWidth(140)
		combo.view().setMinimumHeight(len(statuses)*16)
		combo.setEnabled(len(statuses)>0)
		return combo

	if CONFIG.LAZY_ARTIST_COMBOS:
		def _buildArtistCombo(self, step):
			users = self.users
			combo = combos.ArtistCombo(self)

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
		def _buildArtistCombo(self, step):
			self.__debug('')
			users = self.users
			if step=='breakdown':
				users = []
				for i in range(1,40):
					day = 'Day %i' % i
					users.append({'code':day, 'name':day, 'shortname':day, 'id':day, 'icon':''})

			combo = combos.ArtistCombo(self, users)
			combo.ARTISTS = self.users

			combo.setEnabled(len(users)>0)
			combo.setMinimumWidth(60)
			combo.setMaxVisibleItems(40)
			combo.setFocusPolicy(Qt.NoFocus)

			combo.signal_combo_changed.connect(
				lambda *x: self.task_filters_changed.emit())
			combo.signal_combo_changed.connect(
				lambda thing: self._on_something_selected('artist', thing))
			return combo


	def _on_something_selected(self, what, thing):
		self.__debug('')
		try:
			self.signal_something_changed2.emit(what, self.step, thing)
		except Exception as err:
			print 'Missing signal: TaskFilterRow.signal_something_changed2'


class MatchOptions(QtGui.QWidget):
	signal_matchOptionsChanged = QtCore.Signal()
	def __init__(self, parent=None):
		super(MatchOptions, self).__init__(parent)
		self.verticalLayout = QtGui.QVBoxLayout(self)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.verticalLayout.addLayout(self.horizontalLayout_2)

		self.label_2 = QtGui.QLabel(self)
		self.label_2.setText("Match:")
		self.verticalLayout.addWidget(self.label_2)

		self.rb_groupOperator_all = QtGui.QRadioButton(self)
		self.rb_groupOperator_all.setChecked(True)

		self.horizontalLayout_2.addWidget(self.rb_groupOperator_all)
		self.rb_groupOperator_any = QtGui.QRadioButton(self)

		self.horizontalLayout_2.addWidget(self.rb_groupOperator_any)
		self.combo_comparison = QtGui.QComboBox(self)

		self.combo_comparison.addItem('Status is')
		self.combo_comparison.addItem('Status is not')
		self.horizontalLayout_2.addWidget(self.combo_comparison)

		self.rb_groupOperator_all.setText("All")
		self.rb_groupOperator_all.setStatusTip('Find items matching ALL of the selected statuses')
		self.rb_groupOperator_all.setToolTip(("Find items matching ALL of the selected statuses. "
		                              "For example, if you search for items with Anim <i>On Hold</i> "
		                              "and Light <i>In Progress</i>, you will only those "
		                              "where both tasks have the selected statuses."))


		self.rb_groupOperator_any.setText("Any")
		self.rb_groupOperator_any.setStatusTip('Find items matching ANY of the selected statuses')
		self.rb_groupOperator_any.setToolTip(("Find items matching ANY of the selected statuses. "
		                              "For example, if you search for items with Anim <i>On Hold</i> "
		                              "and Light <i>In Progress</i>, you will get all items where "
		                              "Anim is <i>On Hold</i>, as well as those where Light is "
		                              "<i>In Progress</i>, regardless of what the other task's status is"))

		self.combo_comparison.setToolTip("<b>is:</b> Find items matching the selected statuses. <br><b>is not:</b>  Find items NOT matching selected boxes.")
		self.combo_comparison.setStatusTip("IS: Find items matching the selected statuses. IS NOT: Find items NOT matching selected boxes.")

		self.rb_groupOperator_all.clicked.connect(lambda *x: self.signal_matchOptionsChanged.emit())
		self.rb_groupOperator_any.clicked.connect(lambda *x: self.signal_matchOptionsChanged.emit())
		self.combo_comparison.currentIndexChanged.connect(lambda *x: self.signal_matchOptionsChanged.emit())

	def groupOperator(self):
		return ['any','all'][self.rb_groupOperator_all.isChecked()]

	def setGroupOperator(self, value):
		if value=='all':
			self.rb_groupOperator_all.setChecked(True)
		elif value=='any':
			self.rb_groupOperator_any.setChecked(True)
		else:
			raise qshot.ArgumentError('setGroupOperator: %s'%value)

	def clauseOperator(self):
		value = qth.getValue(self.combo_comparison)
		return ['is','is_not'][value=='Status is']

	def setClauseOperator(self, value, blockSignals=True):
		if value in ('is','Status is'):
			qth.setComboValue(self.combo_comparison, 0, blockSignals)
		else:
			qth.setComboValue(self.combo_comparison, 1, blockSignals)



if __name__ == '__main__':
	from qshot.qgrid._dependencies.window2 import launch
	launch(TaskFilters, None, entity_type='Shot', steps=None,
	       projectname='pelle2', dark=True, useBoringCombo=True)
	#TaskFilters(None, 'Shot', None, ('x', '23ije'), 'pelle2').show()