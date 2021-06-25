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
from qshot.gui import toolbar3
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


class MegaNiceGui(object):

	def __init__(self, parent):
		# Moving this frm main MegaToolbar class, so parenting and signals are a bit hacky at the moment
		signalparent = parent
		with qtw.HBoxLayout(parent, contentsMargins=0) as mainLayout:
			#qtw.Label(parent, 'Project:')
			#cmb = qtw.Combo(parent)
            #
			#qtw.Label(parent, '  Activity:')
			#cmb = qtw.Combo(parent)
			qtw.Label(parent, 'Activities must be added in Qore first (thi is stil beta, sorry)',
			          styleSheet='color:orange')


class MegaNiceToolbar(QtGui.QWidget):
	createEntrySignal = QtCore.Signal(dict)

	def __init__(self, parent, project=None, user=None):
		super(MegaNiceToolbar, self).__init__(parent)
		self.entityBarWidgets = {} # hack - too much hassle to switch entitybars
		self._project = project or DEFAULT_PROJECT
		self._user = user or qshot.LoggedInUser.user
		self._date = datetime.date.today()
		self.gui = MegaNiceGui(self)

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
		pass

	def refreshAssetSteps(self, asset):
		self

	def _toggleAssetSeq(self):
		self

	def _populateSeqCombo(self, project):
		pass

	def _setUser(self, user):
		self._user = user

	def _userChanged(self, user):
		self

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
				'user': self._user,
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

##class StepCombo(qtw.Combo):
##	def setup(self, entity_type, project, asset_type=None):
##		activities = filemaker.get_activities(project['fm'],
##											  entity_type=entity_type,
##											  asset_type=asset_type,
##											  sort_steps=True)
##		steps = []
##		stepnames = []
##		for ac in activities:
##			if ac['qs_step'] not in stepnames:
##				steps.append(ac['step_obj'])
##				stepnames.append(ac['qs_step'])
##		#steps = config_tasks.get_steps(entity_type, project['code'])
##		self.clear()
##		item = QtGui.QStandardItem('')
##		self.model().appendRow(item)
##		for step in steps:
##			item = QtGui.QStandardItem(step['name'])
##			item.setIcon(step['icon'].getQIcon())
##			self.model().appendRow(item)
##
##
##class RecentTasksCombo(qtw.Combo):
##	taskSelectedSignal = QtCore.Signal(dict)
##
##	def __init__(self, parent):
##		qtw.Combo.__init__(self, parent)
##		self.view().setMinimumWidth(250)
##		self.setFixedWidth(75)
##		self.currentIndexChanged.connect(self._selectionChanged)
##
##	def setup(self, user_id):
##		entries = self.getTasks(user_id)
##		self.clear()
##		item = QtGui.QStandardItem('')
##		self.model().appendRow(item)
##		for entry in entries:
##			item = QtGui.QStandardItem(self._label(entry))
##			icon = qshot.api.project.get_project_icon({'id': entry['project_id'],
##			                                           'code': entry['projectname']})
##			if icon:
##				item.setIcon(icon.getQIcon())
##			item.setData(entry, Qt.UserRole)
##			self.model().appendRow(item)
##
##	def _label(self, data):
##		return '{projectname}: {code} {step}'.format(**data)
##
##	def _selectionChanged(self, num):
##		if num < 1:
##			_log3('Ignore _selectionChanged')
##			return
##		data = self.itemData(num)
##		_log2(u'Emit taskSelectedSignal: %s' % data, LOG)
##		self.taskSelectedSignal.emit(data)
##
##	def getTasks(self, user_id):
##		query = ("SELECT projectname, code, step, project_id, task_id, name"
##			     " FROM taskwork WHERE user_id=%s"
##			     " GROUP BY task_id ORDER BY projectname, step, code" % user_id)
##		recent = api.execute_query(query)
##		return recent

class ToolBar(toolbar3.ToolBar):
	page_type = 'Work'
	signal_FILEMAKER_SHITHACK = QtCore.Signal()

	_log = loggers.getLogger(__name__+'.ToolBar')

	def addItemsFirst(self):
		self.megaWidget = MegaNiceToolbar(self)
		##self.megaWidget.addButton.hide()
		self.mainLayout.addWidget(self.megaWidget)
		self.megaWidget.createEntrySignal.connect(
			lambda x: self.signal_command.emit('created_taskwork', x))

		self.checkBox_FILEMAKER_SHITHACK = QtGui.QCheckBox('Use Test Database')
		self.checkBox_FILEMAKER_SHITHACK.clicked.connect(self.signal_FILEMAKER_SHITHACK)
		self.mainLayout.addWidget(self.checkBox_FILEMAKER_SHITHACK)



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

