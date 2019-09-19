import os, time
import qshot
from qshot.qt import QtGui, QtCore, Qt, NoCrashThread
import qshot.loggers2 as loggers
import qshot._timing
import qshot.icons2 as qicons2
import qshot.config as CONFIG
import qshot.loggers2
import qshot.api as api
import qshot.config.tasks as config_tasks
import qshot.qt.qthelpers as qth
import qshot.gui.widgets as qswidgets
import qshot.qt.widgets.checkBoxCombo as checkBoxCombo
import qshot.gui.widgets.statusCombo as statusCombo
import sidebar_box2 as box
import sidebar_widgets as sbwidgets
import sidebar_comborow as comborow

LABEL_WIDTH = 65 # move to config
SHOW_COMBO_COMPARISION = False # deprectaed is/is_not combo

class UsersPerStepThread(NoCrashThread):
	gotit = QtCore.pyqtSignal(dict)

	def __init__(self, parent, entity_type, project_id):
		super(UsersPerStepThread, self).__init__(parent)
		self.entity_type = entity_type
		self.project_id = project_id

	def run(self):
		users = api.requests.get_user_task_count_by_step(self.entity_type,
		                                                 self.project_id,
		                                                 scoped_session=True)
		self.gotit.emit(users)

class TaskFilters(QtGui.QWidget):
	taskfilters_changed = QtCore.pyqtSignal()

	_log = loggers.getLogger('qshot.SIDEBAR.TaskFilters')

	def __init__(self, parent, entity_type, steps, project='',
	             useBoringCombo=False, lazy=False, objectName='', appPrefsPassToBox=None):
		super(TaskFilters, self).__init__(parent)
		self.DICT = self.__dict__
		self._log.debug('')
		assert isinstance(entity_type, basestring)
		if steps:
			assert isinstance(steps, list)
		assert not isinstance(project, basestring)
		assert isinstance(useBoringCombo, bool)
		assert isinstance(lazy, bool)
		assert isinstance(objectName, basestring)
		assert isinstance(appPrefsPassToBox, dict)

		QtGui.setObjectName2018(self, objectName)
		if entity_type=='Version':
			entity_type = 'Shot'
		self.project = project
		self.entity_type = entity_type
		self.steps = steps or self.getSteps()
		self.useBoringCombo = useBoringCombo # deprecated
		self._appPrefsPassToBox = appPrefsPassToBox
		self.rows = {}

		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.setContentsMargins(0,5,0,5) # ltrb
		self.setContentsMargins(0,9,0,9) # ltrb

		if not lazy:
			self.buildBox()

		if not os.getenv('QSHOT_SQLITE'):
			self._userQueryThread = UsersPerStepThread(self, self.entity_type,
				                                       self.project['id'])
			self._userQueryThread.gotit.connect(self._lazyLoad_userCombos)
			self._userQueryThread.startOrRun()

	def _lazyLoad_userCombos(self, data):
		for step, users in data.items():
			if users and step in self.rows:
				combo = self.rows[step].artist_combo
				combo.add_items(data[step],
			                    display_key = 'shortname',
			                    first_empty=True)
				combo.setEnabled(True)

	def buildBox(self):
		self._log.nag('')
		tm = time.time()
		for step in self.steps:
			if self.project['code']=='solan2' \
			   and step in ('animatic','resize','denoise'): # dbconfig
				continue
			if (self.project['code']=='sabeltann'
			    and step in ('animatic', 'editorial')):
				continue # dbconfig
			if (self.project['code']=='knerten5'
			    and step in ('animatic', 'editorial', 'slap')):
				continue # dbconfig
			if self.project['code']=='elias' and step == ('animatic'):
				continue # dbconfig
			if 'knerten' in self.project['code'] and step in ('animatic','shoot','layout'):
				continue # dbconfig

			row = TaskFilterRow(self, 'Shot', step, self.project['code'], users = [],
			                    parentName = self.objectName(),
		                        useBoringCombo = self.useBoringCombo)
			self.mainLayout.addWidget(row)
			self.rows[step] = row

			row.task_filters_changed.connect(lambda *x: self._emit_changed())

		tm, msg = qshot._timing._timing_message('build_taskfilters',
		                                        self.objectName(), 'build rows', tm)
		self._log.info(msg)
		# add match options - all/any, is/is_not
		self._MatchOptions = _MatchOptions(self)
		self.mainLayout.addWidget(self._MatchOptions)
		self._MatchOptions.signal_matchOptionsChanged.connect(lambda *x: self._emit_changed())

		if qshot.DEV and qshot.debug.sidebarBoxes_saveRestoreButtons:
			self.debugWidget = sbwidgets.DebugWidget(self)
			self.mainLayout.addWidget(self.debugWidget)

	def setValues(self, step, user, status):
		self._log.debug('')
		self.rows[step].setStatus(status)

	def setValues2(self, values):
		"""New style: Takes a dict of {step: {enabled: True/False,
		                                      users: [str, str, str],
		                                      status: [str, str, str],
		                                      operator: is/is_not}
		NO IT DOESNT, BITCH
		"""
		qshot.RAISE_HELL('TaskFilters.setValues2()')

	def clear_selection(self, blockSignals=False):
		qshot.RAISE_HELL('clearSelection')
		self._log.debug('')
		for row in self.rows.values():
			row.artist_combo.set_value('', blockSignals=True)
			row.status_combo._setCheckboxComboValues('', blockSignals=True)
			row.clearButton.hide()
		if not blockSignals:
			self._emit_changed()
	clear = clear_selection

	def clearTaskFiltersCollection(self, blockSignals=True):
		self._log.debug('')
		for row in self.rows.values():
			row.artist_combo.set_value('', blockSignals=True)
			row.status_combo._setCheckboxComboValues('', blockSignals=True)
			row.clearButton.hide()
		if not blockSignals:
			self._emit_changed()

	def _emit_changed(self): # decrepating, this has no args
		self._log.debug('')
		self.taskfilters_changed.emit()

	def _emit_changed_with_args(self, what, step, data):
		self.signal_something_changed2.emit(what, step, data)

	def getCondition(self, caller='?', newStyleBitch=False):
		self._log.nag('Get task condition - called from %s' % caller)
		values = []
		operator = ['any','all'][self._MatchOptions.rb_groupOperator_all.isChecked()]
		if SHOW_COMBO_COMPARISION:
			clause_operator = self._MatchOptions.combo_comparison.currentText()
			clause_operator = ['is_not','is'][clause_operator=='Status is']
		else:
			clause_operator = 'is'

		guishit = {
	        'group_operator': operator,
	        'clauses': []
	    }
		if SHOW_COMBO_COMPARISION:
			guishit['clause_operator'] = clause_operator,

		conditions = []
		for step, row in self.rows.items():
			condition = []
			ass = row.artist_combo.get_value()
			status = row.status_combo.getCheckedData(key='code')
			status_operator = [clause_operator, 'is_not'][row.is_not is True]
			guishit['clauses'].append({'step': str(step),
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
			        ['project_id', 'is', self.project['id']],
			        ['link_type',  'is', self.entity_type]])
				conditions.append({
			        'operator': 'and',
			        'conditions': condition})

		result = {}
		if conditions:
			self._log.debug('Task condition %s' % str(condition).replace(' ','').replace('operator','o').replace('conditions', 'c'))
			# operator is OR, since we're looking for entities whose tasks
			# have value A or B or C etc
			result = {
			    'join_path': 'tasks.Task',
		        'operator': operator,
		        'conditions': conditions}
		if newStyleBitch:
			result['gui'] = guishit
		return result

	def hasFilters(self):
		return len(self.getCondition('has_filters'))>0

	def getSettings(self):
		qshot.RAISE_HELL('TaskFilters.getSettings')

	def getSteps(self):
		return config_tasks.get_steps(self.entity_type, self.project['code'])

	def _getSettingsData(self):
		self._log.nag('Get prefs on %s' % self)
		settings = self.getCondition(newStyleBitch=True)
		return settings['gui']

	def appPrefs_boxApplyState(self, settings=None, blockSignals=True): # TaskFilters
		if not settings:
			settings = self._appPrefsPassToBox
		else:
			self._appPrefsPassToBox = settings

		if 'clause_operator' in settings and hasattr(self._MatchOptions, 'setClauseOperator'):
			self._MatchOptions.setClauseOperator(settings['clause_operator'])
		if 'group_operator' in settings:
			self._MatchOptions.setGroupOperator(settings['group_operator'])
		if 'clauses' in settings:
			for clause in settings['clauses']:
				widget = self.rows.get(clause['step'])
				if widget:
					widget.setValues(status = clause.get('status'),
						             artist = clause.get('user'),
						             operator = clause['operator'])
	def _hackSaveJustThisBox(self):
		self._appPrefsPassToBox = self.getBoxSettings()


class _ClearButton(QtGui.QPushButton):
	_log = loggers.getLogger('sidebar._ClearButton')
	def __init__(self, parent):
		super(_ClearButton, self).__init__(parent)
		self._log.nag2('')
		self.setMouseTracking(True)
		self.setText('x')

	def enterEvent(self, event):
		self._log.nag2('')
		self.setStyleSheet('color:orange')

	def leaveEvent(self, event):
		self._log.nag2('')
		self.setStyleSheet('')


class TaskFilterRow(QtGui.QWidget):
	_log = loggers.getLogger('qshot.SIDEBAR.TaskFilterRow')
	task_filters_changed = QtCore.pyqtSignal() # decrepating

	def __init__(self, parent, entity_type, step, projectname, users,
	             useBoringCombo=False, lazy=False, parentName=''):
		super(TaskFilterRow, self).__init__(parent)
		self._log.nag('')
		self.DICT = self.__dict__
		self.entity_type = entity_type
		self.step = step
		self.projectname = projectname
		self.users = users
		self.useBoringCombo = useBoringCombo
		self.current_status_values = None
		self.is_not = False
		self.setMouseTracking(True)
		QtGui.setObjectName2018(self, parentName+'/row-%s' % step)
		##self.setToolTip(step.name)
		self.setStatusTip(step.name)

		self.buildBox()

	def buildBox(self):
		self._log.nag2('')
		objectName = self.objectName()
		layout = QtGui.QHBoxLayout(self)
		layout.setMargin(0)
		layout.setSpacing(0)
		self.setContentsMargins(0,0,0,0)

		# step icon
		self.icon = QtGui.QLabel(self)
		self.icon.setFixedSize(16, 14)

		img = config_tasks.get_step_icon(self.step).getQPixmap()
		self.icon.setPixmap(self.step.icon.QPixmap)
		layout.addWidget(self.icon)

		# step label
		self.label = comborow.SecretClickLabel(self, parentName=objectName)
		if hasattr(self.step, 'shortname'):
			self.label.setText('%s  '% self.step.shortname)
		else:
			if self.step.lower()=='qvisten_build':
				self.label.setText('Q Build')
			elif self.step.lower()=='pedri_build':
				self.label.setText('P Build')
			else:
				#self.label.setText('%s  '% self.step.capitalize().replace('_',' '))
				self.label.setText('%s  '% self.step.name)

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
		self.clearButton = comborow.SearchShatButt(self)
		self.clearButton.hide()
		self.clearButton.clicked.connect(self.clearSelection)

		# operator button ( is / is_not )
		self.operatorButton = comborow.OperatorButton(self)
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
		self._log.debug('')
		self.artist_combo.blockSignals(True)
		self.artist_combo.setCurrentIndex(0)
		self.artist_combo.blockSignals(False)
		self.status_combo.blockSignals(True)
		self.status_combo._setCheckboxComboValues([], blockSignals=True, hidePopup=None)
		self.status_combo.blockSignals(True)
		self.clearButton.hide()
		self.task_filters_changed.emit()

	def setValues(self, artist=qshot._NO_VALUE, status=qshot._NO_VALUE,
	              operator=qshot._NO_VALUE,
	              setClearButton=True, blockSignals=True, **swallow):
		self._log.nag('')
		if artist != qshot._NO_VALUE:
			if isinstance(artist, dict):
				artist_text = artist['shortname']
			elif isinstance(artist, basestring) and artist:
				print 'ERROR: ARtsist should be dict, not string'
				artist_text = artist
			else:
				artist_text = ''
			qth.setComboValue(self.artist_combo, artist_text, blockSignals, addMissing=True)

		if status != qshot._NO_VALUE:
			status = status or ''
			self.status_combo._setCheckboxComboValues(status, blockSignals=blockSignals)
		if operator != qshot._NO_VALUE:
			self.is_not = operator=='is_not'
			self.operatorButton.setChecked(operator=='is_not')
			self.operatorButton.setShit()

	def setStatus(self, status, blockSignals=False, setClearButton=True):
		self.status_combo._setCheckboxComboValues(status, blockSignals=blockSignals)
		if setClearButton:
			self.setClearButtonVisibility()

	def status(self):
		value = self.status_combo.getCheckedData()
		if value is None:
			value = []
		return value

	def setOperator(self, *x): # hnggh, rename this method, or merge with setValues
		self._log.debug('')
		self.is_not = self.operatorButton.isChecked()
		self.operatorButton.setShit()
		self.operatorButton.repaint()
		self.task_filters_changed.emit()

	def setClearButtonVisibility(self, *x):
		self._log.debug('')
		if self.isActive():
			self.clearButton.show()
		else:
			self.clearButton.hide()

	def _buildStatusCombo(self, step):
		combo = TaskStatusCombo(self, self.projectname, step)
		combo.finishedEditing.connect(lambda *x: self.task_filters_changed.emit())
		combo.setMinimumWidth(40)
		return combo

	def _buildArtistCombo(self, step):
		users = self.users
		combo = qswidgets.ArtistCombo(self)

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
		self.artist_combo._addItems(users, display_key='shortname')
		self.users = users
		self.artist_combo.ARTISTS = users
		self.artist_combo.setEnabled(len(users)>0)

	def _on_something_selected(self, what, thing):
		self._log.debug('')
		try:
			self.signal_something_changed2.emit(what, self.step, thing)
		except Exception as err:
			print 'Missing signal: TaskFilterRow.signal_something_changed2'


class TaskStatusCombo(qshot.gui.widgets.statusCombo.IconCheckBoxCombo):
	_log = loggers.getLogger('qshot.SIDEBAR.TaskStatusCombo')

	def __init__(self, parent, projectname, step):
		self.statuses = config_tasks.get_statuses('Task', projectname, step)
		statusGroups = config_tasks.get_status_groups()
		self.statusGroups = dict(x for x in statusGroups)
		self.statusGroupNames = [statusGroup[0] for statusGroup in statusGroups]

		statuses = self.statuses[:]
		if step not in ('xsheet', 'editorial', 'convert'): # dbconfig
			i = 0
			shortcuts = [{'code': x, 'name':x} for x in self.statusGroupNames]
			shortcuts = checkBoxCombo.makeComboEntries(shortcuts,
			                                           icon = qicons2.arrow.thin_right_8,
			                                           checkable=False, heyBobby='2-osk')
			for i, shrt in enumerate(shortcuts):
				statuses.insert(i, shrt)
				i+= 1
			statuses.insert(i, None)

		super(TaskStatusCombo, self).__init__(parent, statuses, showText=False)
		self.view().setMinimumWidth(140)
		self.view().setMinimumHeight(len(statuses)*16)
		self.setEnabled(len(self.statuses)>0)

	def onClicked(self, index, caller=''):
		self._log.debug('')
		rowNum = index.row()
		item = self.children[rowNum]

		text = item.text()
		if text in self.statusGroups:
			statusesByName = dict((st.name, st) for st in self.statusGroups[text])
			self._setCheckedFromShortCuts(text, 'in', statusesByName)
		else:
			super(TaskStatusCombo, self).onClicked(index, caller)

	def _setCheckedFromShortCuts(self, what, operator, selectStatuses):
		logmsg = "_setCheckedFromShortCuts('%s', '%s', <%i statuses>" % (what, operator, len(selectStatuses))
		self._log.info(logmsg)

		for it in self.children:
			itemText = it.text()
			if itemText:
				if itemText==what:
					# This is the shortcut user just clicked
					self._log.debug("Set '%s' shortcut item to checked" % itemText)
					it.setData(Qt.Checked, Qt.CheckStateRole)
				elif (itemText not in self.statusGroupNames
					   and ((operator =='in' and itemText in selectStatuses)\
					        or (operator =='not_in' and itemText not in selectStatuses))):
					self._log.nag("Set '%s' item to checked" % itemText)
					it.setData(Qt.Checked, Qt.CheckStateRole)
				else:
					self._log.nag2("Set '%s' item to unchecked" % itemText)
					it.setData(Qt.Unchecked, Qt.CheckStateRole)

		self._setCheckboxComboValues(self.getCheckedItems(),
		                             blockSignals=False, setCheckState=False)
	##def _setCheckboxComboValues(self, items, blockSignals, hidePopup=False, setCheckState=True):
	##	super(TaskStatusCombo, self)._setCheckboxComboValues(items, blockSignals, hidePopup, setCheckState)
	##	self.lineEdit().showText = len(items)==1

	def getCheckedItems(self):
		items = super(TaskStatusCombo, self).getCheckedItems()
		items = [it for it in items if it.text() not in self.statusGroupNames]
		return items

class _MatchOptions(QtGui.QWidget):
	signal_matchOptionsChanged = QtCore.Signal()

	def __init__(self, parent):
		assert parent is not None
		super(_MatchOptions, self).__init__(parent)
		self.verticalLayout = QtGui.QVBoxLayout(self)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.verticalLayout.addLayout(self.horizontalLayout_2)

		self.label_2 = QtGui.QLabel(self)
		self.label_2.setText("Match Status:")
		self.horizontalLayout_2.addWidget(self.label_2)

		self.rb_groupOperator_all = QtGui.QRadioButton(self)
		self.rb_groupOperator_all.setChecked(True)

		self.horizontalLayout_2.addWidget(self.rb_groupOperator_all)
		self.rb_groupOperator_any = QtGui.QRadioButton(self)

		self.horizontalLayout_2.addWidget(self.rb_groupOperator_any)

		if SHOW_COMBO_COMPARISION:
			self.combo_comparison = QtGui.QComboBox(self)
			self.combo_comparison.addItem('Status is')
			self.combo_comparison.addItem('Status is not')
			self.horizontalLayout_2.addWidget(self.combo_comparison)
		else:
			self.horizontalLayout_2.addItem(QtGui.QSpacerItem(1, 1,
			        QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed))

		self.rb_groupOperator_all.setText("All")
		self.rb_groupOperator_all.setStatusTip('Find items matching ALL of the selected statuses')
		self.rb_groupOperator_all.setToolTip(("Find items matching ALL of the selected statuses. "
		                                      "For example, if you search for items with Anim <i>On Hold</i> "
		                                      "and Light <i>In Progress</i>, you will only get those "
		                                      "where both tasks have the selected statuses."))


		self.rb_groupOperator_any.setText("Any")
		self.rb_groupOperator_any.setStatusTip('Find items matching ANY of the selected statuses')
		self.rb_groupOperator_any.setToolTip(("Find items matching ANY of the selected statuses. "
		                                      "For example, if you search for items with Anim <i>On Hold</i> "
		                                      "and Light <i>In Progress</i>, you will get all items where "
		                                      "Anim is <i>On Hold</i>, as well as those where Light is "
		                                      "<i>In Progress</i>, regardless of what the other task's status is"))

		if SHOW_COMBO_COMPARISION:
			self.combo_comparison.setToolTip("<b>is:</b> Find items matching the selected statuses. <br><b>is not:</b>  Find items NOT matching selected boxes.")
			self.combo_comparison.setStatusTip("IS: Find items matching the selected statuses. IS NOT: Find items NOT matching selected boxes.")

		self.rb_groupOperator_all.clicked.connect(lambda *x: self.signal_matchOptionsChanged.emit())
		self.rb_groupOperator_any.clicked.connect(lambda *x: self.signal_matchOptionsChanged.emit())
		if SHOW_COMBO_COMPARISION:
			self.combo_comparison.currentIndexChanged.connect(lambda *x: self.signal_matchOptionsChanged.emit())

	def groupOperator(self):
		return ['any','all'][self.rb_groupOperator_all.isChecked()]

	def setGroupOperator(self, value):
		if value=='all':
			self.rb_groupOperator_all.setChecked(True)
		elif value=='any':
			self.rb_groupOperator_any.setChecked(True)
		else:
			raise qshot.exc.ArgumentError('setGroupOperator: %s'%value)

	if SHOW_COMBO_COMPARISION:
		def clauseOperator(self):
			value = qth.getValue(self.combo_comparison)
			return ['is','is_not'][value=='Status is']

		def setClauseOperator(self, value, blockSignals=True):
			if value in ('is','Status is'):
				qth.setComboValue(self.combo_comparison, 0, blockSignals)
			else:
				qth.setComboValue(self.combo_comparison, 1, blockSignals)



if __name__ == '__main__':
	from qshot.qt.launch import launch
	launch(TaskFilters, None, entity_type='Shot', steps=None,
	       projectname='pelle2', dark=True, useBoringCombo=True)
	#TaskFilters(None, 'Shot', None, ('x', '23ije'), 'pelle2').show()
