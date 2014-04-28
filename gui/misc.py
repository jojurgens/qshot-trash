# -*- coding: utf-8-*-

from qshot.qt import QtGui, QtCore
from qshot.qt import icons as qicons
from qshot.lib.qpath import Path
import qshot.sql.helpers as sqh
import qshot.qt.qthelpers as qth
import qshot.entities.project.find as project_find
import qshot.loggers


class ProjectButtonMenu(QtGui.QMenu):
	project_menu_changed = QtCore.pyqtSignal(dict)
	__logname = 'qgui.misc.ProjectButtonMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn


	_HACK_NAME_OVERRIDES = {
                    'Pelle Politibil 1': u'Pelle Politibil 1: går i vannet',
                    'pelle2': u'Pelle Politibil 2: på Sporet',
                    'solan': u'Solan & Ludvig 1: Jul i Flåklypa',
                    'solan2': u'Solan & Ludvig 2: Herfra til Flåklypa'}

	def __init__(self, parent, owner, button):
		super(ProjectButtonMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.button = button
		self.projects = {}

		project_cache = project_find.CachedQueries()
		projects1 = project_cache.active_projects
		projects2 = project_cache.more_projects_hack

		main_projects = []
		more_projects = []
		for p in projects1:
			if p['code'] in ('fjordland_alver', 'rulletrappen', 'hydro_seeds',
			                 'solan', 'pelle2', 'assetlib', 'kongsberg', 'knutsen',
			                 'knutsen_animatic'):
				main_projects.append(p)
			else:
				more_projects.append(p)

		for i, p in enumerate(projects2):
			if p['code'] in ('fjordland_alver', 'rulletrappen', 'hydro_seeds',
			                 'solan', 'pelle2', 'assetlib', 'kongsberg', 'knutsen',
			                 'knutsen_animatic'):
				main_projects.append(p)
				projects2[i] = None

		self.add_project_actions(self, main_projects)
		self.addSeparator()

		submenu_in_production = QtGui.QMenu(self)
		submenu_in_production.setTitle('In Production')
		self.addMenu(submenu_in_production)
		self.add_project_actions(submenu_in_production, more_projects)

		submenu_old_projects = QtGui.QMenu(self)
		submenu_old_projects.setTitle('Old Projects')
		self.addMenu(submenu_old_projects)
		self.add_project_actions(submenu_old_projects,
		                         [p for p in projects2 if p and p['status'] != 'Test'])

		submenu_test_projects = QtGui.QMenu(self)
		submenu_test_projects.setTitle('Test Projects')
		self.addMenu(submenu_test_projects)
		self.add_project_actions(submenu_test_projects,
		                         [p for p in projects2 if p and p['status'] == 'Test'])


	def add_project_actions(self, parent, projects):
		for prj in projects:
			name = self._HACK_NAME_OVERRIDES.get(prj['name'], prj['name'])
			name = name.replace('&', '&&')
			icon = self._get_icon(prj)

			if QtCore.PYSIDE:
				# Dear lord, how can there be a difference between PyQt and PySide on
				# something as basic as the clicked signal?
				callback = lambda p=prj, ic=icon: self._on_project_selected(p, ic)
			else:
				callback = lambda x, p=prj, ic=icon: self._on_project_selected(p, ic)

			ac = qth.makeAction(parent, name, callback, icon)

			ac._DATA = prj
		#self.addSeparator()
		self.projects.update(dict((e['id'], e) for e in projects))

	def _get_icon(self, prj):
		from qshot.gui.datatypes.project import get_icon
		icon = prj['project_type'] and get_icon('project_type', prj['project_type']) or None
		if prj['status']=='Test':
			icon = get_icon('status', 'test')
		return icon

	def _on_project_selected(self, project, icon):
		name = project['name'].replace('&','&&')
		self.button.setText(name+'  ')
		if icon:
			self.button.setIcon(icon.getQIcon())
		self.project_menu_changed.emit(project)

	def set_project(self, project,  blockSignals=True): # code='', id=None, name='',
##		projects_by_code = dict((e['code'], e) for e in self.projects.values())
##		if not name:
##			#if code and code in projects_by_code:
##			id = projects_by_code[code]['id']
##			name = self.projects[id]['name']
		name = project['name']
		name = self._HACK_NAME_OVERRIDES.get(name, name).replace('&','&&')

		self.button.setText(name+' ')
		icon = self._get_icon(project)
		if icon:
			self.button.setIcon(icon.getQIcon())


def show_updates(parent=None, shitbanana=False):
	from qshot.qgrid._dependencies.window2 import Dialog
	from qshot.lib.qpath import Path
	import qscripts_config as qsconfig
	reload(qsconfig)
	changelog = Path(qsconfig.scriptdir_current, 'packages/qshot/changelog.txt')
	text = changelog.read()

	win = Dialog(parent, title='Updates', text=text, buttons=False,
	             width=630, height=600, font='courier',
	             horizontalLayout=False)

	if shitbanana:
		win.layout.insertWidget(0,
		        QtGui.QLabel('qShot has been updated to %s' % shitbanana))
	win.show()

def show_pelle_status(parent):
	import os
	os.startfile(r'S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_2\qshot\gui\shot_status.pyw')
	#Path(Path(__file__).parent, 'shot_status.pyw').startfile()

class CoolShit(QtGui.QFrame):
	def __init__(self, parent):
		super(CoolShit, self).__init__(parent)

		self.setMaximumHeight(20)
		self.setStyleSheet("background-color: rgb(255, 255, 0); color: rgb(0, 0, 0);")
		self.setFrameShape(QtGui.QFrame.NoFrame)
		#self.setFrameShadow(QtGui.QFrame.NoFrame)

		self.horizontalLayout = QtGui.QHBoxLayout(self)
		self.horizontalLayout.setMargin(0)

		self.label = QtGui.QLabel(self)
		font = QtGui.QFont()
		font.setPointSize(10)
		font.setWeight(75)
		font.setBold(True)
		self.label.setFont(font)

		self.horizontalLayout.addWidget(self.label)
		spacerItem = QtGui.QSpacerItem(50, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.whatsNewButton = QtGui.QPushButton(self)
		font = QtGui.QFont()
		font.setPointSize(10)
		font.setWeight(75)
		font.setBold(True)
		self.whatsNewButton.setFont(font)
		self.whatsNewButton.setStyleSheet("color: rgb(255, 0, 0);")
		self.whatsNewButton.setFlat(True)

		self.horizontalLayout.addWidget(self.whatsNewButton)

		self.closeButton = QtGui.QPushButton(self)
		self.closeButton.setMaximumSize(QtCore.QSize(16, 16777215))
		self.closeButton.setText('')
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(r"C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\gui\resources\icons\gray-close-10.png"))
		self.closeButton.setIcon(icon)
		self.closeButton.setFlat(True)
		self.horizontalLayout.addWidget(self.closeButton)

		import qshot
		self.label.setText("qShot has been updated to " + qshot.__version_string__)
		self.whatsNewButton.setText("What\'s New")

		self.closeButton.clicked.connect(lambda x: self.hide())
		self.whatsNewButton.clicked.connect(lambda x: show_updates())



def setup_restart_button(pyfile):
	button = QtGui.QPushButton()
	button.setIcon(qicons.actions.undo_grey_16.getQIcon())
	button.setFlat(True)
	button.resize(30, 16)
	button.setToolTip('Restart')
	button.setStatusTip('Restart')
	def command(*x):
		import os, sys, time
		os.startfile(pyfile)
		sys.exit()
	button.clicked.connect(command)
	return button


def setup_fullscreen_button(self):
	button = QtGui.QPushButton()
	button.setIcon(qicons.actions.fullscreen.getQIcon())
	button.setFlat(True)
	button.resize(16, 16)
	button.setToolTip('Show in FullScreen')
	button.setStatusTip('Show in FullScreen')
	self.FULLSCREEN = False
	def command(*x):
		if not self.FULLSCREEN:
			self.showFullScreen()
			button.setToolTip('Show in FullScreen')
			button.setStatusTip('Show in FullScreen')
			button.setIcon(qicons.actions.fullscreen_exit.getQIcon())
			self.FULLSCREEN = True
		else:
			self.showNormal()
			button.setToolTip('Return from FullScreen')
			button.setStatusTip('Return from FullScreen')
			button.setIcon(qicons.actions.fullscreen.getQIcon())
			self.FULLSCREEN = False
	button.clicked.connect(command)
	return button


def show_database_connections(parent):
	from qshot.sql.helpers import execute
	processlist = execute('SHOW PROCESSLIST')
	hosts = {}
	for process in processlist:
		hostname = process['Host'].split('.')[0].split(':')[0]
		hosts.setdefault(hostname, 0)
		hosts[hostname] += 1

	text = '%i database connections\n' % (len(processlist))
	text += '\n'.join(['%s: %i'%(k,v) for k,v in hosts.items()])

	parent.show_message('Database Connections', text)


def show_stacktrace(parent, err):
	if isinstance(err, (list, tuple)):
		err = err[0]
	from qlib.error_handling import stacktrace
	trace = stacktrace(err)
	print '\n'.join(trace)

	from qshot.qgrid._dependencies.window2 import Dialog

	win = Dialog(parent,
                 title='Python Error',
                 text='\n'.join(trace),
                 buttons=False,
                 width=620, height=400, font='courier',
                 horizontalLayout=False)
	win.layout.insertWidget(0,
            QtGui.QLabel(("An error has ocurred.\n"
                          "Please email the message below to jo@qvisten.no and restart qShot.\n")))
	win.show()


def show_database_error(parent, err):
	if isinstance(err, (list, tuple)):
		err = err[0]
	from qlib.error_handling import stacktrace
	trace = stacktrace(err)
	print '\n'.join(trace)

	from qshot.qgrid._dependencies.window2 import Dialog

	win = Dialog(parent,
	             title='Database Error',
	             text='\n'.join(trace),
	             buttons=False,
	             width=400, height=200, font='courier',
	             horizontalLayout=False)
	win.layout.insertWidget(0,
		            QtGui.QLabel(("A database error has ocurred. Please wait a few seconds and try again.\n"
		                          "If the problem persists, email the message below to jo@qvisten.no and restart qShot.\n")))
	win.show()