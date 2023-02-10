from __future__ import print_function
from qshot.qsix import unicode, reload

import os, datetime
import pprint
import qshot
from qshot import api
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import qtwidgets2 as qtw
from qshot.qt.widgets.separator import Separator
import qshot.qt.style as qtstyle
from qshot.qt.omnibar import entitybar
from qshot.gui.widgets.projectmenu import ProjectMenuButton
from qshot.apps.qclock_old.sync_hours_helpers import _log1, _log2, _log3
from qshot.apps.qclock_old import qshot_readers as clockread
from qshot.apps.qclock import config as clockconfig

if qshot._RUNNING_QCLOCK:
	if qshot._QCLOCK_VERSION==2:
		from qshot.apps.qclock_qore import app
	else:
		from qshot.apps.qclock import app

from qshot import loggers
LOG = loggers.getLogger(__name__)

LABELS_ABOVE = True
DEFAULT_PROJECT = {
    'code': 'heltsuper',
    'id': 1007,
    'fm': 191,
    'name': 'Helt Super'
}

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
		# Moving this from main MegaToolbar class, so parenting and signals are
		# a bit hacky at the moment
		signalparent = parent
		with qtw.VBoxLayout(parent, contentsMargins=0) as mainLayout:
			with qtw.HBoxLayout(contentsMargins=0):
				# Project combo
				with qtw.VBoxLayout() as lay:
					if LABELS_ABOVE:
						qtw.Label('Project', styleSheet='color:lightgrey')
					w = self.projectWidget = ProjectMenuButton(parent)
					w.changed.connect(signalparent.setProject)
					try:
						from qshot.api import ProjectCache
						project = ProjectCache.get(os.getenv('PROJECTNAME'))
					except:
						project = DEFAULT_PROJECT
					w.setProject(project, blockSignals=True)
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
					                                styleSheet = qtstyle.STYLESHEET.BUTTON_CSS['blue'],
					                                width = 75,
					                                clicked=lambda: parent._addTaskClicked())

			mainLayout.addWidget(Separator(parent))

			with qtw.HBoxLayout() as recentLayout:
				self.copyPrevButton = qtw.PushButton(parent, ' Copy previous day ',
				                                     icon = qicons.arrow.thin_right_12.QIcon,
				                                     clicked = lambda: signalparent.copyPreviousDay())
				recentLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                                       QtGui.QSizePolicy.Minimum))
				qtw.Label(parent, 'Recent:', tip=TOOLTIPS['recentTasksCombo'])
				self.recentTasksCombo = RecentTasksCombo(parent)
				self.recentTasksCombo.taskSelectedSignal.connect(lambda x: signalparent._taskSelected(x))

				qtw.Label(parent, '  My Tasks:', tip=TOOLTIPS['userTasksCombo'])
				self.userTasksCombo = UserTasksCombo(parent)
				self.userTasksCombo.taskSelectedSignal.connect(lambda x: signalparent._taskSelected(x))

		for k, w in self.__dict__.items():
			if k in TOOLTIPS:
				w.setToolTip(TOOLTIPS[k])
				w.setStatusTip(TOOLTIPS[k])



class MegaNiceToolbar(QtGui.QWidget):
	createEntrySignal = QtCore.Signal(dict)

	def __init__(self, parent, project=None, user=None):
		super(MegaNiceToolbar, self).__init__(parent)
		self.setObjectName('Qclock-MegaNiceToolbar')
		self.entityBarWidgets = {} # hack - too much hassle to switch entitybars
		self._project = project or DEFAULT_PROJECT
		self.gui = MegaNiceGui(self)

		self.setProject(DEFAULT_PROJECT)
		self._toggleAssetSeq()

		self.app = qshot.connect_app(self)

	@property
	def _user(self):
		return self.app.user

	@property
	def _date(self):
		return self.app.date

	def contextChanged(self, context):
		self.setToolTip(unicode(context))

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
			seq = gui.seqCombo.model().data(index, Qt.UserRole)
			data['seq'] = qshot._entity_hash(seq)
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
		LOG.debug('set project %s' % project['code'])
		self._project = project
		for project_id, bar in self.entityBarWidgets.items():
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
		"""Called each time an asset is seleted"""
		self.gui.assetStepCombo.setup('Asset', self._project, asset['type'])

	def _toggleAssetSeq(self):
		self.gui.selectAssetBox.setVisible(self.gui.rbAsset.isChecked())
		self.gui.selectSeqBox.setVisible(self.gui.rbSeq.isChecked())

	def _populateSeqCombo(self, project):
		seqs = api._gui_find('Sequence', [['project_id', 'is', project['id']],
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

	def copyPreviousDay(self):
		LOG.debug('toolbar copyPreviousDay (calls app)')
		app = qshot.get_app(self)
		callback = lambda tit, msg: QtGui.QMessageBox.warning(self, tit, msg)
		app.copy_previous_tasks(warn_callback=callback)

	if qshot._RUNNING_QCLOCK:
		def createTaskWorkEntry(self, entity, step):
			def callback(work, new):
				pass
			def errorCallback(message, exception):
				from qshot.lib.qdebug.widgets import showTracebackDialog
				showTracebackDialog(self, exception)

			self.app.create_work_entry(entity = entity,
				                       step = step,
				                       success_callback = callback,
				                       warn_callback = lambda title, msg: QtGui.QMessageBox.warning(self, title, msg),
				                       error_callback = errorCallback)
			self.gui.recentTasksCombo.setCurrentIndex(0)
			self.gui.userTasksCombo.setCurrentIndex(0)

	def _addTaskClicked(self):
		if not self.validate():
			return
		values = self.guiValues()
		if not values['entity']:
			QtGui.QMessageBox.warning(self, 'Add task to wat?', 'Please select a %s'
			                          % values['active_entity_type'] or 'Sequence or Asset')
			return
		print('%s\n%s _addTaskClicked: gui values:\n%s\n%s'
		       % ('-'*100, datetime.datetime.now(),
		          pprint.pformat(values), '.'*100))
		_log2('Add task button clicked: {project[code]}/{entity[code]}({entity[id]}), {step}'
		      .format(**values), LOG)

		if qshot._RUNNING_QCLOCK:
			self.createTaskWorkEntry(values['entity'], values['step'])
			#def callback(**xx):
			#	self
			#def errorCallback(message, exception):
			#	from qshot.lib.qdebug.widgets import showTracebackDialog
			#	showTracebackDialog(self, exception, message=message)
			#self.app.create_work_entry(entity = values['entity'],
			#                           step = values['step'],
			#                           success=callback,
			#                           warn = lambda title, msg: QtGui.QMessageBox.warning(self, title, msg),
			#                           error = errorCallback)
			#self.gui.recentTasksCombo.setCurrentIndex(0)
			#self.gui.userTasksCombo.setCurrentIndex(0)
		else:
			# Qclock 1 old style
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
		if qshot._RUNNING_QCLOCK:
			entity_data = {
			    'entity_type': 'Task',
			    'code': task['code'],
			    'id': task.get('task_id', task.get('id'))}
			self.createTaskWorkEntry(entity_data, task['step'])
		else:
			# FixMe: Check if TaskWork entry already exists for current day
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
		app = qshot.get_app(self)
		if qshot._RUNNING_QCLOCK:
			steps = app.api.get_task_steps(entity_type, project, asset_type)
		else:
			# old qclock needs this
			steps = clockread.taskwork_steps(entity_type, project, asset_type)

		self.clear()
		item = QtGui.QStandardItem('')
		self.model().appendRow(item)
		for step in steps:
			item = QtGui.QStandardItem(step['name'])
			item.setIcon(step['icon'].getQIcon())
			self.model().appendRow(item)


class RecentTasksCombo(qtw.Combo):
	if clockconfig.SUBSCRIBE:
		_subscribeProps = ['recent_tasks']
	taskSelectedSignal = QtCore.Signal(object)

	def __init__(self, parent):
		qtw.Combo.__init__(self, parent, objectName=self.__class__.__name__)
		self.view().setMinimumWidth(250)
		self.setFixedWidth(75)
		self.currentIndexChanged.connect(self._selectionChanged)

		if clockconfig.SUBSCRIBE:
			app = qshot.get_app(self)
			app.subscribe(self, self._subscribeProps)
		else:
			self.app = qshot.connect_app(self)

	if clockconfig.SUBSCRIBE:
		def propsChanged(self, props):
			print("propsChanged: '%s' (%s)" % (self.objectName(), self))
			if 'dev' in __file__:
				try:
					self.setToolTip(str(props['_pushed']))
				except:
					self.setToolTip('')
			self.setup(props[self._subscribeProps[0]])
	else:
		def contextChanged(self, context):
			LOG.nag('')
			if 'dev' in __file__:
				try:
					self.setToolTip(repr(context))
				except:
					self.setToolTip('')
			self.setup(context.recent_tasks)

	def setup(self, user_id_or_data):
		LOG.nag('')
		if qshot._RUNNING_QCLOCK:
			entries = user_id_or_data
		else:
			if isinstance(user_id_or_data, list):
				entries = user_id_or_data
			else:
				entries = self.getTasks(user_id_or_data)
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

	if not qshot._RUNNING_QCLOCK:
		def getTasks(self, user_id):
			if qshot._RUNNING_QCLOCK:
				app = qshot.get_app(self)
				return app.api.get_recent_tasks(user_id)
			else:
				return clockread.recent_tasks(user_id)


class UserTasksCombo(RecentTasksCombo):
	_subscribeProps = ['user_tasks']
	if not clockconfig.SUBSCRIBE:
		def contextChanged(self, context):
			if 'dev' in __file__:
				try:
					self.setToolTip(repr(context))
				except:
					self.setToolTip('')
			self.setup(context.user_tasks)

	def _label(self, data):
		return '{projectname}: {code}'.format(**data)

	def getTasks(self, user_id):
		if qshot._RUNNING_QCLOCK:
			app = qshot.get_app(self)
			return app.api.get_user_tasks(user_id)
		else:
			return clockread.user_tasks(user_id)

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
		  " entity={entity[code]}, step='{step}', date={date})".format(**args), LOG)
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
