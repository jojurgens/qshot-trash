import os, time, sys
from qshot.qt import QtGui, QtCore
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

from qshot.lib.qpath import Path
import qshot.lib.spyder.explorer as ex
import qshot.projectpaths

class ExplorerWidget(QtGui.QWidget):

	"""Explorer widget"""
	sig_option_changed = QtCore.Signal(str, object)
	sig_open_file = QtCore.Signal(str)
	# jj: added rootdir; argument; default name_filters and valid_types to None
	def __init__(self, parent=None, rootdir='', name_filters=None,
		         valid_types=None, show_all=False,
		         show_cd_only=None, show_toolbar=True, show_icontext=True, JJ_HACK=False):
		QtGui.QWidget.__init__(self, parent)
		self.setWindowTitle('suppestua')
		self.popup = None
		self.projectname, self.seqname, self.shotname, self.what = '','','',''
		self.projectpaths = None

		#name_filters=['*.py', '*.pyw']
		#valid_types=('.py', '.pyw')
		# jj: make valid_types optional
		valid_types = valid_types or [] # jj

		self.treewidget = ex.ExplorerTreeWidget(self, show_cd_only=show_cd_only)
		self.treewidget.setup(name_filters=name_filters,
				              valid_types=valid_types, show_all=show_all)

		# override standard menu
		self.treewidget.create_context_menu_actions = \
		    lambda: _override__create_context_menu_actions(self.treewidget)

		rootdir = rootdir or 'N:/pelle2/footage'
		self.treewidget.chdir(rootdir)

		# Setup toolbar
		self.toolbar = ToolBar(self, self.treewidget, self)

		vlayout = QtGui.QVBoxLayout()
		vlayout.addWidget(self.toolbar)

		#vlayout.addWidget(self.adress_field)

		hlayout = QtGui.QHBoxLayout()
		vlayout.addLayout(hlayout)
		hlayout.addWidget(self.treewidget)
		vlayout.setMargin(5)
		hlayout.setMargin(0)
		self.setLayout(vlayout)

		self.sidebar = SideBar(self)
		hlayout.addWidget(self.sidebar)

		self.treewidget.dir_changed.connect(self.FISTFUCK)
		self.toolbar.adress_field.textEdited.connect(self.chdir)

	def FISTFUCK(self, path):
		self.toolbar.adress_field.setText(path)


	def set_shot(self, projectname='', seqname='', shotname='', what='', projectpaths=None):
		#splat = self.adress_field.text().split('footage/')[0]
		import time
		TM = tm = time.time()

		whatHACK = what
		if what in ('plate', 'grExport', 'grShots', 'movie_shotdir'):
			what = 'shotdir'


		same = False
		if (projectname, seqname, shotname) == ('','','')\
		   or all([projectname==self.projectname, seqname==self.seqname, shotname==self.shotname]):
			same = True

		self.projectname = projectname or self.projectname
		self.seqname     = seqname     or self.seqname
		self.shotname    = shotname    or self.shotname

		if not self.shotname:
			what = 'seqdir'
		elif not what:
			what = self.what or ('shotdir', 'seqdir')[not self.shotname]
		else:
			self.what = what

		if projectpaths:
			self.projectpaths = projectpaths
		elif not same or not self.projectpaths:
			self.projectpaths = qshot.projectpaths.ProjectPaths(self.projectname,self.seqname,self.shotname)



		if self.popup:
			self.popup.hide()

		tm1 = time.time()-tm
		tm = time.time()
		try:
			path = self.projectpaths.get(what)

			if whatHACK == 'plate':
				path = path + '/plate'
			elif whatHACK == 'grExports':
				path = (r'\\rendermanager\feature\solan_askim_backup\grExports'
				        r'\vfx\solan\footage\%s\shots\%s\plate'%(self.seqname, self.shotname))
			elif whatHACK == 'grShots':
				path = (r'\\192.168.110.9\d\frames\solan_askim_backup\grShots'
				        r'\%s\%s'%(self.seqname, self.shotname))
			elif whatHACK == 'movie_shotdir':
				path = 'N:/editorial/reel/assets'


		except Exception as err:
			self.show_message('Python projectpaths error:<br>'+unicode(err))
			self.treewidget.hide()
			return

		tm2 = time.time()-tm
		tm = time.time()

		self.chdir(path)
		tm3 = time.time()-tm

		if whatHACK=='movie_shotdir':
			self.treewidget.set_name_filters('*comp.mov')
		else:
			self.treewidget.set_name_filters('')

		#self.show_message('%s<br>%s<br>%s' % (round(tm1,4),round(tm2,4),round(tm3,4)), 2000)

		self.toolbar.set_shot_enabled(self.shotname not in (None,''))



	def chdir(self, path):
		try:
			self.treewidget.chdir(path)
			self.treewidget.show()
		except:
			self.treewidget.hide()
			self.show_message()

			# find nearest existing parent
			exists = False
			parent = Path(path).parent
			i = 0
			while not parent.exists() and parent != parent.splitroot()[0] and i<100:
				parent = parent.parent
				i += 1
			try:
				self.treewidget.chdir(parent)
			except:
				self.show_message('Python error, sorry')

	def show_message(self, text='Folder not found - showing nearest existing parent', timeout=1000):
		from qtlib.gpl.message import PopupMessageWidget
		self.popup = PopupMessageWidget(self)
		self.popup.showMessage(text, timeout=timeout)
		self.popup.updatePosition(QtCore.QPoint((self.width()/2)-100,50))




class ToolBar(QtGui.QToolBar):
	def __init__(self, parent, treeWidget, DADDY):
		super(ToolBar, self).__init__(parent)
		self.treewidget = treeWidget # hack
		self = self

		self.setIconSize(QtCore.QSize(16, 16))
		self.setFixedHeight(30)

		self._setup_navigation_actions()

		self.adress_field = QtGui.QLineEdit(self)
		self.adress_field.setText(r'N:\pelle2\footage')
		self.addWidget(self.adress_field)

##		spacer = QtGui.QWidget(self)
##		spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
##		self.addWidget(spacer)
		self._setup_shot_actions()



	def _setup_navigation_actions(self):
		self.previous_action = ex.create_action(self, text='',
	                                         icon=ex.get_icon('previous.png'),
	                                         triggered=self.treewidget.go_to_previous_directory)
		self.addAction(self.previous_action)
		self.previous_action.setEnabled(False)
		self.connect(self.treewidget, QtCore.SIGNAL("set_previous_enabled(bool)"),
	                 self.previous_action.setEnabled)

		self.next_action = ex.create_action(self, '',
	                                     icon=ex.get_icon('next.png'),
	                                     triggered=self.treewidget.go_to_next_directory)
		self.addAction(self.next_action)
		self.next_action.setEnabled(False)

		set_next_enabled = QtCore.pyqtSlot(bool)

		self.connect(self.treewidget, QtCore.SIGNAL("set_next_enabled(bool)"),
	                 self.next_action.setEnabled)

		parent_action = ex.create_action(self, text='',
	                                  icon=ex.get_icon('up.png'),
	                                  triggered=self.treewidget.go_to_parent_directory)
		self.addAction(parent_action)

	def _setup_shot_actions(self):
		switch_dir = self.parent().set_shot
		b = self.buttons = {}

		buttons = (('Sequence','seqdir'),('Shot','shotdir'),('Anim','animdir'),
		           ('Comp','compdir'),('Render','output_render'),
		           ('Comp Output','output_comp'),('Editorial','movie_shotdir'))
		buttons = (('Sequence','seqdir'),('Shot','shotdir'),
		           ('Comp','compdir'),('Comp Output','output_comp'),('Plate','plate'),
		           ('grExport','grExport'),('grShots','grShots'),('Editorial','movie_shotdir'))

		for (label, what) in buttons:
			action = ex.create_action(self, text=label,
			                          triggered=lambda w=what: switch_dir(what=w))
			self.addAction(action)
			self.__dict__[what] = action

	def set_shot_enabled(self, on_off):
		for k in ('shotdir','animdir','compdir','output_render','output_comp','movie_shotdir','plate','grExports','grShots',):
			if k in self.__dict__:
				self.__dict__[k].setEnabled(on_off)




class SideBar(QtGui.QFrame):
	def __init__(self, parent):
		super(SideBar, self).__init__(parent)

		sidebar = self
		sidebar.setFixedWidth(20)
		sidebar.setContentsMargins(0,0,0,0)
		sidebarLayout = QtGui.QVBoxLayout()
		sidebarLayout.setMargin(0)
		sidebar.setLayout(sidebarLayout)
##		butt1 = QtGui.QPushButton()
##		butt2 = QtGui.QPushButton()
##		butt1.setIcon(QtGui.QIcon(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\applications\maya.png"))
##		butt2.setIcon(QtGui.QIcon(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\applications\maya_new.png"))
##
##		for butt in (butt1, butt2):
##			butt.setFlat(True)
##			sidebarLayout.addWidget(butt)
##			butt.setFixedWidth(16)
##		self.hide()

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
##	if fnames and all([osp.isdir(_fn) for _fn in fnames]):
##		actions += self.create_folder_manage_actions(fnames)
##	if actions:
##		actions.append(None)
	actions += self.common_actions
	return actions

def _override_create_file_manage_actions(self, fnames):
	"""Return file management actions"""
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
	delete_action = ex.create_action(self, "Delete...",
                                  icon="delete.png",
                                  triggered=self.file_operations.delete)
	rename_action = ex.create_action(self, "Rename...",
                                  icon="rename.png",
                                  triggered=self.file_operations.rename)
	open_action = ex.create_action(self, "Open", triggered=self.file_operations.open)

	actions = []
##	if only_modules:
##		actions.append(run_action)
##	if only_valid and only_files:
##		actions.append(edit_action)
##	else:
##		actions.append(open_action)
	actions += [open_action, delete_action, rename_action]
##	basedir = fixpath(osp.dirname(fnames[0]))
##	if all([fixpath(osp.dirname(_fn)) == basedir for _fn in fnames]):
##		actions.append(move_action)
	actions += [None]

	# SCM support is quite limited for now, so we are enabling the SCM
	# related actions only when a single file/folder is selected:
	dirname = fnames[0] if ex.osp.isdir(fnames[0]) else ex.osp.dirname(fnames[0])
	if len(fnames) == 1 and ex.scm.is_scm_repository(dirname):
		scm_ci = create_action(self, _("Commit"),
	                           icon="scm_commit.png",
	                           triggered=lambda fnames=[dirname]:
	                           self.file_operations.scm_command(fnames, tool='commit'))
		scm_log = create_action(self, _("Browse repository"),
	                            icon="scm_browse.png",
	                            triggered=lambda fnames=[dirname]:
	                            self.file_operations.scm_command(fnames, tool='browse'))
		actions += [None, scm_ci, scm_log]

	return actions

if __name__ == "__main__":
	from qshot.lib.spyder.lib.qthelpers import qapplication
	print 'import shit:',time.time()-ex.tm
	tm = time.time()
	app = qapplication()
	test = ExplorerWidget(rootdir=r'N:/pelle2')
	test.resize(640, 480)
	test.show()

	from qshot.qgrid._dependencies.darkscheme import applyScheme
	applyScheme(test)

	print 'show shit:',time.time()-tm

	app.exec_()