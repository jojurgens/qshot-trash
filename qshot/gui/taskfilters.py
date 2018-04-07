import os, time
import qshot
from qshot.qt import QtGui, QtCore, Qt, NoCrashThread
import qshot.loggers as loggers
import qshot.icons2 as qicons2
import qshot.config as CONFIG
import qshot.loggers
import qshot.config_tasks as config_tasks
import qshot.qt.qthelpers as qth
import qshot.gui.widgets as widgets
import qshot.gui.pages.filterwidgets as filterwidgets
import qshot.gui.pages.sidebar_box2 as box
import qshot.gui.pages.sidebar_widgets as sbwidgets
import qshot.gui.widgets.combos as combos
import qshot.gui.widgets.statusCombo as statusCombo
from qshot._timing import print_timing2 as PRTIME

LABEL_WIDTH = 65 # move to config
SHOW_COMBO_COMPARISION = False # deprectaed is/is_not combo

class UsersPerStepThread(NoCrashThread):
	gotit = QtCore.pyqtSignal(dict)

	def __init__(self, parent, entity_type, projectname):
		super(UsersPerStepThread, self).__init__(parent)
		self.entity_type = entity_type
		self.projectname = projectname

	def run(self):
		import qshot.api as api
		shit = api.task.get_user_task_count_by_step(self.entity_type,
		                                            self.projectname,
		                                            scoped_session=True)
		self.gotit.emit(shit)


class TaskFilters(QtGui.QWidget):
	taskfilters_changed = QtCore.pyqtSignal() # decrepating

	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('TaskFilters')

	def __init__(self, parent, entity_type, steps, projectname='',
	             useBoringCombo=False, lazy=False, objectName=''):
		super(TaskFilters, self).__init__(parent)
		self.DICT = self.__dict__
		self._debug('')
		assert isinstance(entity_type, basestring)
		if steps:
			assert isinstance(steps, list)
		assert isinstance(projectname, basestring)
		assert isinstance(useBoringCombo, bool)
		assert isinstance(lazy, bool)
		assert isinstance(objectName, basestring)
		self.setObjectName(objectName)

		if entity_type=='Version':
			entity_type = 'Shot'

		self.projectname = projectname
		self.entity_type = entity_type
		self.steps = steps or self.getSteps()
		self.useBoringCombo = useBoringCombo # deprecated
		self.rows = {}

		layout = QtGui.QVBoxLayout(self)
		layout.setContentsMargins(0,5,0,5) # ltrb
		self.setContentsMargins(0,9,0,9) # ltrb

		if not lazy:
			self.buildBox()

	def _get_things_from_db(self):
		self._userQueryThread = UsersPerStepThread(self, self.entity_type, self.projectname)
		self._userQueryThread.startOrRun(checkSqlite=True)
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

	def buildBox(self):
		self._debug2('')
##		if not CONFIG.LAZY_ARTIST_COMBOS:
##		self.users_per_step = self._get_things_from_db()
		tm = time.time()
		for step in self.steps:
			if self.projectname=='solan2' \
			   and step in ('animatic','resize','denoise'): # dbconfig
				continue
			if self.projectname=='elias' and step == ('animatic'):
				continue # dbconfig
			if self.projectname=='knerten4' and step in ('animatic','shoot'):
				continue # dbconfig

			row = TaskFilterRow(self, 'Shot', step, self.projectname,
		                        users = [],
		                        useBoringCombo = self.useBoringCombo)
			self.layout().addWidget(row)
			self.rows[step] = row

			row.task_filters_changed.connect(lambda *x: self._emit_changed())
##			row.signal_something_changed2.connect(self._emit_changed_with_args)

		PRTIME('build_taskfilters', self.objectName(),
		       'build rows', tm)

		# add match options - all/any, is/is_not
		self._MatchOptions = _MatchOptions(self)
		self.layout().addWidget(self._MatchOptions)
		self._MatchOptions.signal_matchOptionsChanged.connect(lambda *x: self._emit_changed())

		self.applySettings()

##		if 'qshot-dev' in __file__:
##			butt1 = QtGui.QPushButton('Save Settings')
##			butt1.clicked.connect(lambda *x: self.saveSettings())
##			self.layout().addWidget(butt1)
##
##			butt2 = QtGui.QPushButton('Apply Settings')
##			butt2.clicked.connect(lambda *x: self.applySettings())
##			self.layout().addWidget(butt2)


	def setValues(self, step, user, status):
		self._debug('')
		self.rows[step].setStatus(status)

	def setValues2(self, values):
		"""New style: Takes a dict of {step: {enabled: True/False,
		                                      users: [str, str, str],
		                                      status: [str, str, str],
		                                      operator: is/is_not}
		NO IT DOESNT, BITCH
		"""
		self._debug('')
		self


	def clear_selection(self, blockSignals=False):
		self._debug('')
		for row in self.rows.values():
			row.artist_combo.set_value('', blockSignals=True)
			row.status_combo.setValues3('', blockSignals=True)
			row.clearButton.hide()
		if not blockSignals:
			self._emit_changed()


	def clear(self, blockSignals=True):
		self._debug('')
		for row in self.rows.values():
			row.artist_combo.set_value('', blockSignals=True)
			row.status_combo.set_value('', blockSignals=True)
			row.clearButton.hide()
		if not blockSignals:
			self._emit_changed()


	def _emit_changed(self): # decrepating, this has no args
		self._debug('')
		self.taskfilters_changed.emit()


	def _emit_changed_with_args(self, what, step, data):
		self.signal_something_changed2.emit(what, step, data)


	def getCondition(self, caller='?', newStyleBitch=False):
		# NOTE: shot_sidebar.SideBar.get_filters may change the group operator
		# if Solan QuickFilters are being used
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
			    'join_path': 'tasks.Task',
		        'operator': operator,
		        'conditions': conditions}
		if newStyleBitch:
			result['gui'] = guishit
		return result

	def hasFilters(self):
		return len(self.getCondition('has_filters'))>0

	@qshot.swallow
	def getSettings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		#qsettings.setValue('widgets///'+self.objectName(), {})
		values = qsettings.value('widgets///'+self.objectName(), {})

		for k,v in values.items():
			values[str(k)] = v # wtf
		return values

	def getSteps(self):
		return config_tasks.get_steps3(self.entity_type, self.projectname)

	def boxState(self): # TaskFilters
		settings = self.getCondition(newStyleBitch=True)
		return settings['gui']

	#@qshot.swallow
	def applySettings(self, settings=None): # TaskFilters
		tm = time.time()
		settings = settings or self.getSettings()
		if 'clause_operator' in settings and hasattr(self._MatchOptions, 'setClauseOperator'):
			self._MatchOptions.setClauseOperator(settings['clause_operator'])
		if 'group_operator' in settings:
			self._MatchOptions.setGroupOperator(settings['group_operator'])
		if 'clauses' in settings:
			for clause in settings['clauses']:
				widget = self.rows.get(clause['step'])
				if widget:
					widget.setValues(status = clause['status'],
						             artist = clause['user'],
						             operator = clause['operator'])
		PRTIME('build_taskfilters', self.objectName(),
		       'applySettings', tm)


class _ClearButton(QtGui.QPushButton):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar._ClearButton')
	def __init__(self, parent):
		super(_ClearButton, self).__init__(parent)
		self._debug3('')
		self.setMouseTracking(True)
		self.setText('x')

	def enterEvent(self, event):
		self._debug3('')
		self.setStyleSheet('color:orange')

	def leaveEvent(self, event):
		self._debug3('')
		self.setStyleSheet('')
class TaskFilterRow(QtGui.QWidget):
	_debug = loggers.register_logger('Sidebar.TaskFilterRow').debug

	task_filters_changed = QtCore.pyqtSignal() # decrepating


	def __init__(self, parent, entity_type, step, projectname, users,
	             useBoringCombo=False, lazy=False):
		super(TaskFilterRow, self).__init__(parent)
		self._debug('')
		self.DICT = self.__dict__
		self.entity_type = entity_type
		self.step = step
		self.projectname = projectname
		self.users = users
		self.useBoringCombo = useBoringCombo
		self.current_status_values = None
		self.is_not = False
		self.setMouseTracking(True)
		self.buildBox()
##		try:
		self.setToolTip(step.name)
		self.setStatusTip(step.name)
##		except:
##			self.setToolTip(step)
##			self.setStatusTip(step)

	def buildBox(self):
		self._debug('')
		layout = QtGui.QHBoxLayout(self)
		layout.setMargin(0)
		layout.setSpacing(0)
		self.setContentsMargins(0,0,0,0)

		# step icon
		self.icon = QtGui.QLabel(self)
		self.icon.setFixedSize(16, 14)
		#if self.step.lower() not in ('pedri_build','qvisten_build'):

		img = config_tasks.get_step_icon(self.step).getQPixmap()
		self.icon.setPixmap(self.step.icon.QPixmap)
		layout.addWidget(self.icon)

		# step label
		self.label = filterwidgets.SecretClickLabel(self)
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
		self.clearButton = filterwidgets.SearchShatButt(self)
		self.clearButton.hide()
		self.clearButton.clicked.connect(self.clearSelection)

		# operator button ( is / is_not )
		self.operatorButton = filterwidgets.OperatorButton(self)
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
		self._debug('')
		self.artist_combo.blockSignals(True)
		self.artist_combo.setCurrentIndex(0)
		self.artist_combo.blockSignals(False)
		self.status_combo.blockSignals(True)
		self.status_combo.setValues3([], blockSignals=True, hidePopup=None)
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
			self.status_combo.setValues3(status, blockSignals=blockSignals)
		if operator != qshot.NO_VALUE:
			self.is_not = operator=='is_not'
			self.operatorButton.setChecked(operator=='is_not')
			self.operatorButton.setShit()


	def setStatus(self, status, blockSignals=False, setClearButton=True):
		self.status_combo.setValues3(status, blockSignals=blockSignals)
		if setClearButton:
			self.setClearButtonVisibility()


	def status(self):
		value = self.status_combo.getCheckedData()
		if value is None:
			value = []
		return value


	def setOperator(self, *x): # hnggh, rename this method, or merge with setValues
		self._debug('')
		self.is_not = self.operatorButton.isChecked()
		self.operatorButton.setShit()
		self.operatorButton.repaint()
		self.task_filters_changed.emit()


	def setClearButtonVisibility(self, *x):
		self._debug('')
		if self.isActive():
			self.clearButton.show()
		else:
			self.clearButton.hide()


	def _buildStatusCombo(self, step):
		self._debug('')
		combo = StatusCombo(self, self.projectname, step)
		combo.finishedEditing.connect(lambda *x: self.task_filters_changed.emit())
		combo.setMinimumWidth(40)
		return combo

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
		self.artist_combo._addItems(users, display_key='shortname')
		self.users = users
		self.artist_combo.ARTISTS = users
		self.artist_combo.setEnabled(len(users)>0)


	def _on_something_selected(self, what, thing):
		self._debug('')
		try:
			self.signal_something_changed2.emit(what, self.step, thing)
		except Exception as err:
			print 'Missing signal: TaskFilterRow.signal_something_changed2'


class StatusCombo(qshot.gui.widgets.statusCombo.IconCheckBoxCombo):

	shortcuts = ('Not started', 'Working', 'Approval',
	             'Work/Approval', 'Work/Apr/Done',
	             'Apr/Done', 'Not Done', 'Done')
	def __init__(self, parent, projectname, step):
		self.statuses = config_tasks.get_statuses('Task', projectname, step)
		statuses = self.statuses[:]

		class Bobby:
			silly_billy = True
			def __init__(self, name):
				self.name = name
				self.code = name
				self.icon = qicons2.arrow.thin_right_8
				self.checkBox = False

			def __getitem__(self, key):
				return self.__dict__[key]

		if step not in ('xsheet','editorial','convert'): # dbconfig
			i = 0
			for shrt in self.shortcuts:
				statuses.insert(i, Bobby(shrt)); i+= 1
			statuses.insert(i, None)

		super(StatusCombo, self).__init__(parent, statuses)

		self.view().setMinimumWidth(140)
		self.view().setMinimumHeight(len(statuses)*16)
		self.setEnabled(len(self.statuses)>0)

	def onClicked(self, index, caller=''):
		rowNum = index.row()
		item = self.children[rowNum]
		setChecked = self._setCheckedFromShortCuts

		if item.text() == 'Not started':
			setChecked('Not started', 'in', ['Not Ready','Ready','On Hold'])

		elif item.text() == 'Working':
			setChecked('Working', 'in', ['In Progress','Rejected','TechFix','TechCheck','Stopped'])

		elif item.text() == 'Approval':
			setChecked('Approval', 'in', ['View', 'To Approval',
			                              'Preview in Progress', 'Preview Done'])

		elif item.text() == 'Work/Approval':
			setChecked('Work/Approval', 'not_in', ['Not Ready', 'Ready', 'Approved',
			                                       'Wishlist', 'Final', 'Omit'])

		elif item.text() == 'Work/Apr/Done':
			setChecked('Work/Apr/Done', 'not_in', ['Not Ready', 'Ready'])

		elif item.text() == 'Apr/Done':
			setChecked('Apr/Done', 'in', ['View', 'To Approval',
			                              'Preview in Progress', 'Preview Done',
			                              'Approved', 'Final','Wishlist', 'Omit'])

		elif item.text() == 'Not Done':
			setChecked('Not Done', 'not_in', ['Approved', 'Final','Wishlist', 'Omit'])

		elif item.text() == 'Done':
			setChecked('Done', 'in', ['Wishlist', 'Approved','Final','Omit'])

		else:
			super(StatusCombo, self).onClicked(index, caller)

	def _setCheckedFromShortCuts(	self, what, operator, selectStatuses):
		for it in self.children:
			text = it.text()
			if text:
				#text_in_selectStatuses
				if text==what\
				   or (text not in self.shortcuts
					   and ((operator =='in' and text in selectStatuses)\
					        or (operator =='not_in' and text not in selectStatuses))):
					it.setData(Qt.Checked, Qt.CheckStateRole)
				else:# not in self.shortcuts:
					it.setData(Qt.Unchecked, Qt.CheckStateRole)
		self.setValues3(self.getCheckedItems(), blockSignals=False, setCheckState=False)

	def getCheckedItems(self):
		items = super(StatusCombo, self).getCheckedItems()
		items = [it for it in items if it.text() not in self.shortcuts]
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
			raise qshot.ArgumentError('setGroupOperator: %s'%value)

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