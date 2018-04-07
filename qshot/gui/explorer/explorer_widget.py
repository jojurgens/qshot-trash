# -*- coding: utf-8-*-

import os, time, sys
from qshot.qt import QtGui, QtCore, Qt, assertParent
tm = time.time()
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
from qshot.lib.qpath import Path
import qshot.qt.spyder.explorer as ex
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.projectpaths
import qshot.qt.widgets.stateful as stateful
import qshot.gui.explorer.explorer_widget_scratch as scratch
import qshot.gui.explorer.fileinfo_widget as fileinfo_widget

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname('_EXPLORER')
_log = _loggers.register_logger(_LOGNAME).debug
ADRESSBAR = False


##class PathCompleterLineEdit(QtGui.QLineEdit):
##	def __init__(self, parent):
##		super(PathCompleterLineEdit, self).__init__(parent)
##		self.dirModel = dirModel = QtGui.QFileSystemModel()
##		dirModel.setRootPath(QtCore.QDir.currentPath())
##		dirModel.setFilter(QtCore.QDir.AllDirs | QtCore.QDir.NoDotAndDotDot | QtCore.QDir.Files)
##		dirModel.setNameFilterDisables(0)
##		self.completer = completer = QtGui.QCompleter(dirModel,self)
##		completer.setModel(dirModel)
##		#print dir(completer)
##		completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
##		self.setCompleter(completer)
##
##	def setText(self, path):
##		index = self.dirModel.setRootPath(path)
##		super(PathCompleterLineEdit, self).setText(path)
##		self.completer.popup().setRootIndex(index)
##		#self.dirModel.setRootPath(path)
PathCompleterLineEdit = QtGui.QLineEdit



class Svn(object):
	_client = None

	@property
	def client(self):
		if not self._client:
			import qshot.programs.subversion.svn as svn
			self._client = svn.Client()
		return self._client

	def get_log(limit):
		import qsvn.svnLog as log
		log

class AdressBar(QtGui.QToolBar):
	_info, _debug, _debug2, _debug3 = \
	    _loggers._make_sidebar_loggers2('_EXPLORER', '_EXPLORER.AdressBar')

	def __init__(self, parent, treeWidget, SUBTAB_ARGS):
		self._debug('')
		super(AdressBar, self).__init__(parent)

		self.treewidget = treeWidget # hack
		self.SUBTAB_ARGS = SUBTAB_ARGS
		self.setStyleSheet('{background-color:red}')

		self.setIconSize(QtCore.QSize(16, 16))
		self.setFixedHeight(30)

		self._setup_navigation_actions()

		self.adress_field = PathCompleterLineEdit(self)
		self.adress_field.setMinimumWidth(180)
		if CONFIG.IS_DEV:
			self.setToolTip('fd489')
		else:
			self.setToolTip('Open curent root folder')

		self.addWidget(self.adress_field)

		# jj: added open folder action
		self.addWidget(QtGui.QLabel(' '))
		def open_dir():
			os.startfile(self.adress_field.text())
		self.open_folder_action = ex.create_action(self, '',
				                                   icon=qicons.folder_open.getQIcon(),
				                                   triggered=open_dir)
		self.addAction(self.open_folder_action)


	def _setup_navigation_actions(self):
		self._debug('')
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

		self.previous_action =\
			ex.create_action(self, text='',
				             icon=ex.get_icon('previous.png'),
				             triggered = lambda: go_to(self.treewidget.go_to_previous_directory))

		self.addAction(self.previous_action)
		self.previous_action.setEnabled(False)
		self.connect(self.treewidget, QtCore.SIGNAL("set_previous_enabled(bool)"),
				     self.previous_action.setEnabled)

		self.next_action = ex.create_action(self, '',
				                            icon=ex.get_icon('next.png'),
				                            triggered = lambda: go_to(self.treewidget.go_to_next_directory))
		self.addAction(self.next_action)
		self.next_action.setEnabled(False)

		set_next_enabled = QtCore.Slot(bool)

		self.connect(self.treewidget, QtCore.SIGNAL("set_next_enabled(bool)"),
				     self.next_action.setEnabled)

		parent_action = ex.create_action(self, text='',
				                         icon=ex.get_icon('up.png'),
				                         triggered = lambda: go_to(self.treewidget.go_to_parent_directory))
		self.addAction(parent_action)


class ExplorerWidget(QtGui.QWidget):
	_info, _debug, _debug2, _debug3 = \
	    _loggers._make_sidebar_loggers2('_EXPLORER', '_EXPLORER.ExplorerWidget')

	"""Explorer widget"""
	sig_option_changed = QtCore.Signal(str, object)
	sig_open_file = QtCore.Signal(str)
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)

	def _debug_info(self):
		exploreTab = self.parent()
		info = {"ERRLOG: ": self._shitfuck_args['kwargs']}
		info['ERRLOG: '].update({'self.what': self.what,
		                         'exploreTab': exploreTab._WIDGETNAMEX})
		return info


	# jj: added rootdir; argument; default name_filters and valid_types to None
	def __init__(self, parent, APPX,
		         rootdir = '',
		         name_filters = None,
		         valid_types = None,
		         show_all = False,
		         show_cd_only = None,
		         show_toolbar = True,
		         show_icontext = True,
		         projectname_HACK = '',
	             SUBTAB_ARGS=None,
	             objectName = ''):
		super(ExplorerWidget, self).__init__(parent)
		self._debug('')
		self.DICT = self.__dict__
		#assert parent is not None
		assert isinstance(APPX, qshot.core.Application)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ExplorerWidget') # only needed for popup, should fix

		self.setWindowTitle('suppestua')
		if objectName:
			objectName += '/ExplorerWidget'
		else:
			objectName += 'ExplorerWidget'
		self.NAME = objectName
		self.setObjectName(objectName)

		projectname = projectname_HACK
		self.projectname, self.seqname, self.shotname, self.what = '','','',''
		self.projectpaths = None
		self.entities = None
		self.WHAT_HACK = None
		self.WHAT_HACK_2 = None # solan tasks hack

		# jj: make valid_types optional
		valid_types = valid_types or [] # jj

		self.buildWidget(show_cd_only, show_all, name_filters, valid_types, rootdir, SUBTAB_ARGS)

	def buildWidget(self, show_cd_only, show_all, name_filters, valid_types, rootdir, SUBTAB_ARGS):
		self._debug('')
		self.treewidget = ex.ExplorerTreeWidget(self, show_cd_only=show_cd_only)
		self.treewidget.setObjectName(self.NAME+'/treewidget')
		self.treewidget.on_selection_changed.connect(self.on_selection_changed)
		self.treewidget.setup(name_filters=name_filters,
	                          valid_types=valid_types,
	                          show_all=show_all)
		if rootdir:
			self.treewidget.set_current_folder(rootdir)

		# override standard menu
		self.treewidget.create_context_menu_actions = \
	        lambda: _override__create_context_menu_actions(self.treewidget)

		# Setup toolbar
		self.toolbar = ToolBar(self, self.treewidget, SUBTAB_ARGS,
		                       objectName=self.NAME+'/toolbar')

		vlayout = QtGui.QVBoxLayout()
		self.setLayout(vlayout)

		if ADRESSBAR:
			self.adress_bar = AdressBar(self, self.treewidget, SUBTAB_ARGS)
			vlayout.addWidget(self.adress_bar)
		vlayout.addWidget(self.toolbar)

		splitter = stateful.StatefulSplitter(self, self.NAME+'/splitter')
		vlayout.addWidget(splitter)

		self.spacer = QtGui.QWidget(self)
		self.spacer.setObjectName(self.NAME+'/spacer')
		self.spacer.setSizePolicy(QtGui.QSizePolicy.Fixed,
		                          QtGui.QSizePolicy.Expanding)
		vlayout.addWidget(self.spacer)

		self.tab_fileinfo = fileinfo_widget.FileInfoWidget(self, self.parent().appx)
		self.sub_panel = None
		self.tab_debug = None
		splitter.addWidget(self.treewidget)
		splitter.addWidget(self.tab_fileinfo)

		self.treewidget.dir_changed.connect(self.set_url_field)

		# no no no, this is bad! use enter key
		self.toolbar.adress_field.textChanged.connect(self.chdir)

		vlayout.setContentsMargins(0,0,0,0) # ltrb
		splitter.setContentsMargins(0,0,0,0)
		self.setContentsMargins(0,9,0,0)

##		self.warningLabel = QtGui.QLabel(r'Missing Folder: c:\qvisten_pipeline\qshot-dev\qshot\gui\explorer_widget_scratch.py')
##		self.warningLabel.setStyleSheet('background-color:rgb(245,234,178);color:black;margin-left:10px')
##		self.warningLabel.setFixedHeight(30)
##		self.warningLabel.hide()
##		vlayout.insertWidget(1, self.warningLabel)


	def on_selection_changed(self, paths):
		self._debug('')
		if paths:
			if self.sub_panel:
				# Removed the tabs - only have self.tab_fileinfo now. Just keeping this in case I change my mind
				if self.sub_panel.currentIndex() == 0:
					ok = self.tab_fileinfo.load(paths[0])
				elif self.tab_svn:
					self.tab_svn.load(paths[0])
			else:
				self.tab_fileinfo.load(paths[0])

	def set_url_field(self, path, blockSignals=None):
		self._debug('')
		if blockSignals:
			self.toolbar.adress_field.blockSignals(True)
		self.toolbar.adress_field.setText(path)
		self.toolbar.adress_field.blockSignals(False)

	def load_debug_tab(self, text):
		self.tab_debug.load(text)

	def set_shitfucker(self, entity_type, what, data, set_button=False, **kwargs):
		self._debug('')
		self._shitfuck_args = locals().copy()
		self.toolbar.set_button_visibility(entity_type)

		# why this happen w data on solan? Does it happen anywhere else?
		if not data:
			data = self.entities

		if isinstance(data, dict):
			data = [data]

		# todo: whole what/self.what thing is confusing
		# todo: This is all just one gigantic spaghetti code cluster fuck
		if set_button and self.toolbar.buttons:
			if data[0]['projectname']=='big_buck_bunny':
				self._debug('big_buck_bunny setChecked shotdir button')
				self.toolbar.buttons['shotdir'].setChecked(True)
				self.what = 'shotdir'

			elif entity_type in ('Shot','Task'):
				if what in ('block','anim','light'):
					self._debug('setChecked animdir button')
					self.toolbar.buttons['animdir'].setChecked(True)
					self.what = 'animdir'
				elif what == 'render':
					self._debug('setChecked output_render button')
					self.toolbar.buttons['output_render'].setChecked(True)
					self.what = 'output_render'
				elif what=='comp':
					self._debug('setChecked compdir button')
					self.toolbar.buttons['compdir'].setChecked(True)
					self.what = 'compdir'
		scratch.set_shitfucker(self, entity_type, what, data, **kwargs)
		# removed fix_stupid_buttons() in 2.4 from here - some kind of shit_dir fix

	def hide_widgets(self, yes_really_do_it_hack=True):
		if not yes_really_do_it_hack:
			return
		self._debug('')
		self.toolbar.hide()
		self.treewidget.hide()
		if self.sub_panel:
			self.sub_panel.hide()
		else:
			self.tab_fileinfo.hide()
		self.spacer.show()

	def show_widgets(self, yes_really_do_it_hack=True):
		if not yes_really_do_it_hack:
			return
		self._debug('')
		self.toolbar.show()
		self.treewidget.show()
		if self.sub_panel:
			self.sub_panel.show()
		else:
			self.tab_fileinfo.show()
		self.spacer.hide()

	def do_set_folder_refactoring(self, filepath, select_file='', show_warning=True,
	                              show_create_dir=True, warning_text=''):
		scratch.do_set_folder_refactoring(self, filepath, select_file,
		                                  show_warning, show_create_dir, warning_text)

	def _go_up_to_existing_parent(self, dirpath):
		print '_go_up_to_existing_parent', dirpath
		self.requested_path = dirpath = Path(dirpath)
		self.requested_path_exists = True
		self.nearest_parent = ''
		self.nearest_parent_exists = False

		if not dirpath.exists():
			self.requested_path_exists = False
			self.nearest_parent = dirpath
			# walk up to nearest existing
			i = 0
			while i < 20:
				i += 1
				self.nearest_parent = self.nearest_parent.parent
				if self.nearest_parent.exists():
					self.nearest_parent_exists = True
					break
		return self.nearest_parent

	def chdir(self, path, showHideWidgets=True, go_up_to_existing_parent=None):
		if self.toolbar.adress_field.hasFocus()\
		   and not os.path.exists(path):
			return
		if not path:
			self._debug('CHDIR abort - no path')
			return False
		self._debug('CHDIR '+path)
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
				warning_text = ('  Missing folder: <b>%s</b><br>'
			                    '(Showing nearest existing parent)') % self.requested_path
				self.show_message(warning_text, timeout=4000)

			else:
				self.show_message(u'<b>Missing folder:</b> {0} -  <a href="{0}">Create</a>'.format(path), timeout=4000)
				self.hide_widgets(showHideWidgets)
				self.set_url_field(path)
				return False
		else:
			self.appx.gui.hidePopupThing()

		try:
			self.treewidget.chdir(path)
			self.show_widgets(showHideWidgets)
			return True
		except Exception as err:
			self.show_message(u'OS Error: %s'%err)

			# find nearest existing parent
			exists = False
			parent = Path(path).parent
			i = 0
			while not parent.exists() and parent != parent.splitroot()[0] and i<100:
				parent = parent.parent
				i += 1
			try:
				self.treewidget.chdir(parent)
			except Exception as err:
				self.hide_widgets(showHideWidgets)
				self.show_message(u'Python error:\n'+unicode(err))
			return False


	def show_message(self, text='Shit ass', timeout=1000, closable=True):
		self._debug(text)
		self.appx.gui.hidePopupThing()

		popup = self.appx.gui.showPopupThing(text,
		                                     point=QtCore.QPoint(0,0),
		                                     closable=True)
		popup.linkClicked.connect(self._on_link_clicked)

		# goddamnit, this was hard:
		pos_x = (self.width()/2)-(popup.width()/2)
		globalPoint = self.mapToGlobal(QtCore.QPoint(pos_x, 30))
		windowPoint = self.window().mapFromGlobal(globalPoint)
		popup.updatePosition(windowPoint)



	def _on_link_clicked(self, link):
		self._debug(link)
		self.appx.gui.hidePopupThing()
		if link=='x':
			return

		try:
			Path(link).mkdir()
		except Exception as err:
			self.show_message(unicode(err))
			return

		args = self._shitfuck_args
		args.update(args.pop('kwargs'))
		args.pop('self')
		self.set_shitfucker(**args)

		if 'solan' in link and 'xsheet' in link:
			# we could use lots of warnings likethis
			QtGui.QMessageBox.information(self, 'Creating X-Sheets',
						                  ('The X-Sheet folder has been created. To set up the actual '
						                   'X-Sheet Dragon project, go to the DragonFrame tab on the Sequence page'),
						                  QtGui.QMessageBox.Ok)

	def _fix_stupid_buttons(self, entity_type, what, data, set_button=False, **kwargs):
		self._debug('%s %s' % (entity_type, what))
##		if 'Task' in daddy._WIDGETNAMEX:
##			# hack hack hack 2014-11-11
##			if what:
##				self.WHAT_HACK_2 = what
##			else:
##				what = self.WHAT_HACK_2
		if not what:
			what = self.what
			if not what:
				what='shot_dir'
		if what=='shot_dir' and what not in self.toolbar.buttons and 'shotdir' in self.toolbar.buttons:
			what = 'shotdir'
		self.toolbar.buttons[what].setChecked(True)


class ToolBar(QtGui.QToolBar):
	_info, _debug, _debug2, _debug3 = \
	    _loggers._make_sidebar_loggers2('_EXPLORER', '_EXPLORER.ToolBar')

	def __init__(self, parent, treeWidget, SUBTAB_ARGS, objectName=''):
		super(ToolBar, self).__init__(parent)
		self.NAME = objectName
		self.setObjectName(objectName)

		self._debug('')
		self.DICT = self.__dict__
		self.treewidget = treeWidget # hack
		self.SUBTAB_ARGS = SUBTAB_ARGS

		self.setIconSize(QtCore.QSize(16, 16))
		self.setFixedHeight(30)
		self.selected_buttons = {
			'Shot': 'shotdir',
			'Asset': 'assetdir'
		}

		if not ADRESSBAR:
			self._setup_navigation_actions()

			# jj: added open folder action
			self.addWidget(QtGui.QLabel(' '))
			def open_dir(*x):
				path = Path(self.adress_field.text())
				if not path.exists():
					for i in range(20):
						path = path.parent
						if path.exists():
							path.startfile()
							break
				else:
					path.startfile()

			self.open_folder_action = ex.create_action(self, '',
						                               icon=qicons2.folder_open.getQIcon(),
						                               triggered=open_dir)
			self.addAction(self.open_folder_action)


		self.adress_field = PathCompleterLineEdit(self)
		if ADRESSBAR:
			self.adress_field.hide()
		else:
			#self.adress_field.setText(r'N:\pelle2\footage')
			self.adress_field.setMinimumWidth(180)
			if CONFIG.IS_DEV:
				self.setToolTip('%s - %s' % (self.__class__.__name__, __file__.split('qshot')[-1]))
			self.addWidget(self.adress_field)

		if self.SUBTAB_ARGS['page_type'] == 'Task':
			self.buttons = {}
		else:
			self._setup_buttons()


	def _setup_navigation_actions(self):
		def go_to(slot):
			# treewidget is hidden when trying to go to folders that dont exist
			# this is a cheap hack to ensure that the widget becomes visible again
			# when pressing the navigation buttons
			# actually, we may not need this
			self._debug('go to %s'%slot)
			changed_dir = slot()
			if changed_dir:
				self.parent().treewidget.show()
				self.parent().spacer.hide()
			else:
				self.parent().treewidget.hide()
				self.parent().spacer.show()

		self.previous_action =  ex.create_action(self, text='',
				                                 icon=ex.get_icon('previous.png'),
				                                 triggered = lambda: go_to(self.treewidget.go_to_previous_directory))

		self.addAction(self.previous_action)
		self.previous_action.setEnabled(False)
		self.treewidget.set_previous_enabled.connect(self.previous_action.setEnabled)
##		#self.connect(self.treewidget, QtCore.SI GNAL("set_previous_enabled(bool)"),
##	            self.previous_action.setEnabled)

		self.next_action = ex.create_action(self, '',
				                            icon=ex.get_icon('next.png'),
				                            triggered = lambda: go_to(self.treewidget.go_to_next_directory))
		self.addAction(self.next_action)
		self.next_action.setEnabled(False)

		set_next_enabled = QtCore.Slot(bool)
		self.treewidget.set_next_enabled.connect(self.next_action.setEnabled)
##		self.connect(self.treewidget, QtCore.SI GNAL("set_next_enabled(bool)"),
##				     self.next_action.setEnabled)

		parent_action = ex.create_action(self, text='',
				                         icon=ex.get_icon('up.png'),
				                         triggered = lambda: go_to(self.treewidget.go_to_parent_directory))
		self.addAction(parent_action)


	def _setup_buttons(self):
		self.buttons = {}
		self.buttons2 = {'Asset': {}, 'Sequence':{}, 'Shot':{}, 'Take': {}}
		self.addWidget(QtGui.QLabel('   '))

		action = ex.create_action(self, text='TISSEFANT')
		#action.entity_type = 'Shot'
		self.addAction(action)
		action.setCheckable(True)
		action.setVisible(False)

		def switch_dir(entity_type, what):
			self.WHAT_HACK = what
			self.selected_buttons[entity_type] = what
			self.parent().set_shitfucker(entity_type, what, data=None,
						                 change_shot=False, caller='ToolBar')

		X = False
		self.buttonGroup= QtGui.QActionGroup(self)

		for entity_type, category in (('Asset',self._get_buttons__asset()),
				                      ('Sequence', self._get_buttons__sequence()),
				                      ('Shot', self._get_buttons__shot()),
				                      ('Take', self._get_buttons__take())):
			#for entity_type, category in [('Shot', self._get_buttons__shot())]:

			if not X:
				self.dev_checkBox = QtGui.QCheckBox('dev')
				self.dev_checkBox.entity_type = 'Asset'
				self.dev_checkBox.clicked[bool].connect(
					lambda *x: switch_dir('Asset', self.selected_buttons['Asset']))
				#self.dev_checkBox.hide()
				self.addWidget(self.dev_checkBox)
				X = True

			for (name, code) in category:
				# @09340
				triggered = lambda checked, e=entity_type, w=code: switch_dir(e,w)
				action = ex.create_action(self, text=name, triggered=triggered)
				action.entity_type = entity_type
				self.addAction(action)
				action.setCheckable(True)
				self.buttons[code] = action
				self.buttons2[entity_type][code] = action
				self.buttonGroup.addAction(action)
				action.setVisible(False)

	def _get_buttons__shot(self):
		#switch_dir = self.parent().set_shot
		projectname = self.SUBTAB_ARGS['projectname']

		names_codes = []
		if projectname=='solan':
			names_codes = (('Sequence','seqdir'),('Shot','shotdir'),
						   ('Comp','compdir'),('Comp Output','output_comp'),
						   ('Plate','plate'), ('grShots','grShots'))
		elif projectname in ('solan2','solan3','hakkebakke'):
			names_codes = (('Sequence','seq_dir'),
						   ('Shot','shot_dir'),
						   ('Takes','scene_dir'),
						   ('Plates','plate_root'),
						   ('Comp','comp_dir'),
						   ('Comp Output','output_comp'),
			               ('Editorial','editorial_dir'),
						   ('X-Sheet','xsheet_dir'),
						   )
		else:
			names_codes = [ ('Sequence','seqdir'),
			                ('Shot','shotdir'),
			                ('Anim','animdir'),
			                ('Light','lightdir'),
			                ('Comp','compdir'),
			                ('Render','output_render'),
			                ('Comp Output','output_comp'),
			                ('Editorial','editorial_sequence'),
						  ]
			if projectname=='elias': # dbconfig
				names_codes.insert(5, ('Water','output_water_dir'))

		return names_codes

	def _get_buttons__sequence(self):
		#switch_dir = self.parent().set_shot
		projectname = self.SUBTAB_ARGS['projectname']

		names_codes = []
		if projectname in ('solan2','solan3','hakkebakke'):
			names_codes = (('Sequence','seqdir'),
						   ('X-Sheets','xsheet'),
						   ('Editorial','editorial'),
						   ('Audio','audio'))
		return names_codes

	def _get_buttons__take(self):
		names_codes = (('.dgn',  'scene_dir'),
	                   ('Tests', 'test_dir'),
	                   ('Take',  'take_dir'),
	                   ('Backup','backup_dir'),
	                   ('Hq',    'hq_dir'),
	                   ('X1','x1'),
	                   ('X2','x2'),
	                   ('X3','x3'))

		return names_codes

	def _get_buttons__asset(self):
		#switch_dir = self.parent().set_shot
		projectname = self.SUBTAB_ARGS['projectname']
		import qshot.config_tasks as config_tasks
		names_codes = [('Asset','assetdir')]
		if self.SUBTAB_ARGS['project']['technique'] == 'Stop Motion':
			return []
		else:
			steps = config_tasks.get_steps3('Asset', projectname)
			names_codes.extend([(x.name, x.code) for x in steps
			                    if x.code not in ('proxy','setdress')])
			for i, (code, name) in enumerate(names_codes):
				if code=='shading':
					names_codes[i] = ('shading','Look')
		return names_codes#, switch_dir

	def set_shot_enabled(self, on_off):
		self._debug('set_shot_enabled %s'%on_off)
		for widget in self.buttons.values():
			widget.setEnabled(on_off)

	def set_button_visibility(self, entity_type):
		if not self.buttons:
			return
		self._debug('set_button_visibility %s'%entity_type)
		for k, thing in self.buttons.items():
			thing.setVisible(thing.entity_type==entity_type)

		if entity_type == 'Asset':
			self.dev_checkBox.setEnabled(True)
			self.dev_checkBox.setText('dev')
			self.dev_checkBox.setMaximumHeight(22)
			self.dev_checkBox.setMaximumWidth(222)
		elif entity_type=='Shot':
			self.dev_checkBox.setEnabled(False)
			self.dev_checkBox.setText('')
			self.dev_checkBox.setMaximumHeight(1)
			self.dev_checkBox.setMaximumWidth(1)
		else:
			return

		select = self.selected_buttons[entity_type]
		try:
			self.setCheckState(self.buttons2[entity_type][select], True)
		except Exception as err:
			print 'Failed to set button checkState:',repr(err)

	def setCheckState(self, checked_button, True):
		"""Set check state on all buttons (we have buttons for all entity_types, with
		the ones for the active type currently visible, so we need to make sure
		that none of the none-visible ones is selected)"""
		self._debug('')
		if not self.buttons:
			return
		for butt in self.buttons.values():
			if butt is not checked_button:
				butt.blockSignals(True)
				butt.setChecked(False)
				butt.blockSignals(False)
			checked_button.blockSignals(True)
			checked_button.setChecked(True)
			checked_button.blockSignals(False)



class SideBar(QtGui.QFrame):
	_info, _debug, _debug2, _debug3 = \
	    _loggers._make_sidebar_loggers2('_EXPLORER', '_EXPLORER.SideBar')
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
	_log('')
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

@qshot.core.override
def _override_create_file_manage_actions(self, fnames, actions=None):
	"""Return file management actions"""
	_log('')

	actions = actions or []

	if 'maya' in sys.executable.lower():
		fileTypeIcon = [qicons.filetypes.ma,qicons.filetypes.mb][fnames[0].endswith('.mb')].getQIcon()
		import qshot.programs.maya.scene as mscene
		#maya_overrides.explorer_contextMenu(self, names)
		isMayaFile = fnames[0].lower().split('.')[-1] in ('mb','ma')

		maya_open = ex.create_action(self,'Open',
				                     enabled = isMayaFile,
				                     icon = fileTypeIcon,
				                     triggered = lambda *x: mscene.openFile(fnames[0]))

		maya_reference = ex.create_action(self,'Import',
				                          enabled = isMayaFile,
				                          icon = fileTypeIcon,
				                          ##triggered = lambda *x: asset_actions.explorer_load('reference', fnames))
				                          triggered = lambda *x: load_in_maya('reference', fnames))

		maya_reference = ex.create_action(self,'Create Reference',
				                          enabled = isMayaFile,
				                          icon = fileTypeIcon,
				                          ##triggered = lambda *x: asset_actions.explorer_load('reference', fnames))
				                          triggered = lambda *x: load_in_maya('reference', fnames))

		maya_launch = ex.create_action(self,'Open in New Maya',
				                       icon = fileTypeIcon,
				                       ##triggered = lambda *x: asset_actions.explorer_load('launch', fnames))
				                       triggered = lambda *x: load_in_maya('launch', fnames))
		actions.extend([maya_open, maya_reference, maya_launch])
	actions += [None]

##	# SCM support is quite limited for now, so we are enabling the SCM
##	# related actions only when a single file/folder is selected:
##	dirname = fnames[0] if ex.osp.isdir(fnames[0]) else ex.osp.dirname(fnames[0])
##	if len(fnames) == 1 and ex.scm.is_scm_repository(dirname):
##		if 'maya' not in sys.executable.lower():
##			try:
##				svn = Svn()
##				is_svn = svn.client.is_svn(fnames[0])
##
##				is_added = svn.client.is_added(fnames[0])
##				commit = ex.create_action(self, "Svn Commit",
##					                      icon=qicons.subversion.comitted12.getQIcon(),
##					                      enabled = is_svn,
##					                      triggered=lambda f=fnames[0]: tortoise_svn('commit', f))
##
##				add = ex.create_action(self, "Svn Add",
##					                   icon=qicons.subversion.added12.getQIcon(),
##					                   enabled = not is_svn,
##					                   triggered=lambda f=fnames[0]: tortoise_svn('add', f))
##
##				log = ex.create_action(self, "Svn - Show Log",
##					                   icon=qicons.subversion.log.getQIcon(),
##					                   enabled = is_svn,
##					                   triggered=lambda f=fnames[0]: tortoise_svn('log', f))
##
##				actions += [None, commit, add, log]
##			except ImportError:
##				# Doesn'n matter - we're phasing out Svn anyway
##				pass

	actions += [
		None,
		ex.create_action(self, "Show in Windows",
	                     triggered=lambda x, fn=fnames: selectfiles(fn)),
		ex.create_action(self, "Copy Path to Clipboard",
	                     triggered=lambda x, fn=fnames: copy_path(fn))
	]
	return actions


def load_in_maya(operation, files):
	print "load_in_maya('%s', %s)" % (operation, files)
	for path in [files[0]]: # load image unto poly plane - only when inside Maya
		path = Path(path)

		if path.filetype == 'image':
			import apps.maya.tools.texPlate as texPlate
			reload(texPlate)
			texPlate.create(str(path))
			texPlate.TexPlate()

		elif operation=='launch':
			os.startfile(path)

		elif operation in ('reference','open'):
			fileType = path.ext.lower()[1:]
			fileType = ('mayaBinary','mayaAscii')[fileType=='ma']
			loadReferenceDepth = 'all'
			mergeNamespacesOnClash = 'false'
			namespace = path.stem
			options = "v=0"

			if operation == 'reference':
				command = ('file -r -type "{fileType}" -gl '
				           '-loadReferenceDepth "{loadReferenceDepth}" '
				           '-mergeNamespacesOnClash false '
				           '-namespace "{namespace}" '
				           '-options "{options}" '
				           '"{path}"').format(**locals())
			else:
				import qshot.programs.maya.scene as scene
				save = scene.savePrompt()
				if save==0:
					return
				command = ('file -f -options "{options}" '
				           '-typ "{fileType}" -o "{path}"').format(**locals())
			import pymel.all as p
			p.mel.eval(command)
			print '-' * 80
			print 'Qshot referenced %s' % path
			print command
			print '-' * 80

def selectfiles(fnames):
	for f in fnames:
		Path(f).selectfile()

def copy_path(filenames):
	clipboard = QtGui.QApplication.clipboard()
	clipboard.setText('\n'.join(filenames))
	_log(unicode(filenames))


##def maya_filecommand(action, path, save=True):
##	_log('%s %s'  %(action, path))
##	from qshot.programs.maya import MayaConnection
##	maya = MayaConnection()
##	maya.send(action, path=path, save=save)

def demo(rootdir):
	from qshot.qt.window import MainWindow

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent):
			super(Demo, self).__init__(parent)
			self.resize(800, 600)

			ex = ExplorerWidget(rootdir=rootdir,
						        SUBTAB_ARGS={'page_type':'Shot',
						                     'projectname':'pelle2'})
			self.setCentralWidget(ex)

	Demo.launch(dark=True)

##if __name__ == "__main__":
##	import time
##	tm = time.time()
##	from qshot.qt.spyder.lib.qthelpers import qapplication
##	from qshot.core import Application
##	print 'import shit:',time.time()-tm
##	tm = time.time()
##	qapp = qapplication()
##
##	class APP(Application):
##		__id__ = ('dsd','sd')
##		__name__ = 'sdsldkslkd'
##
##	test = ExplorerWidget(None, APPX=qapp,
##	                      rootdir=os.path.dirname(os.path.dirname(ex.__file__)),
##		                  SUBTAB_ARGS={'page_type':'Shot',
##		                               'app_id': 's;ldkslk',
##		                               'projectname':'pelle2'})
##	test.resize(900, 900)
##	test.show()
##
##	from qshot.qt.darkscheme import applyScheme
##	applyScheme(test)
##
##	print 'show shit:',time.time()-tm
##
##	qapp.exec_()

"""
from qshot.core import Application

class APP(Application):
	__id__ = ('dsd','sd')
	__name__ = 'sdsldkslkd'

app = APP()
import qshot.gui.explorer_widget as ex
reload(ex)
test = ex.ExplorerWidget(None, APPX=app,
	                      rootdir=os.path.dirname(os.path.dirname(ex.__file__)),
		                  SUBTAB_ARGS={'page_type':'Shot',
		                               'app_id': 's;ldkslk',
		                               'project': {'code':'solan3',
		                                           'id':1000,
	                                               'technique':'Stop Motion'},
		                               'projectname':'solan3'})
test.show()
"""