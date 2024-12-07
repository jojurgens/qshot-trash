# pyright: reportIncompatibleMethodOverride=false
from __future__ import division
import sys, time


if __name__=='__main__':
	import qshot.gui.explorer.shot_explorer as this
	this._demo()
	sys.exit(0)

from qshot.qt import all as qt
##import qshot.qt.qtwidgets2 as qtw
import qshot.qt.qthelpers as qth
tm = time.time()
from qshot import loggers
import qshot.config.tasks as config_tasks
import qshot.filesys.projectpaths
from qshot.filesys import constants as ppk
import qshot.qt.spyder.lib.qthelpers as spy
import qshot.qt.qthelpers as qth

from .. import explorer_config as ex
from .. import explorer_widget

_log = loggers.getLogger(ex._LOGNAME+'.command')

if qshot.TYPE_CHECKING:
	from .explorer_widget import ExplorerWidget

class ShotExplorerState(object):
	def __init__(self):
		self.seq_dir     = True
		self.anim_dir    = False
		self.light_dir   = False
		self.cfxsim_dir  = False
		self.vfx_dir     = False
		self.comp_dir    = False
		self.cache_dir   = False
		self.output_dir  = False
		self.cache_step  = 'animcache'
		self.output_step = 'current_version'

	def __repr__(self):
		wat = ''
		for k in ('seq_dir', 'anim_dir', 'light_dir', 'cfxsim_dir', 'vfx_dir', 'comp_dir', 'cache_dir', 'output_dir'):
			if getattr(self, k):
				wat = " '%s'" % k
		if wat=='cache_dir':
			wat += ' ' + self.cache_step
		elif wat=='output_dir':
			wat += ' ' + self.output_step

		return (
			"<ShotExplorerState '%s'>" % wat
		)


class ShotExplorerWidget(explorer_widget.ExplorerWidget):
	def __init__(self, *args, **kwargs):
		self.guiState = ShotExplorerState()
		super(ShotExplorerWidget, self).__init__(*args, **kwargs)

	def _add_toolbar(self, SUBTAB_ARGS):
		toolbar = ShotToolBar(
			self, self.treewidget, SUBTAB_ARGS,
			self.NAME+'/toolbar', self.parentPageEvilHack, self.guiState
		)
		toolbar.toolbarStateChanged.connect(self.set_path)
		toolbar.bookmarkSelected.connect(self.chdir)
		return toolbar

	def set_path(self, entity_type='', what='', data=None, stepOverride2024='', **kwargs):
		msg = "set_path('%s', '%s', data[len(%s)], '%s', %s" \
		      % (entity_type, what, len(data) if data else '[]', 'step', kwargs)
		_log.debug(msg)

		if data:
			# CLEAN UP THIS: toolbar can't know what data is loaded,
			# but needs to call set_path
			self.entities = data
		else:
			data = self.entities

		if data and not isinstance(data, (list, tuple)):
			data = [data]

		path = get_shot_path(self.guiState, data[0], stepOverride2024=stepOverride2024)
		self.do_set_folder_refactoring(path)

		#if self.tab_debug:
		#	self.set_shotpath_debugdata(getpaths.shotpath, shot, change_shot, caller)
		return path

class ShotToolBar(explorer_widget.ToolBar):
	toolbarStateChanged = qt.Signal()

	def __init__(self, parent, treeWidget, SUBTAB_ARGS, objectName, parentPageEvilHack, guiState):
		self.guiState = guiState # type: ShotExplorerState
		super(ShotToolBar, self).__init__(parent, treeWidget, SUBTAB_ARGS, objectName, parentPageEvilHack)

	def _setup_buttons(self):
		self.addWidget(qt.QLabel('   '))
		self.actionGroup= qt.QActionGroup(self)
		from qshot.gui.explorer.explorer_widget import DirTypeAction

		def makeButt(name, code, checked):
			action = spy.create_action(
				self,
				text = name,
				action_class = DirTypeAction,
				objectname = self.NAME + '/' + code,
				triggered = self.selectionChanged,
			)
			self.addAction(action)
			action.setCheckable(True)
			action.setChecked(checked)
			self.actionGroup.addAction(action)
			return action

		self.seqDirButton = makeButt('Sequence', ppk.SEQDIR, self.guiState.seq_dir)
		self.animDirButton = makeButt('Anim', ppk.ANIMDIR, self.guiState.anim_dir)
		self.lightDirButton = makeButt('Light', ppk.LIGHTDIR, self.guiState.light_dir)
		self.cfxSimDirButton = makeButt('CfxSim', 'cfxsimdir', self.guiState.cfxsim_dir)
		self.vfxDirButton = makeButt('Vfx', 'vfxdir', self.guiState.vfx_dir)
		self.compDirButton = makeButt('Comp', ppk.COMPDIR, self.guiState.comp_dir)

		self.cacheMenuButton = SelectOutputFolderAction(
			'Cache', self, self.parentPageEvilHack, 'cache',
			self.objectName() + '/cacheMenuButton'
		)

		self.outputMenuButton = SelectOutputFolderAction(
			'Current Version', self, self.parentPageEvilHack, 'output',
			self.objectName() + '/outputMenuButton'
		)

		for butt in (self.cacheMenuButton, self.outputMenuButton):
			butt.typeChanged.connect(lambda typ: self.selectionChanged())
			butt.triggered.connect(lambda typ: self.selectionChanged())
			self.addAction(butt)
			self.actionGroup.addAction(butt)
		if self.guiState.cache_dir:
			self.cacheMenuButton.setChecked(True)
		elif self.guiState.output_dir:
			self.outputMenuButton.setChecked(True)

	def selectionChanged(self, *x, **xx):
		state = self.guiState
		state.seq_dir = self.seqDirButton.isChecked()
		state.anim_dir = self.animDirButton.isChecked()
		state.light_dir = self.lightDirButton.isChecked()
		state.cfxsim_dir = self.cfxSimDirButton.isChecked()
		state.vfx_dir = self.vfxDirButton.isChecked()
		state.comp_dir = self.compDirButton.isChecked()
		state.cache_dir = self.cacheMenuButton.isChecked()
		state.output_dir = self.outputMenuButton.isChecked()
		state.cache_step = self.cacheMenuButton.WHAAAAAAT
		state.output_step = self.outputMenuButton.WHAAAAAAT

		self.toolbarStateChanged.emit()


class SelectOutputFolderAction(qt.QAction):
	entity_type = 'Shot'
	typeChanged = qt.Signal(str)

	def __init__(self, text, parent, parentPageEvilHack, category, objectName):
		super(SelectOutputFolderAction, self).__init__(text, parent)
		self._parentPageEvilHack = parentPageEvilHack
		self._category = category
		self.menu = SelectOutputFolderMenu(parent, parentPageEvilHack, category)
		self.menu.selectedFolderOptioon.connect(self.onMenuSelection)
		self.setMenu(self.menu)
		self.setCheckable(True)
		self.setObjectName(objectName)
		self.WHAAAAAAT = 'output_current_version' if category=='output' else 'dingaDangDong'
		self._setDebugToolTip()

	def setChecked(self, state):
		super(SelectOutputFolderAction, self).setChecked(state)

	def onMenuSelection(self, what, label):
		self.WHAAAAAAT = what
		self.setText(label)
		self.setChecked(True)
		self.typeChanged.emit(what)
		self._setDebugToolTip()

	def _setDebugToolTip(self):
		if qshot.DEBUGMODE:
			self.setToolTip('<i>what:</i><b>%s</b><br>%s' % (self.WHAAAAAAT, self.objectName()))

	def parent(self):
		# type: () -> ShotToolBar
		return super(SelectOutputFolderAction, self).parent()

	def __repr__(self):
		return "<SelectOutputFolderAction (%s) '%s' at %s>" % (
			self._category, self.objectName(), hex(id(self))
		)


class SelectOutputFolderMenu(qt.QMenu):
	selectedFolderOptioon = qt.Signal(str, str)
	def __init__(self, parent, parentPageEvilHack, category):
		super(SelectOutputFolderMenu, self).__init__(parent)

		# Evil hacking: This widget needs to know the parent page's project.
		# Conceivably this may be different project on the SAME page, so should
		# get it from the current selection (like on main task page) I honestly
		# don't remember if one of the widgets between this and the page also
		# knows the selection, but this is such a fucking mess that hasn't
		# changed since 2015 that we just do it the evil way rather than piling on
		# more and more hacks, like passing the page all the way down here
		self.parentPageEvilHack = parentPageEvilHack
		project = self.parentPageEvilHack.project
		actionGroup= qt.QActionGroup(self)

		def makeAction(label, what, checked=False):
			qth.makeAction(
				self, label,
				lambda: self.selectedFolderOptioon.emit(what, label),
				checkable = True,
				checked = checked,
				objectName = self.parentPageEvilHack.objectName() + '/SelectOutputFolderMenuAction' + what,
				actionGroup = actionGroup
			)

		stepnames = config_tasks.STEP_STATUS_CONFIG.step_gui_names  # type: dict[str, str] # type: ignore
		if category=='cache':
			custom_stepnames = {
				'animcache': 'AnimCache',
				'slaprender': 'SlapRender cache',
				'render': 'Render',
			}
			cache_steps = config_tasks.STEP_STATUS_CONFIG.cache_steps['default']  # type: dict[str, str] # type: ignore
			for step in cache_steps:
				if step in custom_stepnames:
					name = custom_stepnames[step]
				else:
					name = stepnames.get(step, step.capitalize()) + ' cache' # type: ignore
				makeAction(name, step)
		else:
			makeAction('Current Version', 'current_version', checked=True)
			playable_steps = config_tasks.STEPS3.get(
				'Shot', project['code'], playable=True
			)
			for step in playable_steps:
				if step in ('animatic', 'light'):
					continue
				name = stepnames.get(step, step.capitalize())
				if not name:
					if name in ('previz', 'layout', 'block', 'amim'):
						name += ' blast'
					else:
						name += ' render'

				makeAction(name, step)

	def parent(self):
		# type: () -> ShotToolBar
		return super(SelectOutputFolderMenu, self).parent()

from qshot.lib.qtemplates.pathobject import PathTemplate

def _get_menu_shotpath_compatibility_hack(VATT, shot):
	state = ShotExplorerState()
	if VATT in ('animdir', 'lightdir', 'cfxsimdir', 'compdir', 'vfxdir'):
		VATT = VATT.replace('dir', '_dir')
		setattr(state, VATT, True)
	elif VATT.startswith('cache'):
		state.cache_dir = True
		state.cache_step = VATT.replace('cache/', '')
	elif VATT.startswith('output'):
		state.output_dir = True
		state.output_step = VATT.replace('output/', '')
	else:
		state.seq_dir = True
	return get_shot_path(state, shot)

def get_shot_path(state, shot, what='', stepOverride2024=''):
	if what:
		qshot.RAISE_HELL('got what')
	tpl = PathTemplate(
		projectdir=shot['project']['path_root'],
		seq=shot['seqname'],
		shot=shot['code']
	)
	if state.anim_dir or what=='anim_' or stepOverride2024 in ('layout', 'block', 'anim'):
		shotpath = tpl.shot_workdir(step='anim')

	elif state.light_dir or stepOverride2024 in ('light','lightprep'):
		shotpath = tpl.shot_workdir(step='light')

	elif state.cfxsim_dir or stepOverride2024=='cfxsim':
		shotpath = tpl.shot_workdir(step='cfxsim')

	elif state.vfx_dir or stepOverride2024=='vfx':
		shotpath = tpl.shot_workdir(step='vfx')

	elif state.comp_dir or stepOverride2024=='comp':
		shotpath = tpl.shot_workdir(step='comp')

	elif state.cache_dir or stepOverride2024=='animcache':
		shotpath = tpl.cache(step=state.cache_step, folder=True)
		if not shotpath.exists():
			# Possibly not a main folder
			shotpath = shotpath.up(2)

	elif stepOverride2024 in ('slaprender', 'preview', 'render'):
			has_latest = []
			shotpath = tpl.output(
				step=stepOverride2024,
				version='latest' if stepOverride2024 in has_latest else 'FOOBARF',
				folder=True
			)
			shotpath = shotpath.replace('FOOBARF', '')
			if not shotpath.exists():
				# Possibly not a main folder
				shotpath = shotpath.up(2)

	elif state.output_dir:
		if state.output_step in ('output_current_version', 'current_version'):
			shotpath = shot['version_latest']['path_proxy'].parent
		else:
			step = state.output_step
			has_latest = [] # ['animcache', 'slaprender']
			shotpath = tpl.output(
				step=step,
				version='latest' if step in has_latest else 'FOOBARF',
				folder=True
			)
			shotpath = shotpath.replace('FOOBARF', '')
			if not shotpath.exists():
				# Possibly not a main folder
				shotpath = shotpath.up(2)
	else:
		shotpath = tpl.sequencedir()
	return shotpath



def _demo(exec_=True):
	from _init_qt import _init_qt
	qapp = _init_qt()

	from qshot.qt import all as qt
	from qshot.lib.qdebug.widgets import make_debug_hotkeys
	from qshot.core import DemoApplication
	import qshot.config.projects
	import qshot.gui.sidebar.sidebar_seqlist2 as seqlist

	project = qshot.config.projects.default_projects['sabeltann2']
	class APP(DemoApplication):
		id_2018 = ('dsd','sd')

	app = APP()
	mainWidget = qt.QWidget()
	mainLayout = qt.QHBoxLayout()
	mainWidget.setLayout(mainLayout)

	mainWidget.project = project
	make_debug_hotkeys(mainWidget)

	explorer = ShotExplorerWidget(
		mainWidget,
		parentPageEvilHack = mainWidget,
		#rootdir=os.path.dirname(__file__),
		SUBTAB_ARGS = {
			'page_type': 'Shot',
			'app_id': 's;ldkslk',
			'project': project,
			'projectname': project['code'],
		},
	)
	seqBrowser = seqlist.SeqBrowser2023(mainWidget, 'poof')
	seqBrowser.setFixedWidth(255)
	seqBrowser.setProject(project)
	seqBrowser.content.loadListWidget()

	def sequencesSelected(x):
		data = {
			'seqname': x[0]['code'],
			'projectname': 'sabeltann2',
			'entity_type': 'Shot',
			'code': 'foo',
			'project': project,
		}
		explorer.set_path(
			'Shot', '', data=[data],
			projectname='sabeltann2', seqname=x[0]['code'], shotname='foo'
		)
	seqBrowser.sequencesSelected.connect(sequencesSelected)

	mainLayout.addWidget(seqBrowser)
	mainLayout.addWidget(explorer)

	mainWidget.resize(800, 600)
	mainWidget.show()
	explorer.show()
	app.window = mainWidget
	if exec_:
		qapp.exec_()
	else:
		return mainWidget

# See top of this file for running demo
