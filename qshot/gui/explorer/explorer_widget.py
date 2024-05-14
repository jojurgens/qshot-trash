from __future__ import division
import os, time, sys
from functools import partial
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------


if __name__=='__main__':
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
import qshot.config.tasks as config_tasks
import qshot.filesys.projectpaths
from qshot.filesys import constants as ppk
import qshot.qt.widgets.stateful as stateful
import qshot.sm
from qshot.qt import qtwidgets2 as qtw

from .explorer_config import _x
from . import explorer_config as ex
from . import explorer_paths
from . import fileinfo_widget

_log = loggers.getLogger(ex._LOGNAME+'.command')

if qshot.TYPE_CHECKING:
	from . import explorer_tab


class AdressBar(QtGui.QToolBar):
	_log = loggers.getLogger(ex._LOGNAME+'.AdressBar')

	def __init__(self, parent, treeWidget, SUBTAB_ARGS):
		self._log.debug('')
		super(AdressBar, self).__init__(parent)

		self.treewidget = treeWidget # hack
		self.SUBTAB_ARGS = SUBTAB_ARGS
		self.setStyleSheet('{background-color:red}')

		self.setIconSize(QtCore.QSize(16, 16))
		self.setFixedHeight(30)

		self._setup_navigation_actions()

		self.adress_field = QtGui.QLineEdit(self)
		self.adress_field.setMinimumWidth(180)
		self.setToolTip('Open curent root folder')

		self.addWidget(self.adress_field)

		# jj: added open folder action
		self.addWidget(QtGui.QLabel(' '))
		def open_dir():
			os.startfile(self.adress_field.text())

		ac = spy.create_action(
			self, ' Open ',
			icon=qicons.folder_open.getQIcon(),
			triggered=open_dir
		)
		self.addAction(ac)

	def _setup_navigation_actions(self):
		self._log.debug('')
		def go_to(slot):
			# threewidget is hidden when trying to go to folders that dont exist
			# this is a cheap hack to ensure that the widget becomes visible again
			# when pressing the navigation buttons
			# actually, we may not need this
			changed_dir = slot()
			if changed_dir:
				self.parent().treewidget.show()
				self.parent().spacer.hide()
			else:
				self.parent().treewidget.hide()
				self.parent().spacer.show()

		self.previous_action = spy.create_action(
			self, text='',
			icon=spy.get_icon('previous.png'),
			triggered = lambda: go_to(self.treewidget.go_to_previous_directory)
		)
		self.addAction(self.previous_action)
		self.previous_action.setEnabled(False)
		self.treewidgetset_previous_enabled.connect(self.previous_action.setEnabled)

		self.next_action = spy.create_action(
			self, '',
			icon=spy.get_icon('next.png'),
			triggered = lambda: go_to(self.treewidget.go_to_next_directory)
		)
		self.addAction(self.next_action)
		self.next_action.setEnabled(False)
		self.treewidget.set_next_enabled.connect(self.next_action.setEnabled)

		parent_action = spy.create_action(
			self, text='',
			icon=spy.get_icon('up.png'),
			triggered = lambda: go_to(self.treewidget.go_to_parent_directory)
		)
		self.addAction(parent_action)

class ExplorerTreeWidget(spyder_explorer.ExplorerTreeWidget):

	def open(self, fnames=None):
		"""Open files with the appropriate application"""
		self._log.debug('')

		if qshot._NAVIGATION_HELPER:
			from  qshot.filesys.launch_files import launch_files

			from qshot.gui.pages.entity_page import EntityPage
			EntityPage._signal_from_subtab_2019
			#project = self.parent().parent().parentPageEvilHack.project # jadda jadda jadda
			#qshot.filesys.launch_files.launch_files(project['code'], fnames)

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
		    self, parent, APPX,
			rootdir = '',
			name_filters = None, # type: list[str] | None
			valid_types = None, # type: list[str] | None
			show_all = False,
			show_cd_only = None, # type: bool | None  # show current directory only
			show_toolbar = True,
			show_icontext = True,
			projectname_HACK = '',
			SUBTAB_ARGS = None,  # type: qshot.gui.pages.page_config.PageConfig
			parentPageEvilHack = None, # type: qshot.gui.pages.entity_page.EntityPage
			objectName = ''
		):
		super(ExplorerWidget, self).__init__(parent)
		self._log.debug('')
		self.DICT = self.__dict__
		assert isinstance(APPX, (qshot.core.Application, qshot.core.Application2))
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ExplorerWidget'+_x) # only needed for popup, should fix

		self.setWindowTitle('suppestua')
		if objectName:
			objectName += '/ExplorerW*dget'+_x
		else:
			objectName += 'ExplorerW*dget'+_x
		self.NAME = objectName
		self.setObjectName(objectName)

		self.projectname, self.seqname, self.shotname, self.what = '','','',''
		self.projectpaths = None
		self.entities = None
		self.WHAT_HACK = None
		self.WHAT_HACK_2 = None # solan tasks hack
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
			SUBTAB_ARGS # type: qshot.gui.pages.page_config.PageConfig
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

		self.toolbar = self._add_toolbar(SUBTAB_ARGS)
		vlayout = self.mainLayout = QtGui.QVBoxLayout()
		self.setLayout(vlayout)

		if ex._ADRESSBAR:
			self.adress_bar = AdressBar(self, self.treewidget, SUBTAB_ARGS)
			vlayout.addWidget(self.adress_bar)
		vlayout.addWidget(self.toolbar)

		splitter = stateful.StatefulSplitter(self, self.NAME+'/splitter')
		vlayout.addWidget(splitter)

		self.spacer = QtGui.QWidget(self)
		self.spacer.setObjectName(self.NAME+'/spacer')
		self.spacer.setSizePolicy(QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)

		self.tab_fileinfo = fileinfo_widget.FileInfoWidget(self, self.appx)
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
		return toolbar

	def on_selection_changed(self, paths):
		self._log.nag('')
		if paths:
			if self.sub_panel:
				# Removed the tabs - only have self.tab_fileinfo now. Just keeping this in case I change my mind
				if self.sub_panel.currentIndex() == 0:
					self.tab_fileinfo.load(paths[0])
				elif self.tab_svn:
					self.tab_svn.load(paths[0])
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
		if what:
			qshot.RAISE_HELL('I guess we DO need the what arg then')
		self._log.debug('')
		self._shitfuck_args = locals().copy()
		if not data or data[0].get('projectname') not in ('solan2','solan3','hakkebakke'):
			self.toolbar.set_button_visibility(entity_type)

		# why this happen w data on solan? Does it happen anywhere else?
		if not data:
			data = self.entities

		if isinstance(data, dict):
			qshot.RAISE_HELL('data not dict')
			data = [data]

		if entity_type==qshot.constants.DEADLINE_PAGETYPE:
			path = data[0]['OutDir'].split(',')
			if path:
				path = QPath(path[0])
				if path.isfile():
					path = path.parent
				self.show_widgets(yes_really_do_it_hack=True)
				if all([os.name=='nt',
						path[0] in ('/', '\\'), path[1] not in ('/', '\\')]):
					path = '/' + path
				self.chdir(path)
			else:
				self.hide_widgets()
			return

		what = self.toolbar.selected_buttons[entity_type]
		# todo: whole what/self.what thing is confusing
		# todo: This is all just one gigantic spaghetti code cluster fuck
		if set_button and self.toolbar.buttons:

			if entity_type in ('Shot','Task'):
				if what in ('block', 'anim', 'light'):
					self._log.debug('setChecked animdir button')
					self.toolbar.buttons['animdir'].setChecked(True)
					self.what = ppk.ANIMDIR
				elif what == 'render':
					self._log.debug('setChecked output_render button')
					self.toolbar.buttons['output_render'].setChecked(True)
					self.what = ppk.OUTPUT_RENDER
				elif what=='comp':
					self._log.debug('setChecked compdir button')
					self.toolbar.buttons['compdir'].setChecked(True)
					self.what = ppk.COMPDIR

		explorer_paths.set_path(self, entity_type, what, data, **kwargs)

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
		self.spacer.show()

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
		self.spacer.hide()

	def do_set_folder_refactoring(
		    self, filepath, select_file='', show_warning=True,
		    show_create_dir=True, warning_text=''
		):
		explorer_paths.do_set_folder_refactoring(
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

	def chdir(self, path, showHideWidgets=True, go_up_to_existing_parent=None):
		if self.toolbar.adress_field.hasFocus() and not os.path.exists(path):
			return
		self,showHideWidgets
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
				if not path:
					self.appx.gui.hidePopupThing()
				self.set_url_field(path, blockSignals=True)
				self.show_message(
					'  Missing folder: <b>%s</b><br>'
					'(Showing nearest existing parent)' % self.requested_path,
					timeout=4000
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
			if hasattr(self.appx.gui, 'hidePopupThing'):
				self.appx.gui.hidePopupThing()
			else:
				self.appx.gui.hidePopup()

		try:
			self.treewidget.chdir(path)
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
		self.appx.gui.hidePopup()

		popup = self.appx.gui.showPopupThing(text,
		                                     point=QtCore.QPoint(0,0),
		                                     closable=True)
		popup.linkClicked.connect(self._on_link_clicked)

		# goddamnit, this was hard:
		pos_x = (self.width()//2)-(popup.width()//2)
		globalPoint = self.mapToGlobal(QtCore.QPoint(pos_x, 30))
		windowPoint = self.window().mapFromGlobal(globalPoint)
		popup.updatePosition(windowPoint)
		popup.show()

	def _on_link_clicked(self, link):
		self._log.debug(link)
		self.appx.gui.hidePopupThing()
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

			if 'solan' in link and 'xsheet' in link:
				# we could use lots of warnings likethis
				QtGui.QMessageBox.information(
					self, 'Creating X-Sheets',
					('The X-Sheet folder has been created. To set up the actual '
					 'X-Sheet Dragon project, go to the DragonFrame tab on the Sequence page')
				)

	def _debug_info(self):
		exploreTab = self.parent()
		info = {"ERRLOG: ": self._shitfuck_args['kwargs']}
		info['ERRLOG: '].update({
			'self.what': self.what,
			'exploreTab': exploreTab._WIDGETNAMEX
		})
		return info

class ToolBar(QtGui.QToolBar):
	_log = loggers.getLogger(ex._LOGNAME+'.ToolBar')

	def __init__(self, parent, treeWidget, SUBTAB_ARGS, objectName, parentPageEvilHack):
		super(ToolBar, self).__init__(parent)
		self.NAME = objectName
		self.setObjectName(objectName)
		self.parentPageEvilHack = parentPageEvilHack

		self._log.debug('')
		self.DICT = self.__dict__
		self.treewidget = treeWidget # hack
		self.SUBTAB_ARGS = SUBTAB_ARGS

		self.setIconSize(QtCore.QSize(16, 16))
		self.setFixedHeight(30)
		self.selected_buttons = {
			'Shot': ppk.SEQDIR,
			'Asset': 'assetdir',
			'Version': 'imageseq'
		}

		if not ex._ADRESSBAR:
			self._setup_navigation_actions()

			# jj: added open folder action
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
		if ex._ADRESSBAR:
			self.adress_field.hide()
		else:
			self.adress_field.setMinimumWidth(180)
			self.addWidget(self.adress_field)

		self.addWidget(qtw.Label(' '))
		self.addHelpButton()

		if self.SUBTAB_ARGS['page_type'] == 'Task':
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
				self.parent().spacer.hide()
			else:
				self.parent().treewidget.hide()
				self.parent().spacer.show()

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


	def _switch_dir(self, entity_type, what, **kwargs):
		if what=='dingaDangDong':
			what = 'cache/animcache'
		self.WHAT_HACK = what
		self.selected_buttons[entity_type] = what
		parent = self.parent() # type: ExplorerWidget
		parent.set_path(
			entity_type, '', data=None, change_shot=False, caller='ToolBar', **kwargs
		)

	def _setup_buttons(self):
		self.buttons = {}
		self.buttons2 = {'Asset': {}, 'Sequence':{}, 'Shot':{}, 'Take': {}, 'Render': {}, 'Version': {}}
		self.addWidget(QtGui.QLabel('   '))
		self.actionGroup= QtGui.QActionGroup(self)

		for entity_type, category in (
			['Sequence', self._get_buttons__sequence()],
			['Shot',     self._get_buttons__shot()],
			['Render',   self._get_buttons__render()],
			['Take',     self._get_buttons__take()],
			['Version',  self._get_buttons__version()]
			):
			for (name, code) in category:
				action = spy.create_action(
					self, text = name,
					action_class = DirTypeAction,
					objectname = self.NAME + '/' + code,
					triggered = partial(self._switch_dir, entity_type, code)
				)
				action.entity_type = entity_type
				self.addAction(action)
				action.setCheckable(True)
				self.buttons[code] = action
				self.buttons2[entity_type][code] = action
				self.actionGroup.addAction(action)
				action.setVisible(False)
				self.actionGroup.addAction(action)

		if self.SUBTAB_ARGS['page_type']=='Shot':
			for category in ('cache', 'output'):
				action = SelectOutputFolderAction(
					'Cache' if category=='cache' else 'Current Version',
					self, self.parentPageEvilHack, category,
					self.objectName() + '/category'
				)
				action.triggered[bool].connect(
					lambda x, ac=action: self._switch_dir('Shot', ac.WHAAAAAAT)
				)
				action.typeChanged.connect(lambda typ: self._switch_dir('Shot', typ))
				self.addAction(action)
				self.buttons[category] = action
				self.buttons2['Shot'][category] = action
				self.actionGroup.addAction(action)

	def _get_buttons__shot(self):
		projectname = self.SUBTAB_ARGS['projectname']

		names_codes = []
		if projectname=='solan':
			names_codes = (
				('Sequence',    ppk.SEQDIR),
				('Shot',        ppk.SHOTDIR),
				('Comp',        ppk.COMPDIR),
				('Comp Output', ppk.OUTPUT_COMP),
				('Plate',      'plate'),
			)
		elif projectname in qshot.sm._GRINI_MOVIES:
			names_codes = (
				('Sequence',   'seq_dir'),
				('Shot',       'shot_dir'),
				('Takes',      'scene_dir'),
				('Plates',     'plate_root'),
				('Comp',       'comp_dir'),
				#('Comp Output','output_comp'),
				('Editorial',  'editorial_dir'),
				('X-Sheet',    'xsheet_dir'),
			)
		else:
			names_codes = [
				('Sequence',    ppk.SEQDIR),
				('Anim',        ppk.ANIMDIR),
				('Light',       ppk.LIGHTDIR),
				('CfxSim',      'cfxsimdir'),
				('Vfx',         'vfxdir'),
				('Comp',        ppk.COMPDIR)
			]
		return names_codes

	def _get_buttons__sequence(self):
		projectname = self.SUBTAB_ARGS['projectname']

		names_codes = []
		if projectname in qshot.sm._GRINI_MOVIES:
			names_codes = (
				('Sequence','seqdir'),
				('X-Sheets','xsheet'),
				('Editorial','editorial'),
				('Audio','audio')
			)
		return names_codes

	def _get_buttons__render(self):
		return (
			('SourceFile','sourcefile'),
			('Ass','ass'),
			('Output','output')
		)

	def _get_buttons__take(self):
		return (
			('.dgn',  'scene_dir'),
			('Tests', 'test_dir'),
			('Take',  'take_dir'),
			('Backup','backup_dir'),
			('Hq',    'hq_dir'),
			('X1','x1'),
			('X2','x2'),
			('X3','x3')
		)

	def _get_buttons__version(self):
		return (
			('Image Sequence',  'imseq'),
			('Movie', 'movie')
		)

	def set_shot_enabled(self, on_off):
		self._log.debug('set_shot_enabled %s'%on_off)
		for widget in self.buttons.values():
			widget.setEnabled(on_off)

	def set_button_visibility(self, entity_type):
		if not self.buttons:
			return
		self._log.nag('set_button_visibility %s'%entity_type)
		for k, thing in self.buttons.items():
			thing.setVisible(thing.entity_type==entity_type)

##		if entity_type == 'Asset':
##			self.dev_checkBox.setEnabled(True)
##			self.dev_checkBox.setText('dev')
##			self.dev_checkBox.setMaximumHeight(22)
##			self.dev_checkBox.setMaximumWidth(222)
##		elif entity_type=='Shot':
##			pass
##			#self.dev_checkBox.setEnabled(False)
##			#self.dev_checkBox.setText('')
##			#self.dev_checkBox.setMaximumHeight(1)
##			#self.dev_checkBox.setMaximumWidth(1)
##		else:
##			return

		select = self.selected_buttons[entity_type]
		self._setCheckedStateWithCompatibilityFix2024(entity_type, select)

	def _setCheckedStateWithCompatibilityFix2024(self, entity_type, select):
		if select in (
			'dingaDangDong',
			ppk.OUTPUT_CACHE_ANIM,
			ppk.OUTPUT_ASSETSIM,
			ppk.OUTPUT_RENDER,
			ppk.OUTPUT_COMP
		):
			self.setCheckState(self.buttons2[entity_type]['cache'])
		elif select.startswith('output') or select=='current_version':
			self.setCheckState(self.buttons2[entity_type]['output'])
		elif select in self.buttons2[entity_type]:
			self.setCheckState(self.buttons2[entity_type][select])
		elif select=='shotdir':
			# 2024-04: shotdir removed, so just avoid errors here by selecting
			# new default if shotdir has been saved to preferences
			self.setCheckState(self.buttons2['Shot']['seqdir'])

	def setCheckState(self, checked_button):
		"""Set check state on all buttons (we have buttons for all entity_types, with
		the ones for the active type currently visible, so we need to make sure
		that none of the none-visible ones is selected)"""
		self._log.debug(str(checked_button))
		if not self.buttons:
			return
		for name, butt in self.buttons.items():
			if butt is not checked_button:
				butt.blockSignals(True)
				butt.setChecked(False)
				butt.blockSignals(False)
##			else:
##				butt
		checked_button.blockSignals(True)
		checked_button.setChecked(True)
		checked_button.blockSignals(False)
		# QtGui.QApplication.instance().processEvents()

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


class SideBar(QtGui.QFrame):
	_log = loggers.getLogger(ex._LOGNAME+'.SideBar')

	def __init__(self, parent, objectName):
		super(SideBar, self).__init__(parent)
		self.NAME = objectName
		self.setObjectname(objectName)

		sidebar = self
		sidebar.setFixedWidth(20)
		sidebar.setContentsMargins(0,0,0,0)

		sidebarLayout = QtGui.QVBoxLayout()
		sidebarLayout.setMargin(0)
		sidebar.setLayout(sidebarLayout)

		butt1 = QtGui.QPushButton(self)
		butt2 = QtGui.QPushButton(self)
		butt1.setIcon(QtGui.QIcon(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\applications\maya.png"))
		butt2.setIcon(QtGui.QIcon(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\applications\maya_new.png"))

		for butt in (butt1, butt2):
			butt.setFlat(True)
			sidebarLayout.addWidget(butt)
			butt.setFixedWidth(16)
		self.hide()

		spacer = QtGui.QWidget(self)
		spacer.setObjectName(self.NAME+'/spacer')
		spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sidebarLayout.addWidget(spacer)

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


class SelectOutputFolderAction(QtGui.QAction):
	entity_type = 'Shot'
	typeChanged = QtCore.Signal(str)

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
		self.typeChanged.emit(what)
		self._setDebugToolTip()

	def _setDebugToolTip(self):
		if qshot.DEBUGMODE:
			self.setToolTip('<i>what:</i><b>%s</b><br>%s' % (self.WHAAAAAAT, self.objectName()))

	def parent(self):
		# type: () -> ToolBar
		return super(SelectOutputFolderAction, self).parent()

	def __repr__(self):
		return "<SelectOutputFolderAction (%s) '%s' at %s>" % (
			self._category, self.objectName(), hex(id(self))
		)


import qshot.qt.qthelpers as qth

class SelectOutputFolderMenu(QtGui.QMenu):
	selectedFolderOptioon = QtCore.Signal(str, str)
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
		actionGroup= QtGui.QActionGroup(self)

		def makeAction(label, what, checked=False):
			qth.makeAction(
				self, label,
				lambda: self.selectedFolderOptioon.emit(what, label),
				checkable = True,
				checked = checked,
				objectName = self.parentPageEvilHack.objectName() + '/SelectOutputFolderMenuAction' + what,
				actionGroup = actionGroup
			)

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
				makeAction(name,  'cache/'+step)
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

				makeAction(name,  'output/'+step)

	def parent(self):
		# type: () -> ToolBar
		return super(SelectOutputFolderMenu, self).parent()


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
	import _init_qt
	qapp = _init_qt.startup()

	from qshot.qt import all as qt
	from qshot.lib.qdebug.widgets import make_debug_hotkeys
	from qshot.core import DemoApplication
	import qshot.config.projects
	reload(qshot.config.projects)
	import qshot.gui.sidebar.sidebar_seqlist2 as seqlist
	reload(seqlist)

	project = qshot.config.projects.default_projects['sabeltann2']
	class APP(DemoApplication):
		id_2018 = ('dsd','sd')

	app = APP()
	mainWidget = qt.QWidget()
	mainLayout = qt.QHBoxLayout()
	mainWidget.setLayout(mainLayout)

	mainWidget.project = project
	make_debug_hotkeys(mainWidget)

	explorer = ExplorerWidget(
		mainWidget,
		APPX=app,
		parentPageEvilHack=mainWidget,
		rootdir=os.path.dirname(__file__),
		SUBTAB_ARGS={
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
	app.window = mainWidget
	qapp.exec_()
