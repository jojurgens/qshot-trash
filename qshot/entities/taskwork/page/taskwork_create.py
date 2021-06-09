from qsix import *
import datetime
import pprint
import qshot
from qshot import api
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import qtwidgets2 as qtw
import qshot.qt.style.config.color as colorconf
import qshot.config.tasks as config_tasks
from qshot.config import tasks as config_tasks
from qshot.qt.omnibar.entitybar import buildEntityBar
from qshot.apps.fmsync import filemaker
from qshot.gui.widgets.projectmenu import ProjectMenuButton2
from qshot.gui.widgets.loginWidget import SelectUserButton

LABELS_ABOVE = True
DEFAULT_PROJECT = {'code': 'kardemommeby',
				   'id': 1008, 'fm': 138,
				   'name': 'Kardemommeby'}

class MegaNiceWidget(QtGui.QWidget):
	createEntrySignal = QtCore.Signal(dict)

	def __init__(self, parent, project=None, user=None):
		super(MegaNiceWidget, self).__init__(parent)
		self.entityBarWidgets = {} # hack - too much hassle to switch entitybars
		self._project = project or DEFAULT_PROJECT
		self._user = user or qshot.LoggedInUser.user
		self._date = datetime.date.today()

		with qtw.VBoxLayout(self) as mainLayout:
			with qtw.HBoxLayout(self):
				# User combo (hidden in QClock)
				# Too much hassle
				##with qtw.VBoxLayout() as lay:
				##	if LABELS_ABOVE:
				##		self.userLabel = qtw.Label('User', styleSheet='color:lightgrey')
				##	w = self.userWidget = SelectUserButton(self)
				##	w.setup(qshot.LoggedInUser.name.lower())
				##	w.userSelectedSignal.connect(lambda x: self._userChanged(x))
				##	lay.addWidget(w)

				# Project combo
				with qtw.VBoxLayout() as lay:
					if LABELS_ABOVE:
						qtw.Label('Project', styleSheet='color:lightgrey')
					w = self.projectWidget = ProjectMenuButton2(self)
					w.changed.connect(self.setProject)
					w.setProject(DEFAULT_PROJECT, blockSignals=True)
					lay.addWidget(w)

				# Choose whether to show asset or seq boxes
				with qtw.VBoxLayout():
					if LABELS_ABOVE:
						qtw.Label('')
					with qtw.HBoxLayout():
						self.rbAsset = qtw.RadioButton(self, 'Asset')
						self.rbAsset.setChecked(True)
						self.rbAsset.clicked.connect(self._toggleAssetSeq)

						self.rbSeq = qtw.RadioButton(self, 'Seq')
						self.rbSeq.clicked.connect(self._toggleAssetSeq)

				# Asset Box
				with qtw.Widget(self, contentsMargins=0) as self.selectAssetBox:
					with qtw.HBoxLayout(contentsMargins=0):
						with qtw.VBoxLayout() as self.chooseAssetLayout:
							if LABELS_ABOVE:
								with qtw.HBoxLayout():
									qtw.Label('Asset', styleSheet='color:lightgrey')
									#qtw.Label('Asset', styleSheet='color:lightgrey')
								# Asset EntityBar will be injected here by setProject()
						with qtw.VBoxLayout(contentsMargins=0) as lay:
							# Asset step combo
							if LABELS_ABOVE:
								qtw.Label('Asset Step', styleSheet='color:lightgrey')
							w = self.assetStepCombo = StepCombo(self)
							w.view().setMinimumWidth(100)
							#lay.addWidget(w)

				# widget containing
				with qtw.Widget(self, contentsMargins=0) as self.selectSeqBox: #
					with qtw.HBoxLayout(contentsMargins=0):
						with qtw.VBoxLayout(contentsMargins=0) as lay:
							if LABELS_ABOVE:
								with qtw.HBoxLayout():
									qtw.Label('Sequence', styleSheet='color:lightgrey')
							self.seqCombo = qtw.Combo(self, minimumWidth=75)
							self.seqCombo.view().setMinimumWidth(75)
						with qtw.VBoxLayout(contentsMargins=0) as lay:
							if LABELS_ABOVE:
								qtw.Label('Sequence Step', styleSheet='color:lightgrey')
							w = self.seqStepCombo = StepCombo(self)
							w.view().setMinimumWidth(75)
							#lay.addWidget(w)

				with qtw.VBoxLayout() as lay:
					if LABELS_ABOVE:
						qtw.Label('')
					self.addButton = qtw.PushButton('Add Task',
						                            #styleSheet = colorconf.BUTTON_CSS['grey'],
					                                width = 45,
						                            clicked=lambda: self._addTaskClicked())

##	##			with qtw.VBoxLayout():
##	##				if LABELS_ABOVE:
##	##					qtw.Label('')
##	##				self.addButton2 = qtw.PushButton('Recent',
##	##			                                    styleSheet = colorconf.BUTTON_CSS['grey'],
##	##			                                    clicked=lambda: self._addTaskClicked())
##	##				m = QtGui.QMenu()
##	##				self.addButton2.setMenu(m)
##
##			from qshot.qt.widgets.separator import Separator
##			mainLayout.addWidget(Separator(self))
##
##			with qtw.HBoxLayout() as recentLayout:
##				qtw.PushButton(self, 'Copy previous day')
##				recentLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
##				                                       QtGui.QSizePolicy.Minimum))
##				qtw.Label(self, 'Add Recent:')
##				qtw.Combo(self)
##				qtw.Label(self, '  My Tasks:')
##				qtw.Combo(self)
####				qtw.PushButton(self, 'Add', width=45,
####				               #styleSheet = colorconf.BUTTON_CSS['grey']
####				               )
####				qtw.Label('   ')
##
##				#with qtw.VBoxLayout() as lay:
##				#	if LABELS_ABOVE:
##				#		qtw.Label('')
##				#	self.addButton = qtw.PushButton('QClock',
##				#		                            clicked=self._showQClock,
##				#								icon=qicons.launcher.tripleclock.QIcon)


		self.setProject(DEFAULT_PROJECT)
		self._toggleAssetSeq()

	def guiValues(self):
		data = {
			#'user': self._user,
			'project': self.projectWidget.project(),
			'asset': self.assetWidget.currentSelection(),
			'asset_step': self.assetStepCombo.currentText().lower(),
			#'seqname': self.seqCombo.currentText(),
			'seq_step': self.seqStepCombo.currentText().lower(),
			'active_entity_type': 'Asset' if self.rbAsset.isChecked() else 'Sequence'
		}
		if data['project']['id'] != self.project['id']:
			raise Exception('Project mismatch')

		if self.seqCombo.currentText():
			index = self.seqCombo.model().index(self.seqCombo.currentIndex(), 0)
			data['seq'] = self.seqCombo.model().data(index, Qt.UserRole)
		else:
			data['seq'] = None

		for k in ('project', 'asset', 'seq'):
			if data[k] and len(data[k])>4:
				data[k] = qshot._entity_hash(data[k])
		data['user'] = {k: data['user'][k] for k in ('id', 'shortname', 'name')}

		typ = data['active_entity_type']
		data['entity'] = data['asset']      if typ=='Asset' else  data['seq']
		data['step']   = data['asset_step'] if typ=='Asset' else  data['seq_step']

		return data

	def validate(self, showDialog=True):
		values = self.guiValues()
		pprint.pprint(values)
		missing = []
		for k in ('user', 'project', 'entity', 'step'):
			if not values[k]:
				missing.append(k.capitalize())
		if missing:
			if showDialog:
				QtGui.QMessageBox.warning(self, 'Missing Data',
										  'Please select %s' % ', '.join(missing))
			return False
		return True

	def setProject(self, project):
		self.project = project
		for project_id, bar in viewitems(self.entityBarWidgets):
			bar.setVisible(project_id == project['id'])
		if project['id'] not in self.entityBarWidgets:
			omnibar = self.assetWidget = buildEntityBar(self, 'Asset', project['code'],
														showSearchIcon=False)
			self.entityBarWidgets[project['id']] = omnibar
			self.chooseAssetLayout.addWidget(omnibar)
			omnibar.somethingSelected.connect(self.refreshAssetSteps)

		self._populateSeqCombo(project)
		#self.assetStepCombo.setup('Asset', project)
		self.seqStepCombo.setup('Sequence', project)

	def refreshAssetSteps(self, asset):
		self.assetStepCombo.setup('Asset', self.project, asset['type'])

	def _toggleAssetSeq(self):
		self.selectAssetBox.setVisible(self.rbAsset.isChecked())
		self.selectSeqBox.setVisible(self.rbSeq.isChecked())

	def _populateSeqCombo(self, project):
		seqs = api.find('Sequence', project_id=project['id'])
		self.seqCombo.clear()

		item = QtGui.QStandardItem('')
		item.setData(None, Qt.UserRole)
		self.seqCombo.model().appendRow(item)

		for seq in seqs:
			# PySide2 crash when adding CachedEntity to data
			seq = seq.copy()
			seq['project'] = qshot._entity_hash(seq['project'])
			item = QtGui.QStandardItem(seq['code'])
			item.setData(seq, Qt.UserRole)
			self.seqCombo.model().appendRow(item)

	def _setUser(self, user):
		self._user = user
		#if blockSignals:
		#	self.userTasksCombo.blockSignals(True)
		#self.userTasksCombo._on_user_selected(user)
		#if blockSignals:
		#	self.userTasksCombo.blockSignals(False)

	def _addTaskClicked(self):
		values = self.guiValues()
 		print('%s\n%s gui values:\n%s\n%s' % ('-'*100, datetime.datetime.now(),
											  pprint.pformat(values), '.'*100))

		if self.validate():
			# Create the TaskWork entry - as well ascorresponding task if it's missing
			work, new = create_taskwork_entry(values['user'], values['entity'],
			                                  values['step'], self._date)

			# Inject new entry into grid. This is usually passed on from
			# ToolBar.signal_command('created_taskwork', {}) to TaskWorkPage._command_delegator
			self.createEntrySignal.emit({
			    'user': values['user'],
			    'entity': values['entity'],
			    'step': values['step'],
			    'work': work,
			    'new': new
			})

	def _showQClock(self):
		filters = {'conditions': {'conditions': [{'_hello': u'taskWork/showQClock',
												  'conditions': [['projectname',
																  'is',
																  [u'kardemommeby']]],
												  'operator': 'all'},
												 {'_hello': u'standalone/TaskWork/SideBar/bx/username/e789',
												  'conditions': [['username', 'is', qshot.LoggedInUser.shortname],
																 ['date', 'is', datetime.date.today()]],
												  'operator': 'all'}]}}


		import qshot.apps.qclock.qclock_gui as cock
		self._qclockGui = cock.show(filters, self, standalone=False)
		self._qclockGui.show()

class StepCombo(qtw.Combo):
	def setup(self, entity_type, project, asset_type=None):
		activities = filemaker.get_activities(project['fm'],
											  entity_type=entity_type,
											  asset_type=asset_type,
											  sort_steps=True)
		steps = []
		stepnames = []
		for ac in activities:
			if ac['qs_step'] not in stepnames:
				steps.append(ac['step_obj'])
				stepnames.append(ac['qs_step'])
		#steps = config_tasks.get_steps(entity_type, project['code'])
		self.clear()
		item = QtGui.QStandardItem('')
		self.model().appendRow(item)
		for step in steps:
			item = QtGui.QStandardItem(step['name'])
			item.setIcon(step['icon'].getQIcon())
			self.model().appendRow(item)


def create_taskwork_entry(user, entity, step, date):
	import qshot.api.taskwork
	reload(qshot.api.taskwork)
	args = {
		'user': user['id'],
		'entity': {
			'entity_type': entity['entity_type'],
			'id': entity['id']},
		'step': step,
		'date': date
	}
	print("qshot.api.taskwork.create_taskwork(user={user},"
		  " entity={entity}, step='{step}')".format(**args))
	#return qshot.api.taskwork.create_taskwork(**args)
	work, new = api.taskwork.find_or_create(return_type='entdict',
											debug={'return_new': True}, **args)
	return work, new


def _demo(exec_=True):
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	widget = MegaNiceWidget(None)
	from qshot.qt.style import applyStyle
	applyStyle()
	if exec_:
		widget.show()
		qapp.exec_()
	return widget

if __name__=='__main__':
	_demo()