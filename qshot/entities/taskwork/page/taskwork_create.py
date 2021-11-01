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
from qshot.apps.fmsync.sync_hours_helpers import _log1, _log2, _log3

from qshot import loggers
LOG = loggers.getLogger('qshot.qclock.create')
LOG.setLevel(loggers.NAG)


LABELS_ABOVE = True
DEFAULT_PROJECT = {'code': 'kardemommeby',
				   'id': 1008, 'fm': 138,
				   'name': 'Kardemommeby'}

TOOLTIPS = {
    'projectWidget': 'Select project to add tasks from',
    'rbAsset': 'Add an Asset task',
    'rbSeq': 'Add a Sequence task',
    'assetStepCombo': '\n'.join(["Select which step to add hours for. Note that this menu",
                                 "only shows steps that are enabled in Qore. If you miss",
                                 "something here, you need to ask your line producer",
                                 "to enable it"]),
    'addButton': 'Add hours entry for selected entity/step',
    'copyPrevButton': 'Copy all task entries from the most recent day that has entries',
    'recentTasksCombo': "Add a task you've recently written hours on",
    'userTasksCombo': "Add a task that has been assigned to you in Qshot",
    'assetWidget': ("Start typing an asset name to select it. You can also type\n"
                    "'char','prop', 'set' etc to see all assets of those type")
}
TOOLTIPS['seqStepCombo'] = TOOLTIPS['assetStepCombo']

class MegaNiceGui(object):

	def __init__(self, parent):
		# Moving this frm main MegaToolbar class, so parenting and signals are a bit hacky at the moment
		signalparent = parent
		with qtw.VBoxLayout(parent, contentsMargins=0) as mainLayout:
			with qtw.HBoxLayout(contentsMargins=0):
				# User combo (hidden in QClock)
				# Too much hassle, and looks like it's a date filter
				##with qtw.VBoxLayout() as lay:
				##	if LABELS_ABOVE:
				##		self.userLabel = qtw.Label('User', styleSheet='color:lightgrey')
				##	w = self.userWidget = SelectUserButton(self)
				##	w.setup(qshot.LoggedInUser.name.lower())
				##	w.userSelectedSignal.connect(lambda x: signalparent._userChanged(x))
				##	lay.addWidget(w)

				# Project combo
				with qtw.VBoxLayout() as lay:
					if LABELS_ABOVE:
						qtw.Label('Project', styleSheet='color:lightgrey')
					w = self.projectWidget = ProjectMenuButton2(parent)
					w.changed.connect(signalparent.setProject)
					w.setProject(DEFAULT_PROJECT, blockSignals=True)
					lay.addWidget(w)

				# Choose whether to show asset or seq boxes
				with qtw.VBoxLayout(contentsMargins=0):
					if LABELS_ABOVE:
						qtw.Label('')
					with qtw.HBoxLayout(contentsMargins=0):
						self.rbAsset = qtw.RadioButton(parent, 'Asset')
						self.rbAsset.setChecked(True)
						self.rbAsset.clicked.connect(signalparent._toggleAssetSeq)

						self.rbSeq = qtw.RadioButton(parent, 'Seq')
						self.rbSeq.clicked.connect(signalparent._toggleAssetSeq)

				# Asset Box
				with qtw.Widget(parent, contentsMargins=0) as self.selectAssetBox:
					with qtw.HBoxLayout(contentsMargins=0):
						with qtw.VBoxLayout(contentsMargins=0) as self.chooseAssetLayout:
							if LABELS_ABOVE:
								with qtw.HBoxLayout():
									qtw.Label('Asset', styleSheet='color:lightgrey')
									#qtw.Label('Asset', styleSheet='color:lightgrey')
								# Asset EntityBar will be injected here by setProject()
						with qtw.VBoxLayout(contentsMargins=0) as lay:
							# Asset step combo
							if LABELS_ABOVE:
								qtw.Label('Asset Step', styleSheet='color:lightgrey',
								          tip=TOOLTIPS['assetStepCombo'])
							w = self.assetStepCombo = StepCombo(parent)
							w.view().setMinimumWidth(100)
							#lay.addWidget(w)

				# widget containing
				with qtw.Widget(parent, contentsMargins=0) as self.selectSeqBox: #
					with qtw.HBoxLayout(contentsMargins=0):
						with qtw.VBoxLayout(contentsMargins=0) as lay:
							if LABELS_ABOVE:
								with qtw.HBoxLayout():
									qtw.Label('Sequence', styleSheet='color:lightgrey')
							self.seqCombo = qtw.Combo(parent, minimumWidth=75)
							self.seqCombo.view().setMinimumWidth(75)

						with qtw.VBoxLayout(contentsMargins=0) as lay:
							if LABELS_ABOVE:
								qtw.Label('Sequence Step', styleSheet='color:lightgrey')
							w = self.seqStepCombo = StepCombo(parent)
							w.view().setMinimumWidth(75)
							#lay.addWidget(w)

				with qtw.VBoxLayout() as lay:
					if LABELS_ABOVE:
						qtw.Label('')
					self.addButton = qtw.PushButton(' Add Task ',
					                                styleSheet = colorconf.BUTTON_CSS['blue'],
					                                width = 75,
					                                clicked=lambda: parent._addTaskClicked())

			from qshot.qt.widgets.separator import Separator
			mainLayout.addWidget(Separator(parent))

			with qtw.HBoxLayout() as recentLayout:
				self.copyPrevButton = qtw.PushButton(parent, ' Copy previous day ',
				                                     icon = qicons.arrow.thin_right_12.QIcon,
				                                     clicked = signalparent.copyPreviousDay)
				recentLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                                       QtGui.QSizePolicy.Minimum))
				qtw.Label(parent, 'Recent:', tip=TOOLTIPS['recentTasksCombo'])
				self.recentTasksCombo = RecentTasksCombo(parent)
				self.recentTasksCombo.taskSelectedSignal.connect(signalparent._taskSelected)

				qtw.Label(parent, '  My Tasks:', tip=TOOLTIPS['userTasksCombo'])
				self.userTasksCombo = UserTasksCombo(parent)
				self.userTasksCombo.taskSelectedSignal.connect(signalparent._taskSelected)

		for k, w in self.__dict__.items():
			if k in TOOLTIPS:
				w.setToolTip(TOOLTIPS[k])
				w.setStatusTip(TOOLTIPS[k])



class MegaNiceToolbar(QtGui.QWidget):
	createEntrySignal = QtCore.Signal(dict)

	def __init__(self, parent, project=None, user=None):
		super(MegaNiceToolbar, self).__init__(parent)
		self.entityBarWidgets = {} # hack - too much hassle to switch entitybars
		self._project = project or DEFAULT_PROJECT
		self._user = user or qshot.LoggedInUser.data
		self._date = datetime.date.today()
		self.gui = MegaNiceGui(self)

		self.setProject(DEFAULT_PROJECT)
		self._toggleAssetSeq()
		self.gui.recentTasksCombo.setup(self._user['id'])
		self.gui.userTasksCombo.setup(self._user['id'])

	def guiValues(self):
		gui = self.gui
		data = {
			'project':    gui.projectWidget.project(),
			'asset':      gui.assetWidget.currentSelection(),
			'asset_step': gui.assetStepCombo.currentText().lower(),
			'seq_step':   gui.seqStepCombo.currentText().lower(),
			'active_entity_type': 'Asset' if gui.rbAsset.isChecked() else 'Sequence'
		}
		if data['project']['id'] != self._project['id']:
			raise Exception('Project mismatch')

		if gui.seqCombo.currentText():
			index = gui.seqCombo.model().index(gui.seqCombo.currentIndex(), 0)
			data['seq'] = gui.seqCombo.model().data(index, Qt.UserRole)
		else:
			data['seq'] = None

		for k in ('project', 'asset', 'seq'):
			if data[k] and len(data[k])>4:
				data[k] = qshot._entity_hash(data[k])
		data['user'] = {k: self._user[k] for k in ('id', 'shortname', 'name')}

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
			_log2('Validator failed, missing: %s' % ', '.join(missing), LOG)
			if showDialog:
				QtGui.QMessageBox.warning(self, 'Missing Data',
										  'Please select %s' % ', '.join(missing))
			return False
		return True

	def setProject(self, project):
		self._project = project
		for project_id, bar in viewitems(self.entityBarWidgets):
			bar.setVisible(project_id == project['id'])
		if project['id'] not in self.entityBarWidgets:
			omnibar = entitybar.buildEntityBar(self, 'Asset', project['code'],
			                                   showSearchIcon=False,
			                                   loader=AssetLoader)
			self.gui.assetWidget = omnibar
			self.entityBarWidgets[project['id']] = self.gui.assetWidget
			self.gui.chooseAssetLayout.addWidget(omnibar)
			omnibar.somethingSelected.connect(self.refreshAssetSteps)
			omnibar.setToolTip(TOOLTIPS['assetWidget'])
			omnibar.setStatusTip(TOOLTIPS['assetWidget'])

		self._populateSeqCombo(project)
		#self.gui.assetStepCombo.setup('Asset', project)
		self.gui.seqStepCombo.setup('Sequence', project)

	def refreshAssetSteps(self, asset):
		self.gui.assetStepCombo.setup('Asset', self._project, asset['type'])

	def _toggleAssetSeq(self):
		self.gui.selectAssetBox.setVisible(self.gui.rbAsset.isChecked())
		self.gui.selectSeqBox.setVisible(self.gui.rbSeq.isChecked())

	def _populateSeqCombo(self, project):
		seqs = api.find('Sequence', [['project_id', 'is', project['id']],
		                             ['status', 'is_not', 'omt']])
		self.gui.seqCombo.clear()

		item = QtGui.QStandardItem('')
		item.setData(None, Qt.UserRole)
		self.gui.seqCombo.model().appendRow(item)

		for seq in seqs:
			# PySide2 crash when adding CachedEntity to data
			seq = seq.copy()
			seq['project'] = qshot._entity_hash(seq['project'])
			item = QtGui.QStandardItem(seq['code'])
			item.setData(seq, Qt.UserRole)
			self.gui.seqCombo.model().appendRow(item)

	def _setUser(self, user):
		self._user = user

	def _userChanged(self, user):
		self.gui.recentTasksCombo.setup(user['id'])
		self.gui.userTasksCombo.setup(user['id'])

	def copyPreviousDay(self):
		new_entries, messages = api.taskwork.copy_previous_day(self._user)
		if new_entries:
			self.createEntrySignal.emit({
			    'work': new_entries,
			    'new': True
			})
		if messages['ended']:
			ended = ['%s/%s' % ac for ac in messages['ended']]
			msg = ('Could not copy some tasks. The corresponding\n'
			       'Qore activit{ies} {has} been locked:\n   {activities}'
			       ).format(ies = 'y' if len(ended)==1 else 'ies',
			                has = 'has' if len(ended)==1 else 'have',
			                activities = '\n   '.join(ended))
			QtGui.QMessageBox.warning(self, 'Closed Activities', msg)

	def _addTaskClicked(self):
		values = self.guiValues()
 		print('%s\n%s _addTaskClicked: gui values:\n%s\n%s'
		       % ('-'*100, datetime.datetime.now(),
		          pprint.pformat(values), '.'*100))
		_log1('Add task button clicked: {project[code]}/{entity[code]}({entity[id]}), {step}'
		      .format(**values), LOG)

		if self.validate():
			# Create the TaskWork entry - as well as corresponding task if it's missing
			args = {
				'user': qshot._entity_hash(self._user),
				'entity': values['entity'],
				'step': values['step'],
				'date': self._date
			}
			work, new = create_taskwork_entry(**args)

			# Inject new entry into grid. This is usually passed on from
			# ToolBar.signal_command('created_taskwork', {}) to TaskWorkPage._command_delegator
			self.createEntrySignal.emit({
			    'user': values['user'],
			    'entity': values['entity'],
			    'step': values['step'],
			    'work': [work],
			    'new': new
			})

	def _taskSelected(self, task):
		# FixMe> Check if TaskWork entry already exists for curent day
		#guiValues = self.guiValues()
		args = {
		    'user': qshot._entity_hash(self._user),
		    'entity': {'entity_type': 'Task', 'id': task.get('task_id', task.get('id'))},
		    'step': task['step'],
		    'date': self._date
		}
 		msg = ('%s\n%s _taskSelected:\n%s\n%s' % ('-'*100, datetime.datetime.now(),
		                                           pprint.pformat(args), '.'*100))
		_log1(msg, LOG)

		work, new = create_taskwork_entry(**args)

		# Inject new entry into grid. This is usually passed on from
		# ToolBar.signal_command('created_taskwork', {}) to TaskWorkPage._command_delegator
		self.createEntrySignal.emit({
	        'user': self._user,
	        'entity': {},
	        'step': task['step'],
	        'work': [work],
	        'new': new
	    })
		self.gui.recentTasksCombo.setCurrentIndex(0)
		self.gui.userTasksCombo.setCurrentIndex(0)

	##def _showQClock(self):
	##	filters = {'conditions': {'conditions': [{'_hello': u'taskWork/showQClock',
	##											  'conditions': [['projectname',
	##															  'is',
	##															  [u'kardemommeby']]],
	##											  'operator': 'all'},
	##											 {'_hello': u'standalone/TaskWork/SideBar/bx/username/e789',
	##											  'conditions': [['username', 'is', qshot.LoggedInUser.data['shortname']],
	##															 ['date', 'is', datetime.date.today()]],
	##											  'operator': 'all'}]}}
    ##
    ##
	##	import qshot.apps.qclock.qclock_gui as cock
	##	self._qclockGui = cock.show(filters, self, standalone=False)
	##	self._qclockGui.show()

class AssetLoader(entitybar.EntityLoader):
	"""OmniBar menu with all assets. One widget is created per project.
	This version excludes 2dfx assets on Helt Super"""

	def fetch(self):
		assets = super(AssetLoader, self).fetch()
		filtered = []
		for ass in assets:
			if self._project=='heltsuper' and str(ass['type']).lower()=='2dfx':
				# qvisten hack
				continue
			else:
				filtered.append(ass)
		return filtered

class StepCombo(qtw.Combo):
	def setup(self, entity_type, project, asset_type=None):
		activities = filemaker.get_activities(project['fm'],
											  entity_type=entity_type,
											  asset_type=asset_type,
											  sort_steps=True,
		                                      ended=False)
		steps = []
		stepnames = []
		for ac in activities:
			if ac['qs_step'] not in stepnames:
				steps.append(ac['step_obj'])
				stepnames.append(ac['qs_step'])

		self.clear()
		item = QtGui.QStandardItem('')
		self.model().appendRow(item)
		for step in steps:
			item = QtGui.QStandardItem(step['name'])
			item.setIcon(step['icon'].getQIcon())
			self.model().appendRow(item)


class RecentTasksCombo(qtw.Combo):
	taskSelectedSignal = QtCore.Signal(dict)

	def __init__(self, parent):
		qtw.Combo.__init__(self, parent)
		self.view().setMinimumWidth(250)
		self.setFixedWidth(75)
		self.currentIndexChanged.connect(self._selectionChanged)

	def setup(self, user_id):
		entries = self.getTasks(user_id)
		self.clear()
		item = QtGui.QStandardItem('')
		self.model().appendRow(item)
		for entry in entries:
			item = QtGui.QStandardItem(self._label(entry))
			icon = qshot.api.project.get_project_icon({'id': entry['project_id'],
			                                           'code': entry['projectname']})
			if icon:
				item.setIcon(icon.getQIcon())
			item.setData(entry, Qt.UserRole)
			self.model().appendRow(item)

	def _label(self, data):
		return '{projectname}: {code} {step}'.format(**data)

	def _selectionChanged(self, num):
		if num < 1:
			_log3('Ignore _selectionChanged')
			return
		data = self.itemData(num)
		_log2(u'Emit taskSelectedSignal: %s' % data, LOG)
		self.taskSelectedSignal.emit(data)

	def getTasks(self, user_id):
		from qshot.sql.model import TaskWork
		recent = api.find('TaskWork', user_id=user_id,
		                  qq_group_by=[TaskWork.task_id])

		# Remove tasks whose corresponding Qore activity has ended
		# This needs to be lifted up, but it's a bit of pain since we're
		# dealing with two different databases
		ended = []
		for ac in filemaker.get_ended_activities():
			ended.append((ac['project_id'], ac['qs_step']))

		active_recent = []
		excluded = [] # debug
		for tw in recent:
			activity_key = (tw['project']['fm'], tw['step'])
			if activity_key in ended:
				excluded.append(tw)
			else:
				active_recent.append(tw)
		return active_recent # [(ex['projectname'], ex['step']) for ex in excluded]



class UserTasksCombo(RecentTasksCombo):

	def _label(self, data):
		return '{projectname}: {code}'.format(**data)

	def getTasks(self, user_id):
		query = """
SELECT tsk.code, tsk.id, tsk.usernames, tsk.projectname, prj.code AS prjcode,
       tsk.status, tsk.step, usr.shortname, tsk.project_id
FROM   task AS tsk
       JOIN `x_task_user` X
         ON tsk.id = x.task_id
       JOIN `user` AS usr
         ON x.user_id = usr.id
       JOIN Project AS prj
         ON prj.id = tsk.project_id
WHERE  usr.id = %i
       AND tsk.status NOT IN ( 'wtg', 'apr', 'fin', 'omt' )
	   AND tsk.shot_id IS NULL
       AND tsk.retired = 0
       AND prj.status = 'Active'""".strip() % user_id
		tasks = api.execute_query(query)
		return tasks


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
	_log1("qshot.api.taskwork.create_taskwork(user={user},"
		  " entity={entity}, step='{step}')".format(**args), LOG)
	#return qshot.api.taskwork.create_taskwork(**args)
	work, new = api.taskwork.find_or_create(return_type='entdict',
											debug={'return_new': True}, **args)
	if new:
		_log2('Created new entry', LOG)
	else:
		_log2('Entry already exists', LOG)
	return work, new


def _demo(exec_=True):
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	widget = MegaNiceToolbar(None)
	from qshot.qt.style import applyStyle
	applyStyle()
	if exec_:
		widget.show()
		qapp.exec_()
	return widget

if __name__=='__main__':
	_demo()