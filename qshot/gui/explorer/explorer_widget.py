from __future__ import division
from qshot.qsix import basestring
import os, time, sys
from functools import partial
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

	import qshot.gui.explorer.explorer_widget as this
	this._demo()
	sys.exit(0)


from qshot.qsix import unicode, range2, reload
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import all as qt
tm = time.time()
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
from qshot import loggers
from qshot import Path, Path as QPath
import qshot.qt.spyder.lib.qthelpers as spy
import qshot.qt.spyder.explorer as spyder_explorer
import qshot.qt.spyder.icon_manager as ima
from qshot.qt import qtwidgets2 as qtw
import qshot.qt.gpl.message as popup_message
import qshot.config.tasks as config_tasks
import qshot.filesys.projectpaths
import qshot.qt.widgets.stateful as stateful
from qshot.lib.qdebug import typecheck
import qshot.apps.sm

from .explorer_config import _x
from . import explorer_config as ex
from . import explorer_paths
from . import fileinfo_widget

_log = loggers.getLogger(ex._LOGNAME+'.command')

if qshot.TYPE_CHECKING:
	from . import explorer_tab

class ExplorerTreeWidget(spyder_explorer.ExplorerTreeWidget):

	def open(self, fnames=None):
		"""Open files with the appropriate application"""
		self._log.debug('')

		if qshot._NAVIGATION_HELPER:
			from  qshot.filesys.launch_files import launch_files

			from qshot.gui.pages.entity_page import EntityPage
			EntityPage._signal_from_subtab_2019

		# OPEN FILE
		if fnames is None:
			fnames = self.get_selected_filenames()

		self.explorerOpen.emit({'files': fnames})

class ExplorerWidget(QtGui.QWidget):
	_log = loggers.getLogger(ex._LOGNAME+'.ExplorerWidget'+_x)

	"""Explorer widget"""
	sig_option_changed = QtCore.Signal(str, object)
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)
	explorerOpen = QtCore.Signal(dict)

	# jj: added rootdir; argument; default name_filters and valid_types to None
	def __init__(
		    self, parent,
			rootdir = '',
			name_filters = None, # type: list[str] | None
			valid_types = None, # type: list[str] | None
			show_all = False,
			show_cd_only = None, # type: bool | None  # show current directory only
			SUBTAB_ARGS = None,  # type: qshot.gui.pages.page_config.PageConfig | dict
			parentPageEvilHack = None, # type: qshot.gui.pages.entity_page.EntityPage
			objectName = ''
		):
		typecheck(rootdir, basestring)
		typecheck(name_filters, list)
		typecheck(valid_types, list)
		typecheck(show_all, bool)
		typecheck(show_cd_only, bool)

		# Evil refactor

		self.explorer_paths = explorer_paths.ExplorerPaths()

		super(ExplorerWidget, self).__init__(parent)
		self._log.debug('')
		if qshot._DEBUG_CLASS_DICTS:
			self.DICT = self.__dict__

		self.setWindowTitle('suppestua')
		if objectName:
			objectName += '/ExplorerW*dget'+_x
		else:
			objectName += 'ExplorerW*dget'+_x

		self.NAME = objectName
		self.setObjectName(objectName)

		self.parentPageEvilHack = parentPageEvilHack

		# jj: make valid_types optional
		valid_types = valid_types or [] # jj

		self.buildWidget(show_cd_only, show_all, name_filters, valid_types, rootdir, SUBTAB_ARGS)

	def parent(self):
		# type: () -> explorer_tab.ExploreTab
		return super(ExplorerWidget, self).parent()

	def buildWidget(
		    self,
			show_cd_only, # type: bool | None
			show_all, # type: bool
			name_filters, # type: list[str]
			valid_types,  # type: list[str]
			rootdir, # type: str
			SUBTAB_ARGS # type: qshot.gui.pages.page_config.PageConfig | dict
		):
		self._log.debug('')

		with ExplorerTreeWidget(
			    self, show_cd_only=show_cd_only
				) as self.treewidget:
			self.treewidget.setObjectName(self.NAME+'/treewidget')
			self.treewidget.setup(name_filters, valid_types, show_all)

			self.treewidget.on_selection_changed.connect(self.on_selection_changed)
			self.treewidget.explorerOpen.connect(self.explorerOpen)
			self.treewidget.dir_changed.connect(self.set_url_field)
			if rootdir:
				self.treewidget.set_current_folder(rootdir)
			# override standard menu
			self.treewidget.create_context_menu_actions = \
				lambda: _override__create_context_menu_actions(self.treewidget)

		vlayout = self.mainLayout = QtGui.QVBoxLayout()
		self.setLayout(vlayout)

		self.toolbar = self._add_toolbar(SUBTAB_ARGS)
		vlayout.addWidget(self.toolbar)

		splitter = stateful.StatefulSplitter(self, self.NAME+'/splitter')
		vlayout.addWidget(splitter)

		self._spacer = QtGui.QWidget(self)
		self._spacer.setObjectName(self.NAME+'/spacer')
		self._spacer.setSizePolicy(QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)

		self.tab_fileinfo = fileinfo_widget.FileInfoWidget(self)
		self.sub_panel = None
		self.tab_debug = None
		splitter.addWidget(self.treewidget)
		splitter.addWidget(self.tab_fileinfo)

		# no no no, this is bad! use enter key
		self.toolbar.adress_field.textChanged.connect(self.chdir)

		vlayout.setContentsMargins(0, 0, 0, 0) # ltrb
		splitter.setContentsMargins(0, 0, 0, 0)
		self.setContentsMargins(0, 9, 0, 0)

	def _add_toolbar(self, SUBTAB_ARGS):
		toolbar = ToolBar(
			self, self.treewidget, SUBTAB_ARGS,
			self.NAME+'/toolbar', self.parentPageEvilHack
		)
		toolbar.bookmarkSelected.connect(self.chdir)
		return toolbar

	def on_selection_changed(self, paths):
		self._log.nag('')
		if paths:
			if self.sub_panel:
				# Removed the tabs - only have self.tab_fileinfo now. Just keeping this in case I change my mind
				if self.sub_panel.currentIndex() == 0:
					self.tab_fileinfo.load(paths[0])
			else:
				self.tab_fileinfo.load(paths[0])

	def set_url_field(self, path, blockSignals=None):
		self._log.nag('')
		if blockSignals:
			self.toolbar.adress_field.blockSignals(True)
		self.toolbar.adress_field.setText(path)
		self.toolbar.adress_field.blockSignals(False)

	def load_debug_tab(self, text):
		self.tab_debug.load(text)

	def set_path(self, entity_type, what, data, set_button=False, **kwargs):
		qshot.RAISE_HELL('Implement on child')
		if what:
			qshot.RAISE_HELL('I guess we DO need the what arg then')
		self._log.debug('')
		self._shitfuck_args = locals().copy()
		data = data or self.entities

		if isinstance(data, dict):
			qshot.RAISE_HELL('data not dict')
			data = [data]

		self.explorer_paths.set_path(self, entity_type, what, data, **kwargs)

	def hide_widgets(self, yes_really_do_it_hack=True):
		if not yes_really_do_it_hack:
			return
		self._log.debug('')
		self.toolbar.hide()
		self.treewidget.hide()
		if self.sub_panel:
			self.sub_panel.hide()
		else:
			self.tab_fileinfo.hide()
		self._spacer.show()

	def show_widgets(self, yes_really_do_it_hack=True):
		if not yes_really_do_it_hack:
			qshot.RAISE_HELL('what sick joke is this')
			return
		self._log.nag('')
		self.toolbar.show()
		self.treewidget.show()
		if self.sub_panel:
			self.sub_panel.show()
		else:
			self.tab_fileinfo.show()
		self._spacer.hide()

	def do_set_folder_refactoring(
		    self, filepath, select_file='', show_warning=True,
		    show_create_dir=True, warning_text=''
		):
		self.explorer_paths.do_set_folder_refactoring(
			self, filepath, select_file,
			show_warning, show_create_dir, warning_text
		)

	def _go_up_to_existing_parent(self, dirpath):
		self.requested_path = dirpath = Path(dirpath)
		self.requested_path_exists = True
		self.nearest_parent = ''
		self.nearest_parent_exists = False

		if not os.path.exists(dirpath):
			self.requested_path_exists = False
			self.nearest_parent = dirpath
			# walk up to nearest existing
			i = 0
			while i < 20:
				i += 1
				self.nearest_parent = self.nearest_parent.parent
				if os.path.exists(self.nearest_parent):
					self.nearest_parent_exists = True
					break
		return self.nearest_parent

	def chdir(self, path, showHideWidgets=True, go_up_to_existing_parent=None, select_file=''):
		if self.toolbar.adress_field.hasFocus() and not os.path.exists(path):
			return

		if not path:
			self._log.debug('CHDIR abort - no path')
			return False
		self._log.debug('CHDIR '+path)
		# qvisten specific
		if os.getenv('USERDOMAIN', os.getenv('DOMAIN', '')).lower() != 'qvisten'\
		   and (not ':' in path.lower() or path.lower().startswith('q')):
			self.show_message('Qvisten only', timeout=500)
			self.hide_widgets(showHideWidgets)
			return False

		if not os.path.exists(path):
			if go_up_to_existing_parent:
				path = self._go_up_to_existing_parent(path)
				self.set_url_field(path, blockSignals=True)
				self.show_message(
					'Showing nearest existing parent folder', timeout=1000
				)

			else:
				self.show_message(
					u'<b>Missing folder:</b> {0} -  <a href="{0}">Create</a>'
					.format(path), timeout=4000
				)
				self.hide_widgets(showHideWidgets)
				self.set_url_field(path)
				return False
		else:
			self.show_message('')

		try:
			self.treewidget.chdir(path, select_file=select_file)
			#self.show_widgets(showHideWidgets)
			self.show_widgets(True)
			return True
		except Exception as err:
			self.show_message(u'OS Error: %s'%err)

			# find nearest existing parent
			parent = Path(path).parent
			i = 0
			while not parent.exists() and parent != parent.splitroot()[0] and i<100:
				parent = parent.parent
				i += 1
			try:
				self.treewidget.chdir(parent)
				self.show_widgets(True)
			except Exception as err:
				self.hide_widgets(showHideWidgets)
				self.show_message(u'Python error:\n'+unicode(err))
			return False

	def show_message(self, text='', timeout=1000, closable=True):
		self._log.debug(text)
		from qshot.qt.gpl.message import showPopup, hidePopup
		if not text:
			hidePopup(self)
			return

		pop = showPopup(self, text, timeout, closable=True)
		pop.linkClicked.connect(self._on_link_clicked)

		# goddamnit, this was hard:
		pos_x = (self.width() // 2) - (pop.width() // 2)
		#pos_y = self.height() - 20 - pop.height()
		pos_y = 40
		globalPoint = self.mapToGlobal(QtCore.QPoint(pos_x, pos_y))
		windowPoint = self.window().mapFromGlobal(globalPoint)
		pop.updatePosition(windowPoint)
		pop.show()

	def _on_link_clicked(self, link):
		self._log.debug(link)
		self.show_message('')

		if link=='x':
			return

		try:
			Path(link).mkdir()
		except Exception as err:
			self.show_message(unicode(err))
			return

		if hasattr(self, '_shitfuck_args'):
			# bunch of QShot specific hacksz
			args = self._shitfuck_args
			args.update(args.pop('kwargs'))
			args.pop('self')
			self.set_path(**args)

	def _debug_info(self):
		exploreTab = self.parent()
		info = {"ERRLOG: ": self._shitfuck_args['kwargs']}
		info['ERRLOG: '].update({
			'self.what': self.what,
			'exploreTab': exploreTab._WIDGETNAMEX
		})
		return info


class ToolBar(QtGui.QToolBar):
	bookmarkSelected = QtCore.Signal(str)
	_log = loggers.getLogger(ex._LOGNAME+'.ToolBar')

	def __init__(self, parent, treeWidget, SUBTAB_ARGS, objectName, parentPageEvilHack):
		super(ToolBar, self).__init__(parent)
		self.NAME = objectName
		self.setObjectName(objectName)
		self.parentPageEvilHack = parentPageEvilHack

		self._log.debug('')
		self.DICT = self.__dict__
		self.treewidget = treeWidget # hack
		self.SUBTAB_ARGS = SUBTAB_ARGS or {}

		self.setIconSize(QtCore.QSize(16, 16))
		self.setFixedHeight(30)

		self._setup_navigation_actions()

		self.addWidget(QtGui.QLabel(' '))
		def open_dir(*x):
			path = Path(self.adress_field.text())
			if not path.exists():
				for i in range2(20):
					path = path.parent
					if path.exists():
						path.startfile()
						break
			else:
				path.startfile()

		self.open_folder_action = spy.create_action(
			self, ' Open ',
			icon = qicons2.folder_open.getQIcon(),
			triggered = open_dir
		)
		self.addAction(self.open_folder_action)

		self.adress_field = QtGui.QLineEdit(self)
		self.adress_field.setMinimumWidth(180)
		self.addWidget(self.adress_field)

		self.addWidget(qtw.Label('  '))
		self.addHelpButton()
		self.addBookmarkButton()

		if self.SUBTAB_ARGS.get('page_type') == 'Task':
			self.buttons = {}
		else:
			self._setup_buttons()

	def parent(self):
		# type: () -> explorer_widget.ExplorerWidget
		return super(ToolBar, self).parent()

	def _setup_navigation_actions(self):
		def go_to(slot):
			# treewidget is hidden when trying to go to folders that dont exist
			# this is a cheap hack to ensure that the widget becomes visible again
			# when pressing the navigation buttons
			# actually, we may not need this
			self._log.debug('go to %s'%slot)
			changed_dir = slot()
			if changed_dir:
				self.parent().treewidget.show()
				self.parent()._spacer.hide()
			else:
				self.parent().treewidget.hide()
				self.parent()._spacer.show()

		self.previous_action = spy.create_action(
			self, text='',
			icon=spy.get_icon('previous.png'),
			triggered = lambda: go_to(self.treewidget.go_to_previous_directory)
		)
		self.addAction(self.previous_action)
		self.previous_action.setEnabled(False)
		self.treewidget.set_previous_enabled.connect(self.previous_action.setEnabled)

		self.next_action = spy.create_action(
			self, '',
			icon=spy.get_icon('next.png'),
			triggered = lambda: go_to(self.treewidget.go_to_next_directory)
		)
		self.addAction(self.next_action)
		self.next_action.setEnabled(False)

		self.treewidget.set_next_enabled.connect(self.next_action.setEnabled)

		parent_action = spy.create_action(
			self, text='',  icon=spy.get_icon('up.png'),
			triggered = lambda: go_to(self.treewidget.go_to_parent_directory)
		)
		self.addAction(parent_action)

	def _setup_buttons(self):
		pass

	def addHelpButton(self):
		def foo():
			import webbrowser
			webbrowser.open_new_tab('https://coda.io/d/Qvisten_diKOJDJdz3O/Qshot-FileBrowser_su8y2#_lu-2z')
		butt = qtw.PushButton(
			self,
			icon=qicons.icons.kukmerke.QIcon,
			clicked=foo, fixedSize=(20,20),
			flat=True
		)
		self.addWidget(butt)

	def addBookmarkButton(self):
		#self._log.debug('')
		butt = qtw.PushButton(
			self,
			icon=qicons.icons.bookmark.QIcon,
			fixedSize=(20,20),
			flat=True
		)
		self.addWidget(butt)
		def get_current_path():
			return self.adress_field.text()
		from qshot.gui.explorer.bookmarks import BookmarkMenu
		bookmarkMenu = BookmarkMenu(self, get_current_path)
		bookmarkMenu.bookmarkSelected.connect(self.bookmarkSelected)
		butt.setMenu(bookmarkMenu)

def _override__create_context_menu_actions(self):
	"""Create context menu actions"""
	_log.debug('')
	actions = []
	fnames = self.get_selected_filenames()
#	new_actions = self.create_file_new_actions(fnames)

	if actions:
		actions.append(None)
	if not fnames:
		actions += self.create_folder_manage_actions([self.history[-1]])
	elif os.path.isdir(fnames[0]):
		actions += self.create_folder_manage_actions([fnames[0]],
		                                             console_commands=False)
	else:
		actions += _override_create_file_manage_actions(self, fnames)

#	else:
#		actions += _override_create_file_manage_actions(self, fnames)

	if actions:
		actions.append(None)
	return actions

# @qshot.core.override is some completely forgotten refactor, I think.
# Only used by QLoad's Explorer context menu
@qshot.core.override
def _override_create_file_manage_actions(self, fnames, actions=None):
	"""Return file management actions"""
	_log.debug('')

	actions = actions or []
	if 'maya' in sys.executable.lower():
		if not hasattr(self, 'app'):
			self.app = qshot.core.get_app_from_parent(self)  # APP OK 2018-10-27

		import qload.constants as c

		isMayaFile = fnames[0].lower().split('.')[-1] in ('mb','ma')
		if isMayaFile:
			icon = (qicons.filetypes.ma if fnames[0].endswith('.mb')
			        else qicons.filetypes.mb).QIcon
		else:
			icon = qicons.filetypes.document.QIcon


		callback_args = {
			'context': None,
			'filepath': fnames[0],
			'pass_filepath_to_integrator': True,
			'ignoreStupidContext': True
		}

		for integrator, label, icon in [
			(c.OPEN_FILE,      'Load',               qicons.qshot.maya3_open.QIcon),
			(c.IMPORT_FILE,    'Import',             qicons.qshot.maya3_import.QIcon),
			(c.REFERENCE_FILE, 'Create Reference',   qicons.qshot.maya3_reference.QIcon),
			(c.LAUNCH_FILE,    'Launch in New Maya', qicons.qshot.maya_launch_20.QIcon)
		]:
			action = spy.create_action(
				self, label, "self.app._execute_qload_command('%s')" % integrator, icon,
				triggered = lambda *x: self.app._execute_qload_command(
					integrator, callback_args
				)
			)
			actions.append(action)

	if Path(fnames[0]).ext2=='nk':
		for label, program in [('Nuke', 'nuke'), ('NukeX', 'nukex'),
							   ('Nuke Assist', 'nukeassist')]:
			actions.append(
				spy.create_action(self, text=label,
								  triggered = lambda x, pr=program: \
								  self.explorerOpen.emit({'program': pr, 'files': fnames}),
								  icon=qicons.apps.nuke.QIcon))

	if Path(fnames[0]).ext2=='hip': # hda?
		for label, program in [('Houdinic Core', 'houdinicore'),
							   ('Houdini FX', 'houdinifx')]:
			actions.append(
				spy.create_action(self, text=label,
								  triggered = lambda x, pr=program: \
								  self.explorerOpen.emit({'program': pr, 'files': fnames}),
								  icon=qicons.logos.houdini.QIcon))

	actions += [None]
	actions += [
		None,
		spy.create_action(self, "Open Parent Folder",
	                     triggered=partial(selectfiles, fnames),
	                     icon=ima.icon2('folder')),
		spy.create_action(self, "Copy Path to Clipboard",
	                     triggered=partial(copy_path, fnames))
	]
	return actions

def selectfiles(fnames):
	for f in fnames:
		Path(f).selectfile()

def copy_path(filenames):
	clipboard = QtGui.QApplication.clipboard()
	clipboard.setText('\n'.join(filenames))
	_log.debug(unicode(filenames))


class DirTypeAction(QtGui.QAction):
	def __repr__(self):
		return "<DirTypeAction '%s' at %s>" % (self.objectName(), hex(id(self)))


def getShotFolderPaths(project, category):
	# mostly the same as SelectOutputFolderMenu, just refactoring so that it works with
	# folder context menu in shot page. Will merge code afterwards
	things = []
	stepnames = config_tasks.STEP_STATUS_CONFIG.step_gui_names
	if category=='cache':
		custom_stepnames = {
			'animcache': 'AnimCache',
			'slaprender': 'SlapRender cache',
			'render': 'Render',
		}
		cache_steps = config_tasks.STEP_STATUS_CONFIG.cache_steps['default']
		for step in cache_steps:
			if step in custom_stepnames:
				name = custom_stepnames[step]
			else:
				name = stepnames.get(step, step.capitalize()) + ' cache'
			things.append((name,  'cache/'+step))
	else:
		#makeAction('Current Version', 'current_version', checked=True)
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

			things.append((name,  'output/'+step))
	return things


def _demo():
	from _init_qt import _init_qt
	qapp = _init_qt()

	from qshot.lib.qdebug.widgets import make_debug_hotkeys
	import qshot.config.projects
	reload(qshot.config.projects)
	import qshot.gui.sidebar.sidebar_seqlist2 as seqlist
	reload(seqlist)

	project = qshot.config.projects.default_projects['sabeltann2']

	mainWidget = ExplorerWidget(
		None,
		parentPageEvilHack=None,
		rootdir=r'S:\pipeline\resources\filetypes',
		SUBTAB_ARGS={
			'page_type': 'Shot',
			'app_id': 's;ldkslk',
			'project': project,
			'projectname': project['code'],
		},
	)
	make_debug_hotkeys(mainWidget)

	mainWidget.resize(800, 600)
	mainWidget.show()
	qapp.exec_()

# See top of this file for running demo
