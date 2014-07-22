import os, time, sys
from qshot.qt import QtGui, QtCore, Qt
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
import qshot.qt.icons as qicons
import qshot.icons2 as qicons2
from qshot.lib.qpath import Path
import qshot.lib.spyder.explorer as ex
import qshot.config as CONFIG
import qshot.projectpaths
import qshot.gui.explorer_widget_scratch as scratch

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
ADRESSBAR = False

class Svn(object):
	_client = None

	@property
	def client(self):
		if not self._client:
			import qsvn.svn as svn
			self._client = svn.Client()
		return self._client

	def get_log(limit):
		import qsvn.svnLog as log
		log


class PathCompleterLineEdit(QtGui.QLineEdit):
	def __init__(self, parent):
		super(PathCompleterLineEdit, self).__init__(parent)
		#def __dirCompleter(self):
		# completer = TagsCompleter(self.addPathEdit, self.xmlDataObj.xmlData().values())
		self.dirModel = dirModel = QtGui.QFileSystemModel()
		dirModel.setRootPath(QtCore.QDir.currentPath())
		dirModel.setFilter(QtCore.QDir.AllDirs | QtCore.QDir.NoDotAndDotDot | QtCore.QDir.Files)
		dirModel.setNameFilterDisables(0)
		self.completer = completer = QtGui.QCompleter(dirModel,self)
		completer.setModel(dirModel)
		#print dir(completer)
		completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
		self.setCompleter(completer)

	def setText(self, path):
		index = self.dirModel.setRootPath(path)
		super(PathCompleterLineEdit, self).setText(path)
		self.completer.popup().setRootIndex(index)
		#self.dirModel.setRootPath(path)

class AdressBar(QtGui.QToolBar):
	def __init__(self, parent, treeWidget, SUBTAB_ARGS):
		super(AdressBar, self).__init__(parent)

		self.treewidget = treeWidget # hack
		self.SUBTAB_ARGS = SUBTAB_ARGS
		self.setStyleSheet('{background-color:red}')

		self.setIconSize(QtCore.QSize(16, 16))
		self.setFixedHeight(30)

		self._setup_navigation_actions()

		self.adress_field = PathCompleterLineEdit(self)#QtGui.QLineEdit(self)
		#self.adress_field.setText(r'N:\pelle2\footage')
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
		#self.open_folder_action.setEnabled(False)


##		spacer = QtGui.QWidget(self)
##		spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
##		self.addWidget(spacer)
		#self._setup_buttons()

	def set_url(self, path):
		self.adress_field.setText(path)

	def _setup_navigation_actions(self):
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

		self.previous_action =  ex.create_action(self, text='',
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

		set_next_enabled = QtCore.pyqtSlot(bool)

		self.connect(self.treewidget, QtCore.SIGNAL("set_next_enabled(bool)"),
	                 self.next_action.setEnabled)

		parent_action = ex.create_action(self, text='',
		                    icon=ex.get_icon('up.png'),
		                    triggered = lambda: go_to(self.treewidget.go_to_parent_directory))
		self.addAction(parent_action)


class ExplorerWidget(QtGui.QWidget):

	__debug = register_logger(_LOGNAME+'.ExplorerWidget').debug

	"""Explorer widget"""
	sig_option_changed = QtCore.Signal(str, object)
	sig_open_file = QtCore.Signal(str)
	signal_selection_changed = QtCore.Signal(list)

	# jj: added rootdir; argument; default name_filters and valid_types to None
	def __init__(self, parent=None,
	             rootdir = '',
	             name_filters = None,
		         valid_types = None,
	             show_all = False,
		         show_cd_only = None,
	             show_toolbar = True,
	             show_icontext = True,
	             projectname_HACK = '',
	             SUBTAB_ARGS=None):
		QtGui.QWidget.__init__(self, parent)
		self.__debug('')
		self.DICT = self.__dict__
		self.setWindowTitle('suppestua')
		self.popup = None
		projectname = projectname_HACK
		self.projectname, self.seqname, self.shotname, self.what = '','','',''
		self.projectpaths = None
		self.entities = None
		self.WHAT_HACK = None


		#name_filters=['*.py', '*.pyw']
		#valid_types=('.py', '.pyw')
		# jj: make valid_types optional
		valid_types = valid_types or [] # jj

		self.treewidget = ex.ExplorerTreeWidget(self, show_cd_only=show_cd_only)
		self.treewidget.on_selection_changed.connect(self.on_selection_changed)
		self.treewidget.setup(name_filters=name_filters,
				              valid_types=valid_types,
		                      show_all=show_all)

		if rootdir:
			self.treewidget.set_current_folder(rootdir)

		# override standard menu
		self.treewidget.create_context_menu_actions = \
		    lambda: _override__create_context_menu_actions(self.treewidget)

		#rootdir = rootdir or 'N pelle2/footage'
		#sself.treewidget.chdir(rootdir)

		# Setup toolbar
		self.toolbar = ToolBar(self, self.treewidget, SUBTAB_ARGS)

		vlayout = QtGui.QVBoxLayout()
		vlayout.setMargin(0)
		if ADRESSBAR:
			self.adress_bar = AdressBar(self, self.treewidget, SUBTAB_ARGS)
			vlayout.addWidget(self.adress_bar)


##		self.adress_field = QtGui.QLineEdit(self)
##		#self.adress_field.setText(r'N:\pelle2\footage')
##		self.adress_field.setMinimumWidth(180)
##		if 'jxj' in __file__:
##			self.setToolTip('%s - %s' % (self.__class__.__name__, __file__.split('qshot')[-1]))
##		vlayout.addWidget(self.adress_field)
##
##		# jj: added open folder action
##		vlayout.addWidget(QtGui.QLabel(' '))
##		def open_dir():
##			os.startfile(self.adress_field.text())
####		self.open_folder_action = ex.create_action(self, '',
####                                 icon=ex.get_icon('nounproject_folder_open.png'),
####                                 triggered=open_dir)
####		self.addAction(self.open_folder_action)



		vlayout.addWidget(self.toolbar)

		#vlayout.addWidget(self.adress_field)

		hlayout = QtGui.QHBoxLayout()
		vlayout.addLayout(hlayout)
		hlayout.addWidget(self.treewidget)
		vlayout.setMargin(5)
		hlayout.setMargin(0)
		self.setLayout(vlayout)

		self.spacer = QtGui.QWidget(self)
		self.spacer.setSizePolicy(QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)
		#spacer.setMaximumWidth(1)
		hlayout.addWidget(self.spacer)

		self.sub_panel = QtGui.QTabWidget(self)
		self.tab_fileinfo = FileInfoTab(self.sub_panel,
		                                SUBTAB_ARGS['app_id'])
		self.tab_svn = SvnTab(self.sub_panel)
		self.tab_debug = DebugTab(self.sub_panel)
		self.tab_debug.hide()
		self.sub_panel.addTab(self.tab_fileinfo, 'File Info')
		self.sub_panel.addTab(self.tab_svn, 'Svn')
		self.sub_panel.addTab(self.tab_debug, 'Debug')
		#self.sub_panel.addTab(QtGui.QWidget(), 'Maya Info')
		#self.sub_panel.addTab(QtGui.QWidget(), 'Subversion')
		#self.sub_panel.setContentsMargins(35,35,35,35)

		hlayout.addWidget(self.sub_panel)


		self.show_widgets
		self.spacer.show()

		#self.sidebar = SideBar(self)
		#hlayout.addWidget(self.sidebar)

		self.treewidget.dir_changed.connect(self.set_url_field)

		# no no no, this is bad! use enter key
		self.toolbar.adress_field.textChanged.connect(self.chdir)

	def on_selection_changed(self, paths):
		#prinxt paths[0]
		if paths:
			if self.sub_panel.currentIndex() == 0:
				ok = self.tab_fileinfo.load(paths[0])
			else:
				self.tab_svn.load(paths[0])

	def set_url_field(self, path):
		self.__debug('')
		self.toolbar.adress_field.setText(path)

	def load_debug_tab(self, text):
		self.tab_debug.load(text)

	def set_shitfucker(self, entity_type, what, data, set_button=False, **kwargs):
		self.__debug('')
		self._shitfuck_args = locals().copy()
		self.toolbar.set_button_visibility(entity_type)

		# why this happen w data on solan? Does it happen anywhere else?
		if not data:
			data = self.entities

		if isinstance(data, dict):
			data = [data]

		# todo: whole what/self.what thing is confusing
		# todo: This is all just one gigantic spaghetti code cluster fuck
		if set_button:
			if data[0]['projectname']=='big_buck_bunny':
				self.__debug('big_buck_bunny setChecked shotdir button')
				self.toolbar.buttons['shotdir'].setChecked(True)
				self.what = 'shotdir'

			elif entity_type in ('Shot','Task'):
				if what in ('block','anim','light'):
					self.__debug('setChecked animdir button')
					self.toolbar.buttons['animdir'].setChecked(True)
					self.what = 'animdir'
				elif what == 'render':
					self.__debug('setChecked output_render button')
					self.toolbar.buttons['output_render'].setChecked(True)
					self.what = 'output_render'
##				elif what=='vfx':
##					self.__debug('setChecked shotdir button')
##					self.toolbar.buttons['shotdir'].setChecked(True)
				elif what=='comp':
					self.__debug('setChecked compdir button')
					self.toolbar.buttons['compdir'].setChecked(True)
					self.what = 'compdir'
				else:
					self.__debug('setChecked shotdir button')
					self.toolbar.buttons['shotdir'].setChecked(True)
					self.what = 'shotdir'

		if CONFIG.debug['reload_exploretab']: reload(scratch)#
		# let's try to fix this button stuff
		if data[0]['projectname']=='solan2':
			scratch.fix_stupid_buttons(self, entity_type, what, data, set_button, **kwargs)

		scratch.set_shitfucker(self, entity_type, what, data, **kwargs)

	def hide_widgets(self):
		self.treewidget.hide()
		self.sub_panel.hide()
		self.spacer.show()

	def show_widgets(self):
		self.treewidget.show()
		self.sub_panel.show()
		self.spacer.hide()

	def chdir(self, path):
		if not path:
			return False
		if os.getenv('USERDOMAIN', os.getenv('DOMAIN')).lower() != 'qvisten'\
		   and (not ':' in path.lower() or path.lower().startswith('q')):
			self.show_message('Qvisten only', timeout=500)
			self.hide_widgets()
			return False

		if not os.path.exists(path):
			self.show_message('<b>Missing folder:</b> {0} -  <a href="{0}">Create</a>'.format(path), timeout=4000)
			self.hide_widgets()
			self.set_url_field(path)
			return False
		elif self.popup:
			self.popup.hide()

		try:
			self.treewidget.chdir(path)
			self.show_widgets()
			return True
		except Exception as err:
			self.hide_widgets()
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
				self.show_message('Python error:\n'+unicode(err))
			return False


	def show_message(self, text='Folder not found - showing nearest existing parent', timeout=1000):
		from qshot.qt.gpl.message import PopupMessageWidget
		if self.popup:
			self.popup.hide()
		self.popup = PopupMessageWidget(self)
		self.popup.showMessage(text, timeout=timeout)
		pos_x = (self.width()/2)-(self.popup.width()/2)
		self.popup.updatePosition(QtCore.QPoint(pos_x, 50))

		self.popup.linkClicked.connect(self._on_link_clicked)

	def _on_link_clicked(self, link):
		Path(link).mkdir()
		self.popup.hide()
		args = self._shitfuck_args
		args.update(args.pop('kwargs'))
		args.pop('self')


class ToolBar(QtGui.QToolBar):
	def __init__(self, parent, treeWidget, SUBTAB_ARGS):
		super(ToolBar, self).__init__(parent)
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
			def open_dir():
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
			#self.open_folder_action.setEnabled(False)


##		spacer = QtGui.QWidget(self)
##		spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
##		self.addWidget(spacer)
		self._setup_buttons()



	def _setup_navigation_actions(self):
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

		self.previous_action =  ex.create_action(self, text='',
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

		set_next_enabled = QtCore.pyqtSlot(bool)

		self.connect(self.treewidget, QtCore.SIGNAL("set_next_enabled(bool)"),
	                 self.next_action.setEnabled)

		parent_action = ex.create_action(self, text='',
		                    icon=ex.get_icon('up.png'),
		                    triggered = lambda: go_to(self.treewidget.go_to_parent_directory))
		self.addAction(parent_action)


	def _setup_buttons(self):
		self.buttons = {}
		self.buttons2 = {'Asset': {}, 'Sequence':{}, 'Shot':{}}
##		if self.SUBTAB_ARGS['page_type']=='Project':
##			#names_codes, switch_dir = self._setup_buttons__project()
##			return
##		elif self.SUBTAB_ARGS['page_type']=='Asset':
##			#names_codes, switch_dir = self._setup_buttons__asset()
##			return
##		elif self.SUBTAB_ARGS['page_type'] in ('Shot', 'Task'):
##			names_codes = self._get_buttons__shot()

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
			                             change_shot=False, called_from='ToolBar')

		X = False
		self.buttonGroup= QtGui.QActionGroup(self)

		for entity_type, category in (('Asset',self._get_buttons__asset()),
		                              ('Sequence', self._get_buttons__sequence()),
		                              ('Shot', self._get_buttons__shot())):
			#for entity_type, category in [('Shot', self._get_buttons__shot())]:

			if not X:
				self.dev_checkBox = QtGui.QCheckBox('dev')
				self.dev_checkBox.entity_type = 'Asset'
				self.dev_checkBox.clicked[bool].connect(
				    lambda: switch_dir('Asset', self.selected_buttons['Asset']))
				#self.dev_checkBox.hide()
				self.addWidget(self.dev_checkBox)

##				self.dev_checkBoxWidget = QtGui.QWidget(self)
##				layout = QtGui.QVBoxLayout()
##				self.addWidget(self.dev_checkBoxWidget)
##				layout.addWidget(self.dev_checkBox)

##				self.buttons['dev'] = self.dev_checkBox
##				self.buttons2['Asset']['dev'] = self.dev_checkBox
				X = True

			for (name, code) in category:
				triggered = lambda e=entity_type, w=code: switch_dir(e,w)
				action = ex.create_action(self, text=name, triggered=triggered)
				action.entity_type = entity_type
				self.addAction(action)
				action.setCheckable(True)
				self.buttons[code] = action
				self.buttons2[entity_type][code] = action
				self.buttonGroup.addAction(action)
				action.setVisible(False)
		#self.set_shot_enabled(1)

##	def _setup_buttons__project(self):
##		switch_dir = self.parent().set_project
##		names_codes = (('Project Root','root'),('Online','online'), ('Movie', 'movie'))
##		return names_codes, switch_dir
##
##
##	def _setup_buttons__asset(self):
##		switch_dir = self.parent().set_asset
##		names_codes = (('Asset Root','root'),('Online','online'), ('Movie', 'movie'))
##		return names_codes, switch_dir

	def _get_buttons__shot(self):
		#switch_dir = self.parent().set_shot
		projectname = self.SUBTAB_ARGS['projectname']

		names_codes = []
		if projectname=='solan':
			names_codes = (('Sequence','seqdir'),('Shot','shotdir'),
			               ('Comp','compdir'),('Comp Output','output_comp'),
			               ('Plate','plate'), ('grShots','grShots'))
		elif projectname=='solan2':
			names_codes = (('Editorial','editorial_dir'),
			               ('X-Sheet','xsheet_dir'),
			               ('Sequence','seq_dir'),
			               ('Shot','shot_dir'),
			               ('Takes','scene_dir'),
			               ('Plates','plate_root'),
			               ('Comp','comp_dir'),
			               ('Comp Output','output_comp'))
		else:
			names_codes = [('Sequence','seqdir'),('Shot','shotdir'),
			               ('Anim','animdir'), ('Comp','compdir'),
			               ('Render','output_render'),
			               ('Comp Output','output_comp_root')]

		return names_codes

	def _get_buttons__sequence(self):
		#switch_dir = self.parent().set_shot
		projectname = self.SUBTAB_ARGS['projectname']

		names_codes = []
		if projectname=='solan2':
			names_codes = (('Sequence','seqdir'),
			               ('X-Sheets','xsheet'),
			               ('Editorial','editorial'),
			               ('Audio','audio'))

		return names_codes

	def _get_buttons__asset(self):
		#switch_dir = self.parent().set_shot
		projectname = self.SUBTAB_ARGS['projectname']

		names_codes = [('Asset','assetdir')]
		for k in ('design','sculpt','model','shapes','rig','look','output'):
			names_codes.append((k.capitalize(), k))
		return names_codes#, switch_dir

	def set_shot_enabled(self, on_off):
		for widget in self.buttons.values():
			widget.setEnabled(on_off)
##		for k in ('shotdir','animdir','compdir','output_render','output_comp',
##		          'movie_shotdir','plate','grExports','grShots',):
##			if k in self.__dict__:
##				self.buttons[k].setEnabled(on_off)

	def set_button_visibility(self, entity_type):
		if CONFIG.debug['reload_exploretab']:
			reload(scratch)
		scratch.set_button_visibility(self, entity_type)




class SideBar(QtGui.QFrame):
	def __init__(self, parent):
		super(SideBar, self).__init__(parent)

		sidebar = self
		sidebar.setFixedWidth(20)
		sidebar.setContentsMargins(0,0,0,0)
		sidebarLayout = QtGui.QVBoxLayout()
		sidebarLayout.setMargin(0)
		sidebar.setLayout(sidebarLayout)
		butt1 = QtGui.QPushButton()
		butt2 = QtGui.QPushButton()
		butt1.setIcon(QtGui.QIcon(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\applications\maya.png"))
		butt2.setIcon(QtGui.QIcon(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\applications\maya_new.png"))

		for butt in (butt1, butt2):
			butt.setFlat(True)
			sidebarLayout.addWidget(butt)
			butt.setFixedWidth(16)
		self.hide()

		spacer = QtGui.QWidget(self)
		spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		sidebarLayout.addWidget(spacer)

def _override__create_context_menu_actions(self):
	"""Create context menu actions"""
	actions = []
	fnames = self.get_selected_filenames()
	new_actions = self.create_file_new_actions(fnames)
##	if len(new_actions) > 1:
##		# Creating a submenu only if there is more than one entry
##		new_act_menu = QMenu(_('New'), self)
##		add_actions(new_act_menu, new_actions)
##		actions.append(new_act_menu)
##	else:
##		actions += new_actions

##	import_actions = self.create_file_import_actions(fnames)
##	if len(import_actions) > 1:
##		# Creating a submenu only if there is more than one entry
##		import_act_menu = QMenu(_('Import'), self)
##		add_actions(import_act_menu, import_actions)
##		actions.append(import_act_menu)
##	else:
##		actions += import_actions

	if actions:
		actions.append(None)
	if fnames:
		actions += _override_create_file_manage_actions(self, fnames)
	if actions:
		actions.append(None)

##	# Open command prompt here etc
##	if os.getenv('USER',os.getenv('USERNAME')) in ('jo','joju','frode','raymond'):
##		if fnames and all([os.path.isdir(_fn) for _fn in fnames]):
##			actions += self.create_folder_manage_actions(fnames)
##		if actions:
##			actions.append(None)
##		actions += self.common_actions
	return actions

def _override_create_file_manage_actions(self, fnames):
	"""Return file management actions"""

	actions = []

	if 'maya' in sys.executable.lower():
		import qshot.programs.maya.maya_overrides as maya_overrides
		reload(maya_overrides)
		#maya_overrides.explorer_contextMenu(self, names)
		is_mayafile = fnames[0].lower().split('.')[-1] in ('mb','ma')
		maya_open = ex.create_action(self,'Open',
		                             enabled = is_mayafile,
		                             icon = [qicons.filetypes.ma,qicons.filetypes.mb][fnames[0].endswith('.mb')].getQIcon(),
		                             triggered = lambda *x: maya_overrides.explorer_load('open', fnames))
		maya_reference = ex.create_action(self,'Create Reference',
		                                  enabled = is_mayafile,
		                                  icon = [qicons.filetypes.ma,qicons.filetypes.mb][fnames[0].endswith('.mb')].getQIcon(),
		                                  triggered = lambda *x: maya_overrides.explorer_load('reference', fnames))
		maya_launch = ex.create_action(self,'Open in New Maya',
		                                  enabled = is_mayafile,
		                                  icon = [qicons.filetypes.ma,qicons.filetypes.mb][fnames[0].endswith('.mb')].getQIcon(),
		                                  triggered = lambda *x: maya_overrides.explorer_load('launch', fnames))
		actions.extend([maya_open, maya_reference, maya_launch])



##	only_files = all([osp.isfile(_fn) for _fn in fnames])
##	only_modules = all([osp.splitext(_fn)[1] in ('.py', '.pyw', '.ipy')
##                        for _fn in fnames])
##	only_valid = all([osp.splitext(_fn)[1] in self.valid_types
##                      for _fn in fnames])
##	run_action = create_action(self, _("Run"), icon="run_small.png",
##                               triggered=self.file_operations.run)
##	edit_action = create_action(self, _("Edit"), icon="edit.png",
##                                triggered=self.clicked)
##	move_action = create_action(self, _("Move..."),
##                                icon="move.png",
##                                triggered=self.file_operations.move)
	#open_action       = ex.create_action(self, "Open", triggered=self.file_operations.open)
##	fnames = map(lambda f: f.replace('\\','/'), fnames)
##	maya_shot_action  = ex.create_action(self, "Create Maya Shot File", icon='filenew.png', enabled=False)
##	maya_asset_action = ex.create_action(self, "Create Maya Asset File", icon='filenew.png', enabled=False)
##	nuke_action       = ex.create_action(self, "Create Nuke File", icon='filenew.png', enabled=False)
##	delete_action = ex.create_action(self, "Delete...",
##                                  icon="delete.png",
##                                  triggered=self.file_operations.delete)
##	purge_action = ex.create_action(self, "Purge...",
##                                  icon="delete.png",
##                                  triggered=self.file_operations.purge)
##	rename_action = ex.create_action(self, "Rename...",
##                                  icon="rename.png",
##                                  triggered=self.file_operations.rename)

##	if only_modules:
##		actions.append(run_action)
##	if only_valid and only_files:
##		actions.append(edit_action)
##	else:
##		actions.append(open_action)

##	if fnames[0].lower().endswith('.ma') or fnames[0].lower().endswith('.mb'):
##		maya_app = qicons.apps.maya.getQIcon()
##		maya_file = [qicons.filetypes.ma, qicons.filetypes.mb][fnames[0].lower().endswith('.mb')].getQIcon()
##		actions += [
##			ex.create_action(self, "Open in Maya",
##			        triggered=lambda: maya_filecommand('open', fnames[0], save=True),
##		            icon=maya_app),
##			ex.create_action(self, "Open in Current Maya - don't Save",
##			        triggered=lambda: maya_filecommand('open', fnames[0], save=False),
##		            icon=maya_app),
##			ex.create_action(self, "Open in New Maya",
##			        triggered=self.file_operations.open,
##		            icon=qicons.apps.maya_new.getQIcon()),
##			None,
##			ex.create_action(self, "Create Reference",
##			        triggered=lambda: maya_filecommand('reference', fnames[0]),
##		            icon=maya_file),
##			ex.create_action(self, "Import Scene",
##			        triggered=lambda: maya_filecommand('import', fnames[0]),
##		            icon=maya_file),
##			#ex.create_action(self, "Choose Current Maya..."),
##			None
##		]

	#actions += [open_action, None, delete_action, purge_action, rename_action]


##	actions += [
##	    None,
##	    ex.create_action(self, "Svn Commit", enabled=False),
##	    ex.create_action(self, "Svn Add", enabled=False),
##	    None
##	]
##	#maya_shot_action = []
	#actions += [None, maya_shot_action, maya_asset_action, nuke_action]
##	basedir = fixpath(osp.dirname(fnames[0]))
##	if all([fixpath(osp.dirname(_fn)) == basedir for _fn in fnames]):
##		actions.append(move_action)
	actions += [None]

	# SCM support is quite limited for now, so we are enabling the SCM
	# related actions only when a single file/folder is selected:
	dirname = fnames[0] if ex.osp.isdir(fnames[0]) else ex.osp.dirname(fnames[0])
	if len(fnames) == 1 and ex.scm.is_scm_repository(dirname):
		if 'maya' not in sys.executable.lower():
			svn = Svn()
			is_svn = svn.client.is_svn(fnames[0])

			#if is_svn:
			#	print svn.get_log(10)

			is_added = svn.client.is_added(fnames[0])
			commit = ex.create_action(self, "Svn Commit",
				                      icon=qicons.subversion.comitted12.getQIcon(),
				                      enabled = is_svn,
				                      triggered=lambda f=fnames[0]: tortoise_svn('commit', f))

			add = ex.create_action(self, "Svn Add",
				                      icon=qicons.subversion.added12.getQIcon(),
				                      enabled = not is_svn,
				                      triggered=lambda f=fnames[0]: tortoise_svn('add', f))

			log = ex.create_action(self, "Svn - Show Log",
				                      icon=qicons.subversion.log.getQIcon(),
				                      enabled = is_svn,
				                      triggered=lambda f=fnames[0]: tortoise_svn('log', f))

			actions += [None, commit, add, log]

	actions += [
	    None,
	    ex.create_action(self, "Copy Path to Clipboard", triggered=copy_path(fnames))
	]
	return actions

def tortoise_svn(operation, path):
	exe = r"C:\Program Files\TortoiseSVN\bin\TortoiseProc.exe"
	if not Path(exe).exists():
		exe = r"C:\Program Files (x86)\TortoiseSVN\bin\TortoiseProc.exe"

	cmd = '"%s" /command:%s /path:"%s"' % (exe, operation, path)
	print cmd
	import subprocess
	process = subprocess.Popen(cmd, shell=False)
	#print process.communicate()
	#print 1




def copy_path(filenames):
	clipboard = QtGui.QApplication.clipboard()
	clipboard.setText('\n'.join(filenames))

def maya_filecommand(action, path, save=True):
	from qshot.programs.maya import MayaConnection
	maya = MayaConnection()
	maya.send(action, path=path, save=save)

def demo(rootdir):
	from qshot.qt.window import MainWindow

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.resize(800, 600)

			ex = ExplorerWidget(rootdir=rootdir,
	                      SUBTAB_ARGS={'page_type':'Shot',
	                                   'projectname':'pelle2'})
			self.setCentralWidget(ex)

	Demo.launch(dark=True)


class SvnTab(QtGui.QWidget):
	def __init__(self, parent):
		super(SvnTab, self).__init__(parent)
		self.main_layout = QtGui.QVBoxLayout(self)
		self.setLayout(self.main_layout)

		#self.treewidget = QtGui.QPlainTextEdit(self)

		self.text = QtGui.QTextEdit(self)
		self.text.setFont(QtGui.QFont('courier'))
		self.text.setWordWrapMode(QtGui.QTextOption.NoWrap)
		self.text.setTabStopWidth(30)

		self.main_layout.addWidget(self.text)

	def load(self, path):
		import qsvn.svnlog2 as svnlog
		reload(svnlog)
		log = svnlog.SvnLog()
		log.read(path, 50)
		text = log.html()
		self.text.setHtml(text)


IMGFILES = '.jpg .jpeg .png .gif .tif .tiff .tga .exr .dpx'.split(' ')
TEXTFILES = '.py .pyw .mel .txt .js .html .yaml .ini .editMA .rv .log .nfo .xml'.split(' ')
MOVIES = '.mov .mp4 .m4v .mpg .mpeg .avi'.split(' ')
SHOW_MOV = True
class FileInfoTab(QtGui.QWidget):
	def __init__(self, parent, app_id):
		super(FileInfoTab, self).__init__(parent)
		self.main_layout = QtGui.QVBoxLayout(self)
		self.setLayout(self.main_layout)

		self.treewidget = FishList(self)

		self.text = QtGui.QTextEdit(self)
		self.text.setFont(QtGui.QFont('courier'))
		self.text.setWordWrapMode(QtGui.QTextOption.NoWrap)
		self.text.setTabStopWidth(30)

		tm = time.time()
		import qshot.qt.imageviewer as imageviewer
		images = [(r"C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/"
		           "packages/qshot/qshot_2_1/qshot/lib/Ida_Lupino_03.jpg")]

		self.image = imageviewer.MainWindow(self, images, app_id=app_id)
		self.image.setContentsMargins(0,0,0,0)
		self.image.toolbar.hide()
		self.image.layout().setContentsMargins(0,0,0,0)
		#self.image.setFixedSize(320, 240)

		#from qshot.qt.phonon_player import VideoPlayer
		self.setMaximumWidth(700)
		self.movie = None#VideoPlayer(self, '')
		#self.movie.resize(QtCore.QSize(400,300))


		self.main_layout.addWidget(self.image)
		self.main_layout.addWidget(self.text)
		self.main_layout.addWidget(self.treewidget)

		self.showWidget('nada')
		#print 'IMAGEVIEWER', round(time.time()-tm, 3)


	def showWidget(self, which):
		self.text.setVisible(which=='text')
		if self.movie:
			self.movie.setVisible(which=='movie')
		self.image.setVisible(which=='image')
		self.treewidget.setVisible(which=='treewidget')

	def load(self, path):
		if path.endswith('take.xml'):
			import qshot.programs.dragon.untangle_xml as untangle
			#reload(untangle)
			data = untangle.extract(path)
			import pprint
			text = pprint.pformat(data)
			self.text.setText(text)
			self.showWidget('text')

		elif any ([path.lower().endswith(x) for x in TEXTFILES]):
			self.text.setText(Path(path).read())
			self.showWidget('text')

		elif any ([path.lower().endswith(x) for x in IMGFILES]):
			self.showWidget('image')

			#image = QtGui.QPixmap(path)
			#self.main_layout.addWidget(image)
			self.image._imageViewer.pixmap = QtGui.QPixmap(path)

			#url = 'file:///'+path.replace('\\','/')
			#self.image.setHtml('<img src="%s">'%url)

		elif path.endswith('.ma'):
			self.set_maya_info(path)
			self.showWidget('treewidget')

		elif path.endswith('.nk') or path.endswith('.nk~'):
			self.showWidget('treewidget')
			self.set_nuke_info(path)

		elif any ([path.lower().endswith(x) for x in MOVIES]):
			#self.showWidget('movie')
			self.set_movie_info(path)

		elif path.split('/')[-2] == 'output_render':
			files = Path(path).files('*beauty*', fast=True, guess=True)
			files = [f for f in files \
			         if '.exr' not in f and '.dpx' not in f \
			         and f.split('.')[-2].isdigit()]
			if len(files)>24:
				previewframe = files[24]
			elif files:
				previewframe = files[0]
			else:
				previewframe = ''
			if previewframe:
				self.showWidget('image')
				self.image._imageViewer.pixmap = QtGui.QPixmap(previewframe)
			else:
				self.showWidget('nada')
				return False

		elif path.split('/')[-2] == 'output_comp':
			files = Path(path).files(fast=True, guess=True)
			files = [f for f in files \
			         if '.exr' not in f and '.dpx' not in f \
			         and f.split('.')[-2].isdigit()]
			if len(files)>24:
				previewframe = files[24]
			elif files:
				previewframe = files[0]
			else:
				previewframe = ''
			if previewframe:
				self.showWidget('image')
				self.image._imageViewer.pixmap = QtGui.QPixmap(previewframe)
			else:
				self.showWidget('nada')
				return False

		else:
			# cheap solan hack
			pth = Path(path)
			if '/takes/' in path:
				if Path(pth, 'take.xml').exists():
					return self.load(pth/'take.xml')
				elif Path(pth.parent, 'take.xml').exists():
					return self.load(pth.parent/'take.xml')
			self.showWidget('nada')
			return False

		return True


	def set_maya_info(self, path):
		from qshot.programs.maya import scene
		mscene = scene.MayaScene(path)
		tm = time.time()
		cameras = mscene.getCameras()
		#shots = mscene.readShots()
		references = mscene.getReferences()
		framerange = mscene.getRange()
		fileinfo = mscene.getFileInfo()
		print 'READ MAYA SCENE', time.time()-tm

		self.treewidget.fill_maya(fileinfo, framerange, cameras, references)

		self.treewidget.show()
		self.text.hide()

	def set_nuke_info(self, path):
		from qshot.programs.nuke import nukefile
		nf = nukefile.NukeFile(path)
		writenodes = nf.get_writenodes()
		readnodes = nf.get_readnodes()
		root = nf.get_root()
		plugins = nf.get_plugins()

		self.treewidget.fill_nuke(root, readnodes, writenodes, plugins)

		self.treewidget.show()
		self.text.hide()

	def set_movie_info(self, path):

		self.text.hide()
		self.image.hide()
		self.treewidget.hide()

		if path.lower().endswith('.mov') and not SHOW_MOV:
			from qshot.lib.video import MediaInfo
			info = MediaInfo(path)
##			info = {'aspect_ratio': '16/9',
##				    'bit_rate': 4.243,
##				    'bits': 1.199,
##				    'container': 'QuickTime',
##				    'date_encoded': (2011, 1, 17, 23, 59, 40),
##				    'date_tagged': (2011, 1, 17, 23, 59, 40),
##				    'duration': 41,
##				    'file_size': '21.9 KiB',
##				    'format': 'M-JPEG',
##				    'frame_rate': 24.0,
##				    'frame_rate_mode': 'Constant',
##				    'height': 288,
##				    'library': 'Apple QuickTime',
##				    'path': u'N  / blast.mov',
##				    'stream_size': '21.2 KiB (97%)',
##				    'video': '',
##				    'width': 512}
			self.treewidget.clear()
			self.treewidget.fill([(None,info)])
			self.treewidget.show()
		else:
			if not self.movie:
				from qshot.qt.phonon_player import VideoPlayer
				#self.movie.deleteLater()
				self.movie = VideoPlayer(self, '')
				self.main_layout.insertWidget(0, self.movie)
			self.movie.show()
			self.movie.setMovie(path)
			self.movie.player.play()


class DebugTab(QtGui.QWidget):
	def __init__(self, parent):
		super(DebugTab, self).__init__(parent)
		layout = QtGui.QVBoxLayout(self)
		self.label = QtGui.QPlainTextEdit('Hi there, Martin')
		self.label.setReadOnly(True)
		layout.addWidget(self.label)

	def load(self, text):
		self.label.setPlainText(text)


ROTFYLLING = 0
from qshot.lib.dicts import sdict
class FishList(QtGui.QTreeWidget):
	def __init__(self, *args, **kwargs):
		super(FishList, self).__init__(*args, **kwargs)
		#self.header().setHidden(True)
		self.setSelectionMode(QtGui.QTreeWidget.SingleSelection)
		self.header().setHorizontalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
		#self.header().setResizeMode(0, QHeaderView.ResizeToContents)
		self.header().setStretchLastSection(True)
		#self.setFirstColumnSpanned(True)
		self.setColumnCount([2,3][ROTFYLLING])

		self.headerItem().setText(0, "")
		self.headerItem().setText(1, "")
		self.headerItem().setSizeHint(0, QtCore.QSize(200, 15))

		if ROTFYLLING:
			self.headerItem().setText(2, "")
			#self.header().hide()
			self.setColumnHidden(0, True)
		self.setRootIsDecorated(True)
		self.setAlternatingRowColors(True)
		self.setMouseTracking(True)
		#self.setSortingEnabled(True)

	def fill_maya(self, fileinfo, framerange, cameras, references):
		self.clear()
		fileinfo = sdict(dict((k, v) for k,v in fileinfo.items() \
		                if k not in ('osv', 'application', '_file', '_initing', 'cutIdentifier')))
		fileinfo['range timeline'] = '%i-%i' % (framerange['min'], framerange['max'])
		fileinfo['range animation'] = '%i-%i' % (framerange['ast'], framerange['aet'])
		references = sdict(dict((k, v['path']) for k,v in references.items()))
		cameras = sdict(dict((x[0], x[1]) for x in cameras))

		if ROTFYLLING:
			rootitem = QtGui.QTreeWidgetItem (self);
			rootitem.setText(0, 'kuken')
			rootitem.setText(1, 'basjen')
			rootitem.setText(2, 'basjen')
			rootitem.setExpanded(True)
			self.addTopLevelItem(rootitem)

		items = [('File Info', fileinfo),
		         ('References', references),
		         ('Cameras', cameras),]
		self.fill(items)

	def fill_nuke(self, root, readnodes, writenodes, plugins):
		self.clear()

		root.pop('userKnobs','')
		d_writenodes, d_readnodes = {}, {}
		for entries, killkeys in [
		    (writenodes, ('xpos', 'ypos', 'version', 'checkHashOnRead')),
		    (readnodes, ('gl_color', 'label', 'xpos', 'ypos'))]:
			for node in entries:
				for k in killkeys:
					node.pop(k,'')

		allnodes = [root] + readnodes + writenodes
		for n in allnodes:
			for k, v in n.items():
				if isinstance(v, float):
					n[k] = int(v)


		self.fill([('Project Settings', root)])
		self.fill([('Plugins', plugins)])

		entries = [('Read Nodes', readnodes),
		           ('Write Nodes', writenodes)]


		for category, nodes in entries:
			groupitem = QtGui.QTreeWidgetItem();
			groupitem.setText(0, category)
			self.addTopLevelItem(groupitem)
			groupitem.setExpanded(True)
			for node in nodes:
				nodeitem = QtGui.QTreeWidgetItem();
				nodeitem.setText(0, node['name'])
				nodeitem.setText(1, node['file'])
				groupitem.addChild(nodeitem)

				node = node.items()
				node.reverse()
				for k, v in node:
					if k=='file':
						continue
					item = QtGui.QTreeWidgetItem();
					item.setText(0, k)
					item.setText(1, str(v))
					nodeitem.addChild(item)


##				item.setText(1+ROTFYLLING, str(v))
##				groupitem.addChild(item)

##			if category!='Cameras':
##				groupitem.setExpanded(True)
##
##			for k,v in data.items():
##				item = QtGui.QTreeWidgetItem();
##				item.setText(0+ROTFYLLING, k)
##				item.setText(1+ROTFYLLING, str(v))
##				groupitem.addChild(item)



	def fill(self, entries):
		for category, data in entries:
			if category:
				groupitem = QtGui.QTreeWidgetItem();
				groupitem.setText(0+ROTFYLLING, category)
				self.addTopLevelItem(groupitem)
				if category!='Cameras':
					groupitem.setExpanded(True)

			for k,v in data.items():
				item = QtGui.QTreeWidgetItem();
				item.setText(0+ROTFYLLING, k)
				item.setText(1+ROTFYLLING, str(v))
				if category:
					groupitem.addChild(item)
				else:
					self.addTopLevelItem(item)

	def selected_entities(self):
		return [x.DATA for x in self.selectedItems()]


	def select_items(self, seqnames, blockSignals=True):
		if blockSignals:
			self.blockSignals(True)
		seqnames = map(unicode, seqnames)
		items = []
		for item in self.items:
			text = unicode(item.text()).split(' ')[0]
			item.setSelected(text in seqnames)
			if text in seqnames:
				items.append(item)
		if not seqnames or seqnames==['']:
			self.clear_selection()
		else:
			self.scrollToItem(items[0])
		self.blockSignals(False)


class ArtLabel(QtGui.QLabel):

	"""
    A QLabel that scales album art images properly.
    """

	def __init__(self, parent=None):

		""" Initializes the art label. """

		super(ArtLabel, self).__init__(parent)
		self.pixmap = QtGui.QPixmap()
		self.setSizePolicy(QtGui.QSizePolicy.Ignored, QtGui.QSizePolicy.Ignored)
		self.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)

	def resizeEvent(self, event):

		""" Handles resize events. """

		if not self.pixmap.isNull():
			size = event.size()
			self.refresh(size.width(), size.height())

	def load(self, filename):
		self.pixmap.load(filename)
		self.refresh(self.width(), self.height())

	def refresh(self, width, height):
		pixmapWidth = self.pixmap.width()
		pixmapHeight = self.pixmap.height()

		if pixmapHeight > 0:
			pixmapRatio = pixmapWidth / pixmapHeight
		else:
			pixmapRatio = pixmapWidth

		w = width
		h = height

		if h > 0:
			ratio = w / h
		else:
			ratio = w

		if pixmapRatio < ratio:
			self.setPixmap(self.pixmap.scaledToHeight(h, Qt.SmoothTransformation))
		else:
			self.setPixmap(self.pixmap.scaledToWidth(w, Qt.SmoothTransformation))



##if __name__ == '__main__':
##	from qshot.programs.maya import MayaConnection
##	maya = MayaConnection()
##	maya.send('fuckyou')
##	maya.send('fuckyou')
##	maya.send('fuckyou')
##	maya.send('fuckyou')
##	maya.send('fuckyou')
##	maya.send('fuckyou')
##	maya.send('fuckyou')
##
##	demo(os.path.dirname(os.path.dirname(ex.__file__)))



if __name__ == "__main__":
	#from qshot.programs.maya import MayaConnection
	#maya = MayaConnection()


	from qshot.lib.spyder.lib.qthelpers import qapplication
	print 'import shit:',time.time()-ex.tm
	tm = time.time()
	app = qapplication()
	test = ExplorerWidget(rootdir=os.path.dirname(os.path.dirname(ex.__file__)),
	                      SUBTAB_ARGS={'page_type':'Shot',
	                                   'projectname':'pelle2'})
	test.resize(900, 900)
	test.show()

	from qshot.qt.darkscheme import applyScheme
	applyScheme(test)

	print 'show shit:',time.time()-tm

	app.exec_()